import logging
import aiohttp
from telegram_bot.bot import TelegramBot
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

logger = logging.getLogger(__name__)

class CommandHandler:
    def __init__(self, bot: TelegramBot):
        self.bot = bot
        self.api_base_url = "http://localhost:5003/api"
        
    async def _handle_command(self, chat_id, command, user):
        """Обрабатывает команды"""
        command = command.lower().strip()
        logger.info(f"Получена команда: '{command}' от chat_id: {chat_id}")
        
        if command == '/start':
            await self._handle_start(chat_id, user)
        elif command == '/help':
            await self._handle_help(chat_id)
        elif command == '/events':
            await self._handle_events(chat_id, user)
        elif command == '/getusers':
            await self._handle_get_users(chat_id)
        elif command == '/test':
            await self._handle_test(chat_id)
        else:
            logger.warning(f"Неизвестная команда: '{command}'")
            await self.bot.send_message(
                chat_id, 
                "Неизвестная команда. Используйте /help для списка доступных команд."
            )
    
    async def _handle_start(self, chat_id, user):
        """Обработка команды /start"""
        logger.info(f"Обрабатываю команду /start для пользователя: {user}")
        
        # Создаем или обновляем пользователя в базе данных
        db_user = await self._create_or_update_user(user, chat_id)
        
        user_name = user.get('first_name', 'пользователь')
        
        if db_user:
            welcome_text = f"""👋 Привет, {user_name}!

✅ Вы успешно зарегистрированы в системе IT Connect!

📋 Доступные команды:
/events - Список мероприятий
/help - Помощь
/getUsers - Список пользователей

Для начала работы используйте /events"""
        else:
            welcome_text = f"""👋 Привет, {user_name}!

⚠️ Произошла ошибка при регистрации, но вы можете продолжить использовать бота.

📋 Доступные команды:
/events - Список мероприятий
/help - Помощь
/getUsers - Список пользователей

Для начала работы используйте /events"""
        
        await self.bot.send_message(chat_id, welcome_text)
    
    async def _handle_help(self, chat_id):
        """Обработка команды /help"""
        logger.info(f"Обрабатываю команду /help для chat_id: {chat_id}")
        
        help_text = """📋 Доступные команды:

/start - Начать работу с ботом
/events - Показать список мероприятий
/getUsers - Показать список пользователей
/test - Тестовая команда
/help - Показать эту справку

Для получения списка мероприятий используйте /events"""
        
        try:
            await self.bot.send_message(chat_id, help_text)
            logger.info(f"Справка отправлена для chat_id: {chat_id}")
        except Exception as e:
            logger.error(f"Ошибка отправки справки: {e}")
    
    async def _handle_test(self, chat_id):
        """Обработка команды /test"""
        logger.info(f"Обрабатываю команду /test для chat_id: {chat_id}")
        
        try:
            from datetime import datetime
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            test_text = f"""🧪 Тестовая команда выполнена успешно!
        
✅ Бот работает корректно
🕒 Время: {current_time}
🆔 Chat ID: {chat_id}

Это сообщение должно приходить только один раз."""
            
            await self.bot.send_message(chat_id, test_text)
            logger.info(f"Тестовое сообщение отправлено для chat_id: {chat_id}")
        except Exception as e:
            logger.error(f"Ошибка отправки тестового сообщения: {e}")
    
    async def _handle_events(self, chat_id, user):
        """Обработка команды /events"""
        
        # Список ближайших мероприятий
        events = [
            "Python Meetup - 15 января 2024",
            "Web Development Workshop - 20 января 2024", 
            "DevOps Conference - 25 января 2024",
            "AI & Machine Learning - 30 января 2024"
        ]
        
        # Создаем кнопки для каждого мероприятия
        keyboard = []
        for i, event in enumerate(events):
            keyboard.append([InlineKeyboardButton(
                event, 
                callback_data=f"register_event_{i}"
            )])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message_text = "📅 Вот ближайшие мероприятия:"
        
        await self.bot.send_message(
            chat_id, 
            message_text,
            reply_markup=reply_markup
        )
    
    async def _handle_get_users(self, chat_id):
        """Обработка команды /getUsers"""
        logger.info(f"Обрабатываю команду /getUsers для chat_id: {chat_id}")
        
        try:
            users_data = await self._get_users_list(5)
            
            if not users_data:
                await self.bot.send_message(chat_id, "❌ Ошибка получения списка пользователей")
                return
            
            users = users_data.get('users', [])
            total_users = users_data.get('total', 0)
            
            if not users:
                await self.bot.send_message(chat_id, "📝 Список пользователей пуст")
                return
            
            # Формируем красивое сообщение со списком пользователей
            message_lines = ["👥 Список пользователей (первые 5):"]
            message_lines.append("")
            
            for i, user in enumerate(users, 1):
                user_name = user.get('name') or 'Без имени'
                user_login = user.get('login', 'Без логина')
                user_id = user.get('id', 'N/A')
                
                # Проверяем, это пользователь из Telegram
                is_telegram_user = user_login.startswith('tg_')
                telegram_icon = "📱" if is_telegram_user else "💻"
                
                message_lines.append(f"{i}. {telegram_icon} {user_name}")
                message_lines.append(f"   ID: {user_id} | Login: {user_login}")
                message_lines.append("")
            
            message_lines.append(f"📊 Всего пользователей в системе: {total_users}")
            
            response_text = "\n".join(message_lines)
            await self.bot.send_message(chat_id, response_text)
            
        except Exception as e:
            logger.error(f"Ошибка в _handle_get_users: {e}")
            await self.bot.send_message(chat_id, "❌ Произошла ошибка при получении списка пользователей")
    
    async def _handle_callback_query(self, callback_query):
        """Обработка нажатий на inline кнопки"""
        
        callback_data = callback_query.get('data', '')
        chat_id = callback_query.get('message', {}).get('chat', {}).get('id')
        user = callback_query.get('from', {})
        
        if not chat_id:
            logger.warning("Не удалось получить chat_id из callback_query")
            return
        
        # Обработка регистрации на мероприятие
        if callback_data.startswith('register_event_'):
            event_index = int(callback_data.split('_')[-1])
            
            # Список мероприятий (должен совпадать с тем, что в _handle_events)
            events = [
                "Python Meetup - 15 января 2024",
                "Web Development Workshop - 20 января 2024", 
                "DevOps Conference - 25 января 2024",
                "AI & Machine Learning - 30 января 2024"
            ]
            
            if 0 <= event_index < len(events):
                event_name = events[event_index]
                response_text = f"✅ Вы зарегистрировались на мероприятие {event_name}"
            else:
                response_text = "❌ Ошибка: мероприятие не найдено"
            
            await self.bot.send_message(chat_id, response_text)
        
        # Отвечаем на callback query (убираем "часики" с кнопки)
        await self.bot.answer_callback_query(callback_query.get('id'))
    
    async def _handle_text_message(self, chat_id, text, user):
        """Обработка обычных текстовых сообщений"""
        response = f"Вы написали: {text}\n\nИспользуйте /help для списка команд."
        await self.bot.send_message(chat_id, response)
    
    async def _create_or_update_user(self, telegram_user, chat_id):
        """Создает или обновляет пользователя в базе данных"""
        try:
            # Сначала проверяем, есть ли пользователь с таким dialog_id
            existing_user = await self._get_user_by_dialog_id(str(chat_id))
            
            if existing_user:
                logger.info(f"Пользователь уже существует: {existing_user.get('login')}")
                return existing_user
            
            # Создаем нового пользователя
            user_data = {
                'login': f"tg_{telegram_user.get('id')}",
                'password': f"telegram_user_{telegram_user.get('id')}",
                'name': f"{telegram_user.get('first_name', '')} {telegram_user.get('last_name', '')}".strip(),
                'dialog_id': str(chat_id),
                'status': 1  # Активный статус по умолчанию
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.api_base_url}/users/", json=user_data, timeout=5) as response:
                    if response.status == 201:
                        user_info = await response.json()
                        logger.info(f"Пользователь создан: {user_info}")
                        return user_info.get('user')
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка создания пользователя: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Ошибка при создании/обновлении пользователя: {e}")
            return None
    
    async def _get_user_by_dialog_id(self, dialog_id):
        """Получает пользователя по dialog_id"""
        try:
            # Получаем всех пользователей и ищем по dialog_id
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/", timeout=5) as response:
                    if response.status == 200:
                        users_data = await response.json()
                        users = users_data.get('users', [])
                        
                        for user in users:
                            if user.get('dialog_id') == dialog_id:
                                return user
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка при поиске пользователя: {e}")
            return None
    
    async def _get_users_list(self, limit=5):
        """Получает список пользователей"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/?per_page={limit}", timeout=5) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка получения списка пользователей: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Ошибка при получении списка пользователей: {e}")
            return None
