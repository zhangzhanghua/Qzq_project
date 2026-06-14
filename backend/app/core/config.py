from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "煤矿设备检修监管平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./coal_maintenance.db"
    DATABASE_ECHO: bool = False
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT配置
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60 * 24  # 24小时
    
    # FTP配置
    FTP_HOST: str = "localhost"
    FTP_PORT: int = 21
    FTP_USERNAME: str = ""
    FTP_PASSWORD: str = ""
    FTP_BASE_PATH: str = "/maintenance"
    FTP_USE_SFTP: bool = False
    
    # 文件上传配置
    MAX_UPLOAD_SIZE: int = 2 * 1024 * 1024 * 1024  # 2GB
    ALLOWED_EXTENSIONS: list = ["jpg", "jpeg", "png", "gif", "mp4", "avi", "mov", "doc", "docx", "pdf", "xls", "xlsx"]
    
    # Celery配置
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # APScheduler配置
    SCHEDULER_API_ENABLED: bool = True
    
    # CORS配置
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8080"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
