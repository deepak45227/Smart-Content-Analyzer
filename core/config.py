from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

root = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    DATABASE_URL: str
    GOOGLE_API_KEY: str

  
    model_config = SettingsConfigDict(
        env_file=root, 
        extra="ignore"
    )


Config = Settings()
