from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    redis_url: str
    cache_ttl_seconds: int = 3600
    debug: bool = False
    api_key: SecretStr | None = None


settings = Settings()
