from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "SwipeLearning API"
    VERSION: str = "1.0.0"

    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/swipelearning"

    SECRET_KEY: str = "changeme-super-secret-key-for-jwt-swipelearning-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    class Config:
        env_file = ".env"


settings = Settings()
