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
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """
    Returns cached settings instance.
    """
    return Settings()