# pyrefly: ignore [missing-import]
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Gemini LLM configuration
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_fallback_models: str = "gemini-2.5-flash-lite,gemini-2.0-flash"
    gemini_voice_model: str = "gemini-2.5-flash"
    gemini_disable_thinking: bool = True

    # Privacy-first Local Media configuration
    strict_local_media_privacy: bool = True
    stt_primary: str = "local"  # "local" | "gemini"
    ocr_primary: str = "local"  # "local" | "gemini"
    preload_local_stt: bool = True
    preload_paddle_ocr: bool = True

    # Local STT (Faster-Whisper / PhoWhisper CTranslate2) CPU tuning
    enable_local_stt: bool = True
    local_stt_model: str = "small"
    local_stt_device: str = "cpu"
    local_stt_compute_type: str = "int8"
    local_stt_beam_size: int = 1
    local_stt_cpu_threads: int = 4
    local_stt_timeout_s: float = 8.5

    # Local OCR (PaddleOCR) & Image preprocessing
    ocr_max_image_dim: int = 1280
    ocr_jpeg_quality: int = 82
    paddle_ocr_timeout_s: float = 13.0

    # Caching & Resilience
    cache_ttl_seconds: int = 120
    cache_max_size: int = 256
    circuit_failure_threshold: int = 3
    circuit_cooldown_seconds: float = 20.0

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @property
    def fallback_model_list(self) -> List[str]:
        return [
            m.strip()
            for m in (self.gemini_fallback_models or "").split(",")
            if m and m.strip()
        ]


settings = Settings()
