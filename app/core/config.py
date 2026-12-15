from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY : str
    EMAIL : str
    ALGORITHM : str
    ACCESS_TOKEN_TIME : int = 30
    BROKER_URL:str
    BACKEND_URL:str
    POSTGRES_USER:str
    POSTGRES_PASSWORD:str
    POSTGRES_DB:str
    GEMINI_API_KEY:str = ""

settings = Settings()