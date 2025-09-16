import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://itconnectdb:uK9-22Z-nkF-k6F@rc1a-fj9qls9h3n5pn3v9.mdb.yandexcloud.net:6432/itconnectdb",
       ## "postgresql+psycopg://postgres:1@localhost:5432/itconnectdb"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SWAGGER = {
        "title": "IT Connect API",
        "uiversion": 3
    }
