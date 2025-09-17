from flask import Flask
from config import Config
from extensions import db, migrate, swagger
from auth.routes import auth_bp
from event.routes import event_bp
from event.crud import event_crud_bp
from user.routes import user_bp
from topic.routes import topic_bp
from participant.routes import participant_bp
from participantSocial.routes import participant_social_bp
from admin.routes import admin_bp
from eventMaps.routes import event_map_bp
from participantQuestion.routes import participant_question_bp
from models import *  # чтобы swagger видел модели
import asyncio
import logging
import threading

# Telegram bot imports
from telegram_bot.bot import TelegramBot
from telegram_bot.command_handler import CommandHandler
from telegram.ext import Application, CommandHandler as TGCommandHandler, MessageHandler, CallbackQueryHandler, filters
from telegram import Update
from telegram.ext import ContextTypes

class IntegratedTelegramBot:
    def __init__(self):
        self.application = None
        self.bot_handler = None

    async def setup(self):
        """Настройка бота"""
        if not Config.TELEGRAM_BOT_TOKEN:
            logging.error("TELEGRAM_BOT_TOKEN не установлен!")
            return False

        # Создаем Application
        self.application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()

        # Создаем обработчик команд
        telegram_bot = TelegramBot(Config.TELEGRAM_BOT_TOKEN)
        self.bot_handler = CommandHandler(telegram_bot)

        # Добавляем обработчики команд
        self.application.add_handler(TGCommandHandler("start", self.handle_start))
        self.application.add_handler(TGCommandHandler("help", self.handle_help))
        self.application.add_handler(TGCommandHandler("events", self.handle_events))
        self.application.add_handler(TGCommandHandler("getusers", self.handle_get_users))
        self.application.add_handler(TGCommandHandler("test", self.handle_test))

        # Обработчик callback queries (кнопки)
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))

        # Обработчик всех остальных сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        logging.info("Telegram бот настроен успешно")
        return True

    async def handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_start(chat_id, user)

    async def handle_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /help"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_help(chat_id)

    async def handle_events(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /events"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_events(chat_id, user)

    async def handle_get_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /getUsers"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_get_users(chat_id)

    async def handle_test(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /test"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_test(chat_id)

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка callback queries (нажатия на кнопки)"""
        query = update.callback_query
        callback_data = {
            'data': query.data,
            'message': {'chat': {'id': query.message.chat.id}},
            'from': query.from_user.to_dict(),
            'id': query.id
        }
        await self.bot_handler._handle_callback_query(callback_data)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка обычных сообщений"""
        chat_id = update.effective_chat.id
        text = update.message.text
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_text_message(chat_id, text, user)

    async def start_polling(self):
        """Запуск polling"""
        logging.info("Запуск Telegram бота в режиме polling...")

        await self.application.initialize()
        await self.application.start()

        await self.application.updater.start_polling(
            poll_interval=1.0,
            timeout=10,
            bootstrap_retries=-1,
            read_timeout=5,
            write_timeout=5,
            connect_timeout=5
        )

        logging.info("🤖 Telegram бот запущен!")

def run_telegram_bot():
    """Запуск бота в отдельном потоке"""
    async def bot_main():
        bot = IntegratedTelegramBot()
        try:
            if await bot.setup():
                await bot.start_polling()
                # Держим бота живым
                try:
                    while True:
                        await asyncio.sleep(1)
                except (KeyboardInterrupt, asyncio.CancelledError):
                    logging.info("Остановка Telegram бота...")
                    if bot.application:
                        await bot.application.updater.stop()
                        await bot.application.stop()
                        await bot.application.shutdown()
            else:
                logging.error("Не удалось настроить Telegram бота")
        except Exception as e:
            logging.error(f"Ошибка в bot_main: {e}")
            if bot.application:
                try:
                    await bot.application.updater.stop()
                    await bot.application.stop()
                    await bot.application.shutdown()
                except:
                    pass

    # Запускаем в новом event loop
    loop = None
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot_main())
    except Exception as e:
        logging.error(f"Ошибка в Telegram боте: {e}")
    finally:
        if loop and not loop.is_closed():
            try:
                # Закрываем все pending tasks
                pending = asyncio.all_tasks(loop)
                for task in pending:
                    task.cancel()
                if pending:
                    loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
                loop.close()
            except Exception as e:
                logging.error(f"Ошибка при закрытии loop: {e}")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    swagger.init_app(app)   # ✅ important

    # register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(event_crud_bp)  # Main events API
    app.register_blueprint(event_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(topic_bp)
    app.register_blueprint(participant_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(participant_social_bp)
    app.register_blueprint(event_map_bp)
    app.register_blueprint(participant_question_bp)

    @app.route("/")
    def index():
        return {"message": "Flask API with integrated Telegram Bot running"}

    return app


if __name__ == "__main__":
    # Настраиваем логирование
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )

    app = create_app()

    # Запускаем Telegram бота только в основном процессе (избегаем дублирования при reloader)
    import os
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        # Это основной процесс после перезапуска reloader
        try:
            bot_thread = threading.Thread(target=run_telegram_bot, daemon=True)
            bot_thread.start()
            logging.info("🤖 Telegram бот запущен в основном процессе")
        except Exception as e:
            logging.error(f"Ошибка запуска Telegram бота: {e}")
            logging.info("Приложение продолжит работу без Telegram бота")
    else:
        logging.info("🤖 Ожидание запуска в основном процессе...")

    logging.info("🚀 Запуск Flask приложения с интегрированным Telegram ботом")
    logging.info("📱 Telegram бот: polling режим")
    logging.info("🌐 Flask API: http://localhost:5003")

    # Запускаем Flask
    app.run(debug=True, port=5003, use_reloader=True)
