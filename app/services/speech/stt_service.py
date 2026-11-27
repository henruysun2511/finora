# pyrefly: ignore [missing-import]
import asyncio
import logging
import os
import tempfile
from typing import Dict, Any

from app.core.config import settings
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


class STTService:
    def __init__(self):
        self._local_model = None
        self._local_available = None

    @property
    def gemini(self):
        return gemini_client

    def _get_local_model(self):
        if not settings.enable_local_stt:
            return None
        if self._local_available is False:
            return None
        if self._local_model is None:
            try:
                from faster_whisper import WhisperModel  # type: ignore

                logger.info(
                    f"Loading local STT model '{settings.local_stt_model}' "
                    f"(device={settings.local_stt_device}, compute={settings.local_stt_compute_type})..."
                )
                self._local_model = WhisperModel(
                    settings.local_stt_model,
                    device=settings.local_stt_device,
                    compute_type=settings.local_stt_compute_type,
                )
                self._local_available = True
            except Exception as e:
                logger.warning(f"Local STT unavailable, will use Gemini Audio fallback: {e}")
                self._local_available = False
                return None
        return self._local_model

    def _transcribe_local_sync(self, audio_bytes: bytes, mime_type: str) -> str:
        model = self._get_local_model()
        if model is None:
            return ""

        clean_mime = (mime_type or "audio/mp3").split(";")[0].strip().lower()
        suffix = _MIME_TO_EXT.get(clean_mime, ".mp3")
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            segments, _info = model.transcribe(
                tmp_path,
                language="vi",
                beam_size=5,
                vad_filter=True,
                initial_prompt=(
                    "Ghi chép chi tiêu tiếng Việt: ăn sáng, bún cá, phở bò, cà phê, "
                    "đổ xăng, mua sắm, chuyển khoản, 50 nghìn, 200 nghìn, 50k, 200k, triệu."
                ),
            )
            text = " ".join(seg.text.strip() for seg in segments if seg.text and seg.text.strip()).strip()
            return text
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    async def transcribe(self, audio_bytes: bytes, mime_type: str = "audio/mp3") -> Dict[str, Any]:
        """
        Nhận diện giọng nói tiếng Việt từ file âm thanh:
        Ưu tiên Faster-Whisper / PhoWhisper chạy local (bảo mật audio gốc),
        fallback sang Gemini Audio nếu local chưa sẵn sàng hoặc không nhận diện được.
        """
        # 1. Ưu tiên Local STT (chạy trong thread pool để không block event loop)
        if settings.enable_local_stt and self._local_available is not False:
            try:
                text = await asyncio.to_thread(self._transcribe_local_sync, audio_bytes, mime_type)
                if text:
                    return {
                        "text": text,
                        "transcript": text,
                        "confidence": 0.92,
                        "engine": f"faster-whisper-{settings.local_stt_model}",
                    }
            except Exception as e:
                logger.warning(f"Local STT failed, falling back to Gemini Audio: {e}")

        # 2. Fallback Gemini Multimodal Audio Provider
        try:
            text = await self.gemini.transcribe_audio(audio_bytes, mime_type)
            return {
                "text": text,
                "transcript": text,
                "confidence": 0.95,
                "engine": "gemini-audio",
            }
        except Exception as e:
            logger.error(f"STT transcription failed: {e}")
            raise e


stt_service = STTService()
