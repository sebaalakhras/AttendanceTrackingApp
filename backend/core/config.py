"""
Configuration settings for Construction Attendance System
"""

import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Construction Attendance System"
    DEBUG: bool = Field(default=False, env="DEBUG")
    VERSION: str = "1.0.0"
    
    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/attendance_db",
        env="DATABASE_URL"
    )
    
    # Security
    SECRET_KEY: str = Field(
        default="your-secret-key-change-in-production",
        env="SECRET_KEY"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://localhost:8000",
        "https://your-mobile-app.com"
    ]
    
    # Face Recognition
    FACE_RECOGNITION_THRESHOLD: float = 0.6
    FACE_DETECTION_MODEL: str = "haarcascade_frontalface_default.xml"
    FACE_RECOGNITION_MODEL: str = "face_recognition_model.pkl"
    
    # Storage
    STORAGE_TYPE: str = "local"  # local, s3
    STORAGE_PATH: str = "./storage"
    AWS_S3_BUCKET: str = Field(default="", env="AWS_S3_BUCKET")
    AWS_ACCESS_KEY_ID: str = Field(default="", env="AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str = Field(default="", env="AWS_SECRET_ACCESS_KEY")
    
    # Redis (for caching and task queue)
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # External APIs
    ODOO_URL: str = Field(default="", env="ODOO_URL")
    ODOO_DB: str = Field(default="", env="ODOO_DB")
    ODOO_USERNAME: str = Field(default="", env="ODOO_USERNAME")
    ODOO_PASSWORD: str = Field(default="", env="ODOO_PASSWORD")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create settings instance
settings = Settings()

# Create storage directory if it doesn't exist
if settings.STORAGE_TYPE == "local":
    os.makedirs(settings.STORAGE_PATH, exist_ok=True)