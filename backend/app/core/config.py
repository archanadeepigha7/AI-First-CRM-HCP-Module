from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional

class Settings(BaseSettings):
    GROQ_API_KEY: str = Field(default="mock-key-for-now")
    DATABASE_URL: str = Field(default="postgresql://postgres:postgres@localhost:5432/products_db")
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
