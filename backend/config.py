from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "Paper Agent"
    VERSION: str = "0.1.0"
    
    # Database
    DATABASE_URL: str = "sqlite:///./paper_agent.db"
    
    # LLM
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    LLM_PROVIDER: str = "gemini" # gemini or openai
    
    # Scheduler
    # Default times: 7 AM and 7 PM
    SCHEDULE_HOURS: list[int] = [7, 19]

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
