import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Keys
    OPENWEATHERMAP_API_KEY: str = os.getenv("OPENWEATHERMAP_API_KEY", "")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./weather.db")
    
    # API Settings
    API_VERSION: str = "v1"
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

settings = Settings()
