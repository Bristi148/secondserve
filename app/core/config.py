from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    secret_key: str
    database_url: str
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()