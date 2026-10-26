# pyrefly: ignore [missing-import]
import logging
from typing import Dict, Any
from app.services.llm.gemini_svc import GeminiClient

logger = logging.getLogger("STTService")

class STTService:
    def __init__(self):
        self._gemini = None
        self._local_model = None

    @property
    def gemini(self) -> GeminiClient:
        if self._gemini is None:
            self._gemini = GeminiClient()
        return self._gemini

    async def transcribe(self, audio_bytes: bytes, mime_type: str = "audio/mp3") -> Dict[str, Any]:
        """
        Nhận diện giọng nói tiếng Việt từ file âm thanh:
        Ưu tiên local model nếu có sẵn, fallback sang Gemini Audio.
        """
        # 1. Thử local model nếu có
        if self._local_model:
            try:
                # Local whisper inference
                pass
            except Exception as e:
                logger.warning(f"Local STT failed: {e}")

        # 2. Gemini Multimodal Audio Provider
        try:
            text = await self.gemini.transcribe_audio(audio_bytes, mime_type)
            return {
                "text": text,
                "transcript": text,
                "confidence": 0.95
            }
        except Exception as e:
            logger.error(f"STT transcription failed: {e}")
            raise e

stt_service = STTService()
