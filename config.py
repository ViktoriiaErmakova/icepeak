import os
# from dotenv import load_dotenv
# load_dotenv()  # Отключаем загрузку .env, так как переменные захардкожены

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://itconnectdb:uK9-22Z-nkF-k6F@rc1a-fj9qls9h3n5pn3v9.mdb.yandexcloud.net:6432/itconnectdb",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SWAGGER = {
        "title": "IT Connect API",
        "uiversion": 3
    }

    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")
    TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET", "your_secret_key")

    # Allow form data in addition to JSON
    JSONIFY_PRETTYPRINT_REGULAR = True
    JSON_SORT_KEYS = False
    
    # OpenAI API Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Allow form data processing
    WTF_CSRF_ENABLED = False
