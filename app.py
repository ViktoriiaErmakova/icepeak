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
from models import *  # so swagger can see models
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
        """Bot setup"""
        if not Config.TELEGRAM_BOT_TOKEN:
            logging.error("TELEGRAM_BOT_TOKEN is not set!")
            return False

        # Create Application
        self.application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()

        # Create command handler
        telegram_bot = TelegramBot(Config.TELEGRAM_BOT_TOKEN)
        self.bot_handler = CommandHandler(telegram_bot)

        # Add command handlers
        self.application.add_handler(TGCommandHandler("start", self.handle_start))
        self.application.add_handler(TGCommandHandler("help", self.handle_help))
        self.application.add_handler(TGCommandHandler("events", self.handle_events))
        self.application.add_handler(TGCommandHandler("getusers", self.handle_get_users))
        self.application.add_handler(TGCommandHandler("meet", self.handle_meet))
        self.application.add_handler(TGCommandHandler("debug_user", self.handle_debug_user))
        self.application.add_handler(TGCommandHandler("test_callback", self.handle_test_callback))
        self.application.add_handler(TGCommandHandler("test", self.handle_test))

        # Callback query handler (buttons)
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))

        # Handler for all other messages
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        logging.info("Telegram bot configured successfully")
        return True

    async def handle_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_start(chat_id, user)

    async def handle_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_help(chat_id)

    async def handle_events(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /events command"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_events(chat_id, user)

    async def handle_get_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /getUsers command"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_get_users(chat_id)

    async def handle_meet(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /meet command"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_meet_person(chat_id, user)

    async def handle_debug_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /debug_user command"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_debug_user(chat_id, user)

    async def handle_test_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /test_callback command"""
        chat_id = update.effective_chat.id
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_test_callback(chat_id, user)

    async def handle_test(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /test command"""
        chat_id = update.effective_chat.id
        await self.bot_handler._handle_test(chat_id)

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries (button presses)"""
        query = update.callback_query
        callback_data = {
            'data': query.data,
            'message': {'chat': {'id': query.message.chat.id}},
            'from': query.from_user.to_dict(),
            'id': query.id
        }
        await self.bot_handler._handle_callback_query(callback_data)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular messages"""
        chat_id = update.effective_chat.id
        text = update.message.text
        user = update.effective_user.to_dict()
        await self.bot_handler._handle_text_message(chat_id, text, user)

    async def start_polling(self):
        """Start polling"""
        logging.info("Starting Telegram bot in polling mode...")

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

        logging.info("🤖 Telegram bot started!")

def run_telegram_bot():
    """Start bot in separate thread"""
    async def bot_main():
        bot = IntegratedTelegramBot()
        try:
            if await bot.setup():
                await bot.start_polling()
                # Keep bot alive
                try:
                    while True:
                        await asyncio.sleep(1)
                except (KeyboardInterrupt, asyncio.CancelledError):
                    logging.info("Stopping Telegram bot...")
                    if bot.application:
                        await bot.application.updater.stop()
                        await bot.application.stop()
                        await bot.application.shutdown()
            else:
                logging.error("Failed to configure Telegram bot")
        except Exception as e:
            logging.error(f"Error in bot_main: {e}")
            if bot.application:
                try:
                    await bot.application.updater.stop()
                    await bot.application.stop()
                    await bot.application.shutdown()
                except:
                    pass

    # Start in new event loop
    loop = None
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot_main())
    except Exception as e:
        logging.error(f"Error in Telegram bot: {e}")
    finally:
        if loop and not loop.is_closed():
            try:
                # Close all pending tasks
                pending = asyncio.all_tasks(loop)
                for task in pending:
                    task.cancel()
                if pending:
                    loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
                loop.close()
            except Exception as e:
                logging.error(f"Error closing loop: {e}")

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
    # Configure logging
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )

    app = create_app()

    # Start Telegram bot only in main process (avoid duplication with reloader)
    import os
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        # This is the main process after reloader restart
        try:
            bot_thread = threading.Thread(target=run_telegram_bot, daemon=True)
            bot_thread.start()
            logging.info("🤖 Telegram bot started in main process")
        except Exception as e:
            logging.error(f"Error starting Telegram bot: {e}")
            logging.info("Application will continue without Telegram bot")
    else:
        logging.info("🤖 Waiting for startup in main process...")

    logging.info("🚀 Starting Flask application with integrated Telegram bot")
    logging.info("📱 Telegram bot: polling mode")
    logging.info("🌐 Flask API: http://localhost:5003")

    # Start Flask
    app.run(debug=True, port=5003, use_reloader=True)
