import logging
from telegram import Bot
from telegram.error import TelegramError
from telegram.request import HTTPXRequest

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, token):
        self.token = token
        
        # Настраиваем HTTP-клиент с увеличенным пулом соединений
        request = HTTPXRequest(
            connection_pool_size=10,  # Увеличиваем размер пула
            pool_timeout=20.0,        # Увеличиваем таймаут
            read_timeout=30.0,        # Таймаут чтения
            write_timeout=30.0,       # Таймаут записи
            connect_timeout=10.0      # Таймаут подключения
        )
        
        self.bot = Bot(token=token, request=request)
        
    async def send_message(self, chat_id, text, parse_mode='HTML', reply_markup=None):
        """Отправляет сообщение пользователю"""
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup
            )
            return True
        except TelegramError as e:
            logger.error(f"Ошибка отправки сообщения: {e}")
            return False
    
    async def answer_callback_query(self, callback_query_id, text=None):
        """Отвечает на callback query (убирает "часики" с кнопки)"""
        try:
            await self.bot.answer_callback_query(
                callback_query_id=callback_query_id,
                text=text
            )
            return True
        except TelegramError as e:
            logger.error(f"Ошибка ответа на callback query: {e}")
            return False