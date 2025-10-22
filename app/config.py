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
    
    # Image Validation Settings
    min_image_dimension: int = 100  # Minimum width or height in pixels
    
    # Image Optimization Settings (for Vision API)
    vision_max_dimension: int = 2000  # Max dimension for Vision API
    vision_jpeg_quality: int = 85     # JPEG compression quality
    vision_output_format: str = "JPEG"  # Output format for Vision API

    # OpenAI Settings
    openai_api_key: str
    openai_model: str = "gpt-4.1-mini"
    openai_max_tokens: int = 1000
    openai_temperature: float = 0.1
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """
    Returns cached settings instance.
    """
    return Settings()