from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/organizations"
    api_key: str = "test-api-key"

    class Config:
        env_file = ".env"


settings = Settings()
