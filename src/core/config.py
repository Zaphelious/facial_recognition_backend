from functools import lru_cache
from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent

ENV_FILE_PATH = BASE_DIR / '.env'

class Settings(BaseSettings):
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    POSTGRES_PORT: int
    POSTGRES_HOST: str

    DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding='utf-8',
        case_sensitive=True
    )

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()