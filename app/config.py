from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """
    Contains global configuration settings for API including LLM models and database attributes.
    """
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "sqlite:///./movies.db"
    LOG_LEVEL: str = "info"

    # Currently empty can add configs later

settings = Settings()