"""Configuración de la aplicación: lee las variables del archivo .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    supabase_url: str
    supabase_publishable_key: str = ""
    supabase_secret_key: str = ""
    database_url: str
    cors_origins: str = "http://localhost:5173"
    timezone: str = "America/Mexico_City"  # zona horaria de la empresa

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
