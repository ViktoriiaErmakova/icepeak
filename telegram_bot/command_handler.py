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
        """Handles commands"""
        command = command.lower().strip()
        logger.info(f"Received command: '{command}' from chat_id: {chat_id}")
        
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
            logger.warning(f"Unknown command: '{command}'")
            await self.bot.send_message(
                chat_id, 
                "Unknown command. Use /help for list of available commands."
            )
    
    async def _handle_start(self, chat_id, user):
        """Handle /start command"""
        logger.info(f"Processing /start command for user: {user}")
        
        # Create or update user in database
        db_user = await self._create_or_update_user(user, chat_id)
        
        user_name = user.get('first_name', 'user')
        
        if db_user:
            welcome_text = f"""👋 Hello, {user_name}!

✅ You have been successfully registered in the IT Connect system!

📋 Available commands:
/events - List of events
/help - Help
/getUsers - List of users

To get started, use /events"""
        else:
            welcome_text = f"""👋 Hello, {user_name}!

⚠️ An error occurred during registration, but you can continue using the bot.

📋 Available commands:
/events - List of events
/help - Help
/getUsers - List of users

To get started, use /events"""
        
        await self.bot.send_message(chat_id, welcome_text)
    
    async def _handle_help(self, chat_id):
        """Handle /help command"""
        logger.info(f"Processing /help command for chat_id: {chat_id}")
        
        help_text = """📋 Available commands:

/start - Start working with the bot
/events - Show list of events
/getUsers - Show list of users
/test - Test command
/help - Show this help

To get the list of events, use /events"""
        
        try:
            await self.bot.send_message(chat_id, help_text)
            logger.info(f"Help sent for chat_id: {chat_id}")
        except Exception as e:
            logger.error(f"Error sending help: {e}")
    
    async def _handle_test(self, chat_id):
        """Handle /test command"""
        logger.info(f"Processing /test command for chat_id: {chat_id}")
        
        try:
            from datetime import datetime
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            test_text = f"""🧪 Test command completed successfully!
        
✅ Bot is working correctly
🕒 Time: {current_time}
🆔 Chat ID: {chat_id}

This message should only come once."""
            
            await self.bot.send_message(chat_id, test_text)
            logger.info(f"Test message sent for chat_id: {chat_id}")
        except Exception as e:
            logger.error(f"Error sending test message: {e}")
    
    async def _handle_events(self, chat_id, user):
        """Handle /events command"""
        logger.info(f"Processing /events command for chat_id: {chat_id}")
        
        try:
            # Fetch real events from API
            events_data = await self._get_events_list(limit=10)
            
            if not events_data:
                await self.bot.send_message(chat_id, "❌ Error getting events list")
                return
            
            events = events_data.get('events', [])
            
            if not events:
                await self.bot.send_message(chat_id, "📝 No events available")
                return
            
            # Create buttons for each event
            keyboard = []
            for i, event in enumerate(events):
                event_name = event.get('name', 'Unnamed Event')
                event_time = event.get('event_time', '')
                event_type = event.get('type_name', '')
                
                # Format event display text
                if event_time:
                    try:
                        from datetime import datetime
                        event_date = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
                        formatted_time = event_date.strftime('%Y-%m-%d %H:%M')
                        display_text = f"{event_name} - {formatted_time}"
                    except:
                        display_text = f"{event_name} - {event_time}"
                else:
                    display_text = event_name
                
                # Add event type if available
                if event_type:
                    display_text += f" ({event_type})"
                
                # Truncate if too long for button
                if len(display_text) > 60:
                    display_text = display_text[:57] + "..."
                
                keyboard.append([InlineKeyboardButton(
                    display_text, 
                    callback_data=f"register_event_{event.get('id', i)}"
                )])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            message_text = f"📅 Here are the upcoming events ({len(events)} total):"
            
            await self.bot.send_message(
                chat_id, 
                message_text,
                reply_markup=reply_markup
            )
            logger.info(f"Events list sent for chat_id: {chat_id}")
            
        except Exception as e:
            logger.error(f"Error in _handle_events: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while getting events")
    
    async def _handle_get_users(self, chat_id):
        """Handle /getUsers command"""
        logger.info(f"Processing /getUsers command for chat_id: {chat_id}")
        
        try:
            users_data = await self._get_users_list(5)
            
            if not users_data:
                await self.bot.send_message(chat_id, "❌ Error getting user list")
                return
            
            users = users_data.get('users', [])
            total_users = users_data.get('total', 0)
            
            if not users:
                await self.bot.send_message(chat_id, "📝 User list is empty")
                return
            
            # Create beautiful message with user list
            message_lines = ["👥 User list (first 5):"]
            message_lines.append("")
            
            for i, user in enumerate(users, 1):
                user_name = user.get('name') or 'No name'
                user_login = user.get('login', 'No login')
                user_id = user.get('id', 'N/A')
                
                # Check if this is a Telegram user
                is_telegram_user = user_login.startswith('tg_')
                telegram_icon = "📱" if is_telegram_user else "💻"
                
                message_lines.append(f"{i}. {telegram_icon} {user_name}")
                message_lines.append(f"   ID: {user_id} | Login: {user_login}")
                message_lines.append("")
            
            message_lines.append(f"📊 Total users in system: {total_users}")
            
            response_text = "\n".join(message_lines)
            await self.bot.send_message(chat_id, response_text)
            
        except Exception as e:
            logger.error(f"Error in _handle_get_users: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while getting user list")
    
    async def _handle_callback_query(self, callback_query):
        """Handle inline button presses"""
        
        callback_data = callback_query.get('data', '')
        chat_id = callback_query.get('message', {}).get('chat', {}).get('id')
        user = callback_query.get('from', {})
        
        if not chat_id:
            logger.warning("Could not get chat_id from callback_query")
            return
        
        # Handle event registration
        if callback_data.startswith('register_event_'):
            event_id = int(callback_data.split('_')[-1])
            
            try:
                # Get event details from API
                event_data = await self._get_event_by_id(event_id)
                
                if event_data:
                    event_name = event_data.get('name', 'Unnamed Event')
                    event_time = event_data.get('event_time', '')
                    event_type = event_data.get('type_name', '')
                    
                    # Format event info
                    event_info = event_name
                    if event_time:
                        try:
                            from datetime import datetime
                            event_date = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
                            formatted_time = event_date.strftime('%Y-%m-%d %H:%M')
                            event_info += f" ({formatted_time})"
                        except:
                            event_info += f" ({event_time})"
                    
                    if event_type:
                        event_info += f" - {event_type}"
                    
                    response_text = f"✅ You have registered for event: {event_info}"
                else:
                    response_text = "❌ Error: event not found"
                
                await self.bot.send_message(chat_id, response_text)
                
            except Exception as e:
                logger.error(f"Error handling event registration: {e}")
                await self.bot.send_message(chat_id, "❌ Error processing event registration")
        
        # Answer callback query (remove "loading" from button)
        await self.bot.answer_callback_query(callback_query.get('id'))
    
    async def _handle_text_message(self, chat_id, text, user):
        """Handle regular text messages"""
        response = f"You wrote: {text}\n\nUse /help for command list."
        await self.bot.send_message(chat_id, response)
    
    async def _create_or_update_user(self, telegram_user, chat_id):
        """Create or update user in database"""
        try:
            # First check if user with this dialog_id exists
            existing_user = await self._get_user_by_dialog_id(str(chat_id))
            
            if existing_user:
                logger.info(f"User already exists: {existing_user.get('login')}")
                return existing_user
            
            # Create new user
            user_data = {
                'login': f"tg_{telegram_user.get('id')}",
                'password': f"telegram_user_{telegram_user.get('id')}",
                'name': f"{telegram_user.get('first_name', '')} {telegram_user.get('last_name', '')}".strip(),
                'dialog_id': str(chat_id),
                'status': 1  # Active status by default
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.api_base_url}/users/", json=user_data, timeout=5) as response:
                    if response.status == 201:
                        user_info = await response.json()
                        logger.info(f"User created: {user_info}")
                        return user_info.get('user')
                    else:
                        error_text = await response.text()
                        logger.error(f"Error creating user: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Error creating/updating user: {e}")
            return None
    
    async def _get_user_by_dialog_id(self, dialog_id):
        """Get user by dialog_id"""
        try:
            # Get all users and search by dialog_id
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
            logger.error(f"Error searching for user: {e}")
            return None
    
    async def _get_users_list(self, limit=5):
        """Get user list"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/?per_page={limit}", timeout=5) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"Error getting user list: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Error getting user list: {e}")
            return None
    
    async def _get_events_list(self, limit=10):
        """Get events list"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/events/?per_page={limit}", timeout=5) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"Error getting events list: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Error getting events list: {e}")
            return None
    
    async def _get_event_by_id(self, event_id):
        """Get event by ID"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/events/{event_id}", timeout=5) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"Error getting event {event_id}: {error_text}")
                        return None
                
        except Exception as e:
            logger.error(f"Error getting event {event_id}: {e}")
            return None
