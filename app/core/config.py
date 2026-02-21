from pydantic_settings import BaseSettings
from app.core.logging import LogConfig

class Settings(BaseSettings):
    app_name: str = "Invoice System API"
    debug: bool = False
    log_level: str = "DEBUG"
    server_host: str = "0.0.0.0"
    server_port: int = 8080
    log_config: LogConfig = LogConfig(level=log_level)

    class Config:
        env_file = ".env"

settings = Settings()