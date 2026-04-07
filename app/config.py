from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key-replace-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    DATABASE_URL: str = "sqlite:///./libraryhub.db"

    LOAN_DURATION_DAYS: int = 14
    MAX_LOANS_PER_USER: int = 5
    FINE_PER_DAY: float = 0.50
    RESERVATION_EXPIRY_DAYS: int = 3


settings = Settings()
