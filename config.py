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
    OPENAI_API_KEY = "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"
    
    # Allow form data processing
    WTF_CSRF_ENABLED = False
