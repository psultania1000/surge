from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables, e.g. DATABASE_URL."""

    database_url: str = "postgresql+psycopg://surge@127.0.0.1:55432/surge"
    db_pool_size: int = 10
    db_connect_timeout: int = 2


settings = Settings()
