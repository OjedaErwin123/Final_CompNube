from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/clinica_db"
    APP_NAME: str = "Clínica API"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"

settings = Settings()
