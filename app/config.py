from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/devradar"
    secret_key: str = "change-me"
    docker_host: str = "unix:///var/run/docker.sock"
    alert_webhook_url: str = ""
    cpu_alert_threshold: float = 80.0
    memory_alert_threshold: float = 85.0
    restart_on_oom: bool = True

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
