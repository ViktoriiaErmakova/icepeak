import logging
from telegram import Bot
from telegram.error import TelegramError
from telegram.request import HTTPXRequest

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, token):
        self.token = token
        
        # Configure HTTP client with increased connection pool
        request = HTTPXRequest(
            connection_pool_size=10,  # Increase pool size
            pool_timeout=20.0,        # Increase timeout
            read_timeout=30.0,        # Read timeout
            write_timeout=30.0,       # Write timeout
            connect_timeout=10.0      # Connection timeout
        )
        
        self.bot = Bot(token=token, request=request)
        
    async def send_message(self, chat_id, text, parse_mode='HTML', reply_markup=None):
        """Send message to user"""
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
            return True
        except TelegramError as e:
            logger.error(f"Error sending message: {e}")
            return False
    
    async def answer_callback_query(self, callback_query_id, text=None):
        """Answer callback query (removes "loading" from button)"""
        try:
            await self.bot.answer_callback_query(
                callback_query_id=callback_query_id,
                text=text
            )
            return True
        except TelegramError as e:
            logger.error(f"Error answering callback query: {e}")
            return False