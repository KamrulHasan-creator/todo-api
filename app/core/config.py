"""
Application configuration.

Loads settings from the .env file so secrets (like SECRET_KEY) never
live directly in the source code. Pydantic-settings validates the
values automatically.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database connection string. SQLite by default so the project
    # works out of the box; swap to a PostgreSQL URL later without
    # changing any application code.
    database_url: str = "sqlite:///./todo.db"

    # JWT settings
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# A single, shared Settings instance used across the whole app.
settings = Settings()
