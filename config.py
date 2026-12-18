import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "buildtrack-college-project-secret")
    DATABASE_URL = os.getenv("DATABASE_URL")