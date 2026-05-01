from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ECommerce API"
    app_env: str = "development"
    debug: bool = True
    secret_key: str
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    database_url: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


settings = Settings()
