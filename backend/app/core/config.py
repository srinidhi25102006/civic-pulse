from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 3307
    DB_USER: str = "civicpulse"
    DB_PASSWORD: str = "civicpulse"
    DB_NAME: str = "civicpulse"
    FRONTEND_ORIGIN: str = "http://localhost:5173"
    JWT_SECRET: str
    JWT_EXPIRE_MINUTES: int = 30
    SEED_ADMIN_PASSWORD: str
    SEED_USER_PASSWORD: str

    class Config:
        env_file = ".env"


settings = Settings()
