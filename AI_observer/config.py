from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./ai_observer.db"
    MODEL_DRIFT_THRESHOLD: float = 0.1
    PERFORMANCE_THRESHOLD: float = 0.7
    COST_UNIT: str = "USD"

    class Config:
        env_file = ".env"


settings = Settings()
