import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:1@localhost:5432/itconnectdb"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SWAGGER = {
        "title": "IT Connect API",
        "uiversion": 3
    }
    
    # Allow form data in addition to JSON
    JSONIFY_PRETTYPRINT_REGULAR = True
    JSON_SORT_KEYS = False
    
    # Allow form data processing
    WTF_CSRF_ENABLED = False