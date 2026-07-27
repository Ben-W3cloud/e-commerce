from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    app_name: str = "ECommerce API"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "test-secret-key-for-development-only"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    database_url: str = "sqlite+aiosqlite:///:memory:"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra='ignore',
        env_ignore=['DEBUG']
    )

    @field_validator('debug', mode='before')
    @classmethod
    def parse_debug(cls, v):
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            # Handle various string representations of boolean
            v_lower = v.lower().strip()
            if v_lower in ('true', '1', 'yes', 'on'):
                return True
            elif v_lower in ('false', '0', 'no', 'off', 'release'):
                return False
            # If it's not a recognized boolean string, try to convert or use default
            try:
                return bool(int(v))
            except (ValueError, TypeError):
                return True  # default to True for unrecognized values
        return bool(v) if v is not None else True

    @field_validator('database_url', mode='before')
    @classmethod
    def parse_database_url(cls, v):
        if v and isinstance(v, str) and 'postgresql' in v and 'asyncpg' not in v:
            return v.replace('postgresql://', 'postgresql+asyncpg://')
        return v


settings = Settings()
