# pyrefly: ignore [missing-import]
import asyncio
import inspect
import logging
import math
import os
import tempfile
import threading
from typing import Any, Dict, Tuple

from app.core.config import settings
from app.core.resilience import EngineCircuitBreaker, TTLCache
from app.services.llm.gemini_svc import gemini_client

logger = logging.getLogger("STTService")

_MIME_TO_EXT = {
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
    "audio/mp4": ".m4a",
    "audio/m4a": ".m4a",
    "audio/x-m4a": ".m4a",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/aac": ".aac",
}

_INITIAL_PROMPT = (
    "Ghi chép chi tiêu tiếng Việt: ăn sáng, bún cá, phở bò, cà phê, "
    "đổ xăng, mua sắm, chuyển khoản, 50 nghìn, 200 nghìn, 50k, 200k, triệu."
)


class STTService:
    def __init__(self):
        self._local_model = None
        self._local_available = None
        self._init_lock = threading.Lock()
        self._infer_lock = threading.Lock()
        self._cache = TTLCache(
            max_size=settings.cache_max_size,
            ttl_seconds=settings.cache_ttl_seconds,
        )
        self.local_circuit = EngineCircuitBreaker(
            name="local_stt",
            failure_threshold=settings.circuit_failure_threshold,
            cooldown_seconds=settings.circuit_cooldown_seconds,
        )

    @property
    def gemini(self):
        return gemini_client

    @property
    def is_local_loaded(self) -> bool:
        return self._local_model is not None

    @property
    def allow_cloud_media(self) -> bool:
        """Raw audio bytes may only be sent to Gemini Audio when strict privacy is disabled."""
        return not settings.strict_local_media_privacy

    def _get_local_model(self):
        if not settings.enable_local_stt:
            return None
        if self._local_available is False:
            return None
        if self._local_model is None:
            with self._init_lock:
                if self._local_model is None and self._local_available is not False:
                    try:
                        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
                        os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
                        from faster_whisper import WhisperModel  # type: ignore

                        models_to_try = [settings.local_stt_model]
                        if settings.local_stt_model != "base":
                            models_to_try.append("base")

                        last_err = None
                        for candidate in models_to_try:
                            try:
                                logger.info(
                                    "Loading local STT model '%s' (device=%s, compute=%s, cpu_threads=%d)...",
                                    candidate,
                                    settings.local_stt_device,
                                    settings.local_stt_compute_type,
                                    settings.local_stt_cpu_threads,
                                )
                                self._local_model = WhisperModel(
                                    candidate,
                                    device=settings.local_stt_device,
                                    compute_type=settings.local_stt_compute_type,
                                    cpu_threads=settings.local_stt_cpu_threads,
                                    num_workers=1,
                                )
                                self._loaded_model_name = candidate
                                self._local_available = True
                                logger.info("Local STT model '%s' loaded and ready.", candidate)
                                break
                            except Exception as model_err:
                                last_err = model_err
                                logger.warning("Failed loading local STT model '%s': %s", candidate, model_err)

                        if self._local_model is None:
                            logger.warning("Local STT unavailable: %s", last_err)
                            self._local_available = False
                            return None
                    except Exception as e:
                        logger.warning("Local STT unavailable: %s", e)
                        self._local_available = False
                        return None
        return self._local_model

    def warmup(self) -> bool:
        """Preloads Whisper/PhoWhisper weights at server startup to eliminate cold-start timeouts."""
        if not settings.enable_local_stt:
            return False
        return self._get_local_model() is not None

    def _call_model_transcribe(self, model, tmp_path: str, vad_filter: bool = True):
        base_kwargs = {
            "language": "vi",
            "beam_size": settings.local_stt_beam_size,
            "vad_filter": vad_filter,
            "initial_prompt": _INITIAL_PROMPT,
        }
        extra_kwargs = {
            "best_of": 1,
            "condition_on_previous_text": False,
        }
        if vad_filter:
            extra_kwargs["vad_parameters"] = {"min_silence_duration_ms": 300}
        try:
            sig = inspect.signature(model.transcribe)
            accepts_var_kw = any(
                p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
            )
            kwargs = dict(base_kwargs)
            for k, v in extra_kwargs.items():
                if accepts_var_kw or k in sig.parameters:
                    kwargs[k] = v
            return model.transcribe(tmp_path, **kwargs)
        except Exception:
            return model.transcribe(tmp_path, **base_kwargs)

    def _transcribe_local_with_confidence(self, audio_bytes: bytes, mime_type: str) -> Tuple[str, float]:
        model = self._get_local_model()
        if model is None:
            return "", 0.0

        clean_mime = (mime_type or "audio/mp3").split(";")[0].strip().lower()
        suffix = _MIME_TO_EXT.get(clean_mime, ".mp3")
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            # Serialize CPU inference to avoid thread contention / CPU thrashing
            with self._infer_lock:
                segments_iter, _info = self._call_model_transcribe(model, tmp_path, vad_filter=True)
                segments = list(segments_iter)
                # Nếu VAD lọc nhầm hết đoạn audio ngắn/nhỏ, thử lại 1 lần không dùng VAD
                if not any((getattr(seg, "text", None) or "").strip() for seg in segments):
                    logger.info("Local STT with vad_filter=True returned empty; retrying with vad_filter=False")
                    segments_iter, _info = self._call_model_transcribe(model, tmp_path, vad_filter=False)
                    segments = list(segments_iter)

            texts = []
            logprobs = []
            for seg in segments:
                seg_text = (getattr(seg, "text", None) or "").strip()
                if seg_text:
                    texts.append(seg_text)
                lp = getattr(seg, "avg_logprob", None)
                if isinstance(lp, (int, float)):
                    logprobs.append(float(lp))

            text = " ".join(texts).strip()
            if not text:
                return "", 0.0

            if logprobs:
                avg_lp = sum(logprobs) / len(logprobs)
                confidence = round(max(0.55, min(0.99, math.exp(avg_lp))), 4)
            else:
                confidence = 0.92
            return text, confidence
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    def _transcribe_local_sync(self, audio_bytes: bytes, mime_type: str) -> str:
        text, _ = self._transcribe_local_with_confidence(audio_bytes, mime_type)
        return text

    async def _run_local_stt(self, audio_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        if not settings.enable_local_stt or self._local_available is False:
            raise RuntimeError("Local STT is disabled or unavailable")
        if self.local_circuit.is_open():
            raise RuntimeError("Local STT circuit breaker is temporarily open")

        try:
            text, confidence = await asyncio.wait_for(
                asyncio.to_thread(self._transcribe_local_with_confidence, audio_bytes, mime_type),
                timeout=settings.local_stt_timeout_s,
            )
            if text:
                self.local_circuit.record_success()
                loaded_name = getattr(self, "_loaded_model_name", settings.local_stt_model)
                return {
                    "text": text,
                    "transcript": text,
                    "confidence": confidence,
                    "engine": f"faster-whisper-{loaded_name}",
                }
            raise RuntimeError("Local STT returned empty transcript")
        except Exception as e:
            self.local_circuit.record_failure(e)
            raise

    async def _run_gemini_audio(self, audio_bytes: bytes, mime_type: str) -> Dict[str, Any]:
        text = await self.gemini.transcribe_audio(audio_bytes, mime_type)
        if not text:
            raise RuntimeError("Gemini Audio returned empty transcript")
        return {
            "text": text,
            "transcript": text,
            "confidence": 0.95,
            "engine": "gemini-audio",
        }

    async def transcribe(self, audio_bytes: bytes, mime_type: str = "audio/mp3") -> Dict[str, Any]:
        """
        Nhận diện giọng nói tiếng Việt theo chính sách Local-first bảo mật:
        - Mặc định (STT_PRIMARY=local): ưu tiên Faster-Whisper / PhoWhisper chạy local (audio gốc ở lại server).
        - Khi STRICT_LOCAL_MEDIA_PRIVACY=true: tuyệt đối không đẩy raw audio sang Gemini Audio kể cả khi local lỗi.
        - Khi STRICT_LOCAL_MEDIA_PRIVACY=false: cho phép fallback sang Gemini Audio (hoặc ưu tiên Gemini nếu STT_PRIMARY=gemini).
        """
        cache_key = TTLCache.hash_bytes("stt", audio_bytes)
        cached = self._cache.get(cache_key)
        if cached is not None:
            return dict(cached)

        prefer_cloud = (
            (settings.stt_primary or "local").strip().lower() == "gemini"
            and self.allow_cloud_media
        )
        errors = []

        if prefer_cloud:
            try:
                res = await self._run_gemini_audio(audio_bytes, mime_type)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.warning("Gemini Audio STT failed, falling back to Local STT: %s", e)
                errors.append(f"gemini-audio: {e}")

            try:
                res = await self._run_local_stt(audio_bytes, mime_type)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.error("Local STT fallback failed: %s", e)
                errors.append(f"local-stt: {e}")
        else:
            # Local-first path
            try:
                res = await self._run_local_stt(audio_bytes, mime_type)
                self._cache.set(cache_key, res)
                return dict(res)
            except Exception as e:
                logger.warning("Local STT failed: %s", e)
                errors.append(f"local-stt: {e}")

            if self.allow_cloud_media:
                try:
                    res = await self._run_gemini_audio(audio_bytes, mime_type)
                    self._cache.set(cache_key, res)
                    return dict(res)
                except Exception as e:
                    logger.error("Gemini Audio fallback failed: %s", e)
                    errors.append(f"gemini-audio: {e}")

        raise RuntimeError(f"STT transcription failed ({'; '.join(errors) or 'no engine available'})")


stt_service = STTService()
