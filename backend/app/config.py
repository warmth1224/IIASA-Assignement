from pydantic_settings import BaseSettings
from datetime import timedelta
import os

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./climate_data.db"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Upload settings
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 50
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost"]
    
    # App
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()