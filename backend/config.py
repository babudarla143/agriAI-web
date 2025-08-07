# app/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = (
        "postgresql://postgres:B6CKX4CrQRzDRNY81bKv"
        "@main-database.cutss4svfc0w.ap-south-1.rds.amazonaws.com:5432/master_data"
    )

    class Config:
        env_file = ".env"

settings = Settings()
