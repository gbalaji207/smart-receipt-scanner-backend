from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    # App Info
    app_name: str = "Receipt Scanner API"
    app_version: str = "1.0.0"
    app_description: str = "AI-powered receipt scanning with GPT-4 Vision"

    # File Upload Settings
    max_file_size: int = 5 * 1024 * 1024  # 5MB
    allowed_extensions: set[str] = {"jpg", "jpeg", "png", "webp"}
    
    # OpenAI Settings
    openai_api_key: str
    openai_model: str = "gpt-4-vision-preview"
    openai_max_tokens: int = 500
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """
    Returns cached settings instance.
    """
    return Settings()