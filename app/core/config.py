# pyrefly: ignore [missing-import]
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_voice_model: str = "gemini-3.5-flash-lite"
    enable_local_stt: bool = True
    local_stt_model: str = "small"
    local_stt_device: str = "cpu"
    local_stt_compute_type: str = "int8"
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()