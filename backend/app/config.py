from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://username:password@localhost:5432/video_processing_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # File Storage
    upload_dir: str = "./uploads"
    processed_dir: str = "./processed"
    temp_dir: str = "./temp"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    
    # Security
    secret_key: str = "your-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Video Processing
    max_file_size: int = 500 * 1024 * 1024  # 500MB
    allowed_video_formats: list = [".mp4", ".avi", ".mov", ".mkv", ".webm"]
    allowed_image_formats: list = [".jpg", ".jpeg", ".png", ".gif", ".bmp"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()

# Ensure directories exist
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.processed_dir, exist_ok=True)
os.makedirs(settings.temp_dir, exist_ok=True)
