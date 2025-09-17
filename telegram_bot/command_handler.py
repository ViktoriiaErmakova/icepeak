import logging
import aiohttp
from telegram_bot.bot import TelegramBot
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

logger = logging.getLogger(__name__)

class CommandHandler:
    def __init__(self, bot: TelegramBot):
        self.bot = bot
        self.api_base_url = "http://localhost:5003/api"
        # Simple in-memory state management for user interactions
        self.user_states = {}
        # User selected interests (temporary storage)
        self.user_selected_interests = {}
        
        # OpenAI questioning tracking
        self.user_question_tracking = {}
        
        # Available interest categories
        self.interest_categories = [
            "Job and professional field",
            "Hobbies and free time activities", 
            "Favorite movies, TV series, or books",
            "Pets",
            "Sports and physical activities",
            "Travel experiences",
            "Food preferences",
            "Music taste",
            "Humor and memes",
            "Alcohol and favorite drinks",
            "Hidden talents",
            "Childhood dreams",
            "Recent achievements",
            "Current challenges or goals"
        ]
        
    async def _handle_command(self, chat_id, command, user):
        """Handles commands"""
        command = command.lower().strip()
        logger.info(f"Received command: '{command}' from chat_id: {chat_id}")
        logger.info(f"Command comparison: '{command}' == '/test_users' -> {command == '/test_users'}")
        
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
        elif command == '/test_users':
            logger.info(f"TEST_USERS COMMAND DETECTED for chat_id: {chat_id}")
            await self.bot.send_message(chat_id, "🧪 TEST_USERS command received! Fetching user data...")
            await self._handle_test_users(chat_id)
        elif command == '/meet':
            await self._handle_meet_person(chat_id, user)
        elif command == '/debug_user':
            await self._handle_debug_user(chat_id, user)
        elif command == '/test_callback':
            await self._handle_test_callback(chat_id, user)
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
/meet - Meet a random person from the community
/help - Help
/getUsers - List of users

To get started, use /events"""
        else:
            welcome_text = f"""👋 Hello, {user_name}!

⚠️ An error occurred during registration, but you can continue using the bot.

📋 Available commands:
/events - List of events
/meet - Meet a random person from the community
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
/meet - Meet a random person from the community
/test - Test command
/test_users - Show all users by events with complete data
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
    
    async def _handle_test_users(self, chat_id):
        """Handle /test_users command - show all users data"""
        logger.info(f"Processing /test_users command for chat_id: {chat_id}")
        
        try:
            # Get all users
            users_data = await self._get_all_users()
            
            if not users_data:
                await self.bot.send_message(chat_id, "❌ No users found.")
                return
            
            # Build simple response
            response_parts = []
            response_parts.append("🧪 **TEST: All Users Data**\n")
            response_parts.append(f"Found {len(users_data)} users:\n")
            
            for i, user in enumerate(users_data):
                try:
                    user_id = user.get('id', 'N/A')
                    user_name = user.get('name') or 'No name'
                    user_login = user.get('login') or 'No login'
                    user_linkedin = user.get('linkedin_url') or 'Not provided'
                    user_interests = user.get('interests') or []
                    user_descriptions = user.get('topic_descriptions') or {}
                    user_social_desc = user.get('social_media_description') or 'Not generated'
                    user_participant_data = user.get('participant_data') or {}
                    # Handle null values properly
                    if user_interests is None:
                        user_interests = []
                    if user_descriptions is None:
                        user_descriptions = {}
                    
                    response_parts.append(f"**User {user_id}:**")
                    response_parts.append(f"  Name: {user_name}")
                    response_parts.append(f"  Login: {user_login}")
                    response_parts.append(f"  LinkedIn: {user_linkedin}")
                    response_parts.append(f"  Interests: {user_interests}")
                    response_parts.append(f"  Descriptions: {user_descriptions}")
                    response_parts.append(f"  Social Media Description: {user_social_desc}")
                    response_parts.append(f"  Participant Data: {user_participant_data}")
                    response_parts.append("")
                except Exception as e:
                    logger.error(f"Error processing user {i}: {e}")
                    response_parts.append(f"**User {i}:** Error processing user data: {str(e)}")
                    response_parts.append("")
            
            # Send the response
            full_response = "\n".join(response_parts)
            
            logger.info(f"Test users response length: {len(full_response)}")
            logger.info(f"Test users response preview: {full_response[:200]}...")
            
            if len(full_response) > 4000:  # Telegram message limit
                # Send in chunks
                chunk_size = 3500
                for i in range(0, len(full_response), chunk_size):
                    chunk = full_response[i:i+chunk_size]
                    if i + chunk_size < len(full_response):
                        chunk += "\n\n... (continued in next message)"
                    await self.bot.send_message(chat_id, chunk)
            else:
                await self.bot.send_message(chat_id, full_response)
            
            logger.info(f"Test users data sent for chat_id: {chat_id}")
            
        except Exception as e:
            logger.error(f"Error in test_users command: {e}")
            await self.bot.send_message(chat_id, f"❌ Error retrieving test data: {str(e)}")
    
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
    
    async def _handle_meet_person(self, chat_id, user):
        """Handle /meet command - suggest meeting a random person"""
        logger.info(f"Processing /meet command for chat_id: {chat_id}")
        
        try:
            # Get all users from the system
            users_data = await self._get_all_users()
            
            if not users_data or len(users_data) < 2:
                await self.bot.send_message(chat_id, "❌ Not enough users in the system to suggest a meeting partner.")
                return
            
            # Get current user to exclude them from the random selection
            # Create or update user if they don't exist
            current_user = await self._create_or_update_user(user, chat_id)
            if not current_user:
                await self.bot.send_message(chat_id, "❌ Error: Could not create user account. Please try again or contact support.")
                return
            
            # Filter out the current user and users without names
            available_users = [
                u for u in users_data 
                if u.get('id') != current_user.get('id') and u.get('name', '').strip()
            ]
            
            if not available_users:
                await self.bot.send_message(chat_id, "❌ No other users available to meet.")
                return
            
            # Select a random person
            import random
            random_person = random.choice(available_users)
            
            # Prepare person information
            person_name = random_person.get('name', 'Unknown')
            person_login = random_person.get('login', 'No login')
            person_linkedin = random_person.get('linkedin_url', 'Not provided')
            person_interests = random_person.get('interests', [])
            
            # Format interests display
            interests_text = ", ".join(person_interests) if person_interests else "Not specified"
            if len(interests_text) > 100:
                interests_text = interests_text[:97] + "..."
            
            # Create message with person info
            message_text = f"""🤝 **Would you like to meet this person?**

👤 **Name:** {person_name}
🔗 **LinkedIn:** {person_linkedin}
🎯 **Interests:** {interests_text}

This person is also part of the IT Connect community!"""

            # Create inline keyboard with Yes/No buttons
            keyboard = [
                [
                    InlineKeyboardButton("✅ Yes, I'd like to meet them!", callback_data=f"meet_yes_{random_person.get('id')}"),
                    InlineKeyboardButton("❌ No, suggest someone else", callback_data="meet_no")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id,
                message_text,
                reply_markup=reply_markup
            )
            
            logger.info(f"Suggested meeting with user {random_person.get('id')} ({person_name}) to chat_id {chat_id}")
            
        except Exception as e:
            logger.error(f"Error in _handle_meet_person: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while finding someone to meet.")
    
    async def _handle_debug_user(self, chat_id, user):
        """Debug user creation - temporary command"""
        try:
            debug_info = []
            debug_info.append(f"🔍 **DEBUG USER CREATION**")
            debug_info.append(f"")
            debug_info.append(f"**Raw user object:**")
            debug_info.append(f"```{user}```")
            debug_info.append(f"")
            debug_info.append(f"**Chat ID:** {chat_id}")
            debug_info.append(f"")
            
            # Extract user data from callback query
            telegram_user = {
                'id': user.get('id'),
                'first_name': user.get('first_name', ''),
                'last_name': user.get('last_name', '')
            }
            debug_info.append(f"**Extracted user data:**")
            debug_info.append(f"```{telegram_user}```")
            debug_info.append(f"")
            
            # Check if user ID exists
            if not telegram_user.get('id'):
                debug_info.append(f"❌ **ERROR: Missing user ID!**")
                debug_info.append(f"This is likely the cause of the failure.")
            else:
                debug_info.append(f"✅ User ID found: {telegram_user.get('id')}")
            
            # Test user creation step by step
            debug_info.append(f"")
            debug_info.append(f"**Testing user creation...**")
            
            # Check if user already exists
            existing_user = await self._get_user_by_dialog_id(str(chat_id))
            if existing_user:
                debug_info.append(f"✅ User already exists: {existing_user.get('login')}")
                db_user = existing_user
            else:
                debug_info.append(f"ℹ️ User doesn't exist, creating new user...")
                
                # Check if user with same telegram ID exists
                existing_telegram_user = await self._get_user_by_telegram_id(telegram_user.get('id'))
                if existing_telegram_user:
                    debug_info.append(f"✅ User with telegram ID exists, updating dialog_id...")
                    await self._update_user_dialog_id(existing_telegram_user['id'], str(chat_id))
                    db_user = existing_telegram_user
                else:
                    debug_info.append(f"ℹ️ Creating completely new user...")
                    db_user = await self._create_or_update_user(telegram_user, chat_id)
            
            if db_user:
                debug_info.append(f"")
                debug_info.append(f"✅ **SUCCESS!**")
                debug_info.append(f"**User ID:** {db_user.get('id')}")
                debug_info.append(f"**Login:** {db_user.get('login')}")
                debug_info.append(f"**Name:** {db_user.get('name')}")
                debug_info.append(f"**Dialog ID:** {db_user.get('dialog_id')}")
            else:
                debug_info.append(f"")
                debug_info.append(f"❌ **FAILED!**")
                debug_info.append(f"User creation returned None")
            
            # Send debug info
            debug_text = "\n".join(debug_info)
            await self.bot.send_message(chat_id, debug_text)
                
        except Exception as e:
            logger.error(f"Error in debug user: {e}")
            await self.bot.send_message(chat_id, f"❌ Debug error: {str(e)}")
    
    async def _handle_test_callback(self, chat_id, user):
        """Test callback simulation - temporary command"""
        try:
            # Simulate the exact same callback data structure
            callback_data = {
                'data': 'register_event_18',  # Simulate event registration
                'message': {'chat': {'id': chat_id}},
                'from': user,  # This is the same user object
                'id': 'test_callback_id'
            }
            
            await self.bot.send_message(chat_id, f"🧪 **TESTING CALLBACK SIMULATION**\n\nSimulating event registration callback...")
            
            # Call the callback handler directly
            await self._handle_callback_query(callback_data)
                
        except Exception as e:
            logger.error(f"Error in test callback: {e}")
            await self.bot.send_message(chat_id, f"❌ Test callback error: {str(e)}")
    
    async def _handle_meet_yes(self, chat_id, person_id):
        """Handle when user wants to meet the suggested person"""
        try:
            # Get the person's details
            person_data = await self._get_user_by_id(person_id)
            
            if not person_data:
                await self.bot.send_message(chat_id, "❌ Sorry, that person is no longer available.")
                return
            
            person_name = person_data.get('name', 'Unknown')
            person_linkedin = person_data.get('linkedin_url', 'Not provided')
            
            # Get current user's name
            current_user_name = await self._get_user_name(chat_id)
            
            # Get current user's event and location information
            current_event = await self._get_user_current_event(chat_id)
            location_info = ""
            
            if current_event:
                event_id = current_event.get('event_id')
                if event_id:
                    event_points = await self._get_event_points(event_id)
                    if event_points:
                        location_info = "\n\n📍 **Event Location Points:**\n"
                        for point in event_points:
                            location_info += f"• {point.get('name', 'Unknown location')}\n"
                    else:
                        location_info = "\n\n📍 **Event Location:** Location details will be provided at the event."
                else:
                    location_info = "\n\n📍 **Event Location:** Please check /events for location details."
            else:
                location_info = "\n\n📍 **Event Location:** Please register for an event first using /events to get location details."
            
            response_text = f"""🎉 **Great choice!**

You've expressed interest in meeting **{person_name}**!

📋 **Next steps:**
• Check their LinkedIn profile: {person_linkedin}
• Look for them at upcoming events
• Connect with them through the IT Connect community{location_info}

💡 **Tip:** You can use /events to see upcoming events where you might meet them!

Would you like to meet someone else? Use /meet again!"""

            await self.bot.send_message(chat_id, response_text)
            
            logger.info(f"User {chat_id} expressed interest in meeting user {person_id} ({person_name})")
            
        except Exception as e:
            logger.error(f"Error in _handle_meet_yes: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while processing your interest.")
    
    async def _handle_meet_no(self, chat_id):
        """Handle when user doesn't want to meet the suggested person"""
        try:
            response_text = """👌 **No problem!**

Let's find someone else for you to meet.

Use /meet again to get another suggestion!"""

            await self.bot.send_message(chat_id, response_text)
            
            logger.info(f"User {chat_id} declined to meet the suggested person")
            
        except Exception as e:
            logger.error(f"Error in _handle_meet_no: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while processing your response.")
    
    async def _get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/{user_id}", timeout=5) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Error getting user {user_id}: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    async def _get_user_current_event(self, chat_id):
        """Get current user's event participation"""
        try:
            # Get user by dialog_id
            user = await self._get_user_by_dialog_id(str(chat_id))
            if not user:
                return None
            
            user_id = user['id']
            
            # Get user's participants (event participations)
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/participants/?user_id={user_id}&per_page=10", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        participants = data.get('participants', [])
                        
                        # Find the most recent event participation
                        if participants:
                            # Sort by event_id (assuming higher ID = more recent)
                            participants.sort(key=lambda x: x.get('event_id', 0), reverse=True)
                            return participants[0]
                        return None
                    else:
                        logger.error(f"Error getting user participants: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error getting user current event: {e}")
            return None
    
    async def _get_event_points(self, event_id):
        """Get event points/location data"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/events/{event_id}", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('points', [])
                    else:
                        logger.error(f"Error getting event {event_id}: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error getting event points: {e}")
            return []
    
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
                # First, ensure user exists in database
                # Extract user data from callback query
                telegram_user = {
                    'id': user.get('id'),
                    'first_name': user.get('first_name', ''),
                    'last_name': user.get('last_name', '')
                }
                logger.info(f"Event registration - User data: {telegram_user}, Chat ID: {chat_id}")
                logger.info(f"Event registration - Raw user object: {user}")
                
                # Validate user data before creation
                if not telegram_user.get('id'):
                    logger.error(f"Invalid user data - missing ID: {telegram_user}")
                    await self.bot.send_message(chat_id, "❌ Error: Invalid user data. Please try again.")
                    return
                
                db_user = await self._create_or_update_user(telegram_user, chat_id)
                
                if not db_user:
                    logger.error(f"Failed to create/update user for chat_id: {chat_id}, user_data: {telegram_user}")
                    await self.bot.send_message(chat_id, "❌ Error: Could not create user account. Please try again or contact support.")
                    return
                
                # Get event details from API
                event_data = await self._get_event_by_id(event_id)
                
                if not event_data:
                    await self.bot.send_message(chat_id, "❌ Error: event not found")
                    return
                
                # Check if user is already registered for this event
                existing_participation = await self._check_existing_participation(db_user['id'], event_id)
                
                if existing_participation:
                    response_text = f"✅ You are already registered for this event!\n\n📝 Please enter your full name to complete your profile:"
                    await self._set_user_state(chat_id, 'entering_name')
                else:
                    # Add user as participant to the event
                    participant_result = await self._add_user_to_event(db_user['id'], event_id)
                    
                    if participant_result:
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
                        
                        response_text = f"✅ Successfully registered for event: {event_info}\n\n🎉 You are now a participant in this event!\n\n📝 Please enter your full name to complete your profile:"
                        
                        # Set state to indicate user is entering name
                        await self._set_user_state(chat_id, 'entering_name')
                    else:
                        response_text = "❌ Error: Could not register for event. Please try again or contact support."
                
                await self.bot.send_message(chat_id, response_text)
                
            except Exception as e:
                logger.error(f"Error handling event registration: {e}")
                await self.bot.send_message(chat_id, "❌ Error processing event registration")
        
        # Handle interest selection
        elif callback_data.startswith('select_interest_'):
            interest_index = int(callback_data.split('_')[-1])
            await self._handle_interest_selection(chat_id, interest_index)
        
        # Handle finishing interests selection
        elif callback_data == 'finish_interests':
            await self._finish_interests_selection(chat_id)
        
        # Handle meet person responses
        elif callback_data.startswith('meet_yes_'):
            person_id = callback_data.split('_')[-1]
            await self._handle_meet_yes(chat_id, person_id)
        elif callback_data == 'meet_no':
            await self._handle_meet_no(chat_id)
        
        # Answer callback query (remove "loading" from button)
        await self.bot.answer_callback_query(callback_query.get('id'))
    
    async def _handle_text_message(self, chat_id, text, user):
        """Handle regular text messages"""
        logger.info(f"Received text message: '{text}' from chat_id: {chat_id}")
        
        # Check if this is a command
        if text.startswith('/'):
            logger.info(f"Text message starts with /, treating as command: {text}")
            await self._handle_command(chat_id, text, user)
            return
        
        # Check if user is in name entry state
        user_state = self.user_states.get(str(chat_id))
        
        if user_state == 'entering_name':
            # User is entering their name
            await self._handle_name_input(chat_id, text, user)
        elif user_state == 'entering_linkedin':
            # User is entering their LinkedIn URL
            await self._handle_linkedin_input(chat_id, text, user)
        elif user_state == 'openai_questioning':
            # User is answering OpenAI questions
            await self._handle_openai_answer(chat_id, text)
        else:
            # Regular text message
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
            
            # Validate user data
            user_id = telegram_user.get('id')
            if not user_id:
                logger.error(f"Invalid user data - missing ID: {telegram_user}")
                return None
            
            # Check if user with this telegram ID already exists (different chat_id)
            existing_telegram_user = await self._get_user_by_telegram_id(user_id)
            if existing_telegram_user:
                # Update the existing user's dialog_id to current chat_id
                logger.info(f"User with telegram ID {user_id} exists, updating dialog_id to {chat_id}")
                await self._update_user_dialog_id(existing_telegram_user['id'], str(chat_id))
                return existing_telegram_user
            
            # Create new user
            user_data = {
                'login': f"tg_{user_id}",
                'password': f"telegram_user_{user_id}",
                'name': f"{telegram_user.get('first_name', '')} {telegram_user.get('last_name', '')}".strip(),
                'dialog_id': str(chat_id),
                'status': 1  # Active status by default
            }
            
            # Ensure name is not empty
            if not user_data['name']:
                user_data['name'] = f"Telegram User {user_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.api_base_url}/users/", json=user_data, timeout=5) as response:
                    if response.status == 201:
                        user_info = await response.json()
                        logger.info(f"User created: {user_info}")
                        return user_info.get('user')
                    else:
                        error_text = await response.text()
                        logger.error(f"Error creating user: Status {response.status}, Response: {error_text}")
                        logger.error(f"User data sent: {user_data}")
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
    
    async def _get_user_by_telegram_id(self, telegram_id):
        """Get user by telegram ID (login pattern)"""
        try:
            # Get all users and search by login pattern
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/", timeout=5) as response:
                    if response.status == 200:
                        users_data = await response.json()
                        users = users_data.get('users', [])
                        
                        for user in users:
                            if user.get('login') == f"tg_{telegram_id}":
                                return user
            
            return None
            
        except Exception as e:
            logger.error(f"Error searching for user by telegram ID: {e}")
            return None
    
    async def _update_user_dialog_id(self, user_id, dialog_id):
        """Update user's dialog_id"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_base_url}/users/{user_id}", 
                    json={'dialog_id': dialog_id}, 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        logger.info(f"Updated dialog_id for user {user_id} to {dialog_id}")
                        return True
                    else:
                        logger.error(f"Error updating dialog_id: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error updating dialog_id: {e}")
            return False
    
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
                async with session.get(f"{self.api_base_url}/events/?per_page={limit}&type_id=3", timeout=5) as response:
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
    
    async def _get_all_users(self):
        """Get all users from API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/?per_page=100", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('users', [])
                    else:
                        logger.error(f"Error getting users: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching users: {e}")
            return []
    
    async def _get_all_participants(self):
        """Get all participants from API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/participants/", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('participants', [])
                    else:
                        logger.error(f"Error getting participants: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching participants: {e}")
            return []
    
    async def _check_existing_participation(self, user_id, event_id):
        """Check if user is already registered for event"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.api_base_url}/participants/?user_id={user_id}&event_id={event_id}", 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        participants = data.get('participants', [])
                        return len(participants) > 0
                    else:
                        logger.error(f"Error checking participation: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error checking participation: {e}")
            return False
    
    async def _add_user_to_event(self, user_id, event_id):
        """Add user as participant to event"""
        try:
            participant_data = {
                'user_id': user_id,
                'event_id': event_id
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_base_url}/participants/", 
                    json=participant_data, 
                    timeout=5
                ) as response:
                    if response.status == 201:
                        result = await response.json()
                        logger.info(f"User {user_id} added to event {event_id}: {result}")
                        return True
                    elif response.status == 400:
                        # User might already be registered
                        error_data = await response.json()
                        if "already participating" in error_data.get('error', '').lower():
                            logger.info(f"User {user_id} already participating in event {event_id}")
                            return True  # Consider this a success
                        else:
                            logger.error(f"Error adding user to event: {error_data}")
                            return False
                    else:
                        error_text = await response.text()
                        logger.error(f"Error adding user to event: {error_text}")
                        return False
                
        except Exception as e:
            logger.error(f"Error adding user to event: {e}")
            return False
    
    async def _set_user_state(self, chat_id, state):
        """Set user state for conversation flow"""
        self.user_states[str(chat_id)] = state
        logger.info(f"Set user state for chat_id {chat_id}: {state}")
    
    async def _clear_user_state(self, chat_id):
        """Clear user state"""
        if str(chat_id) in self.user_states:
            del self.user_states[str(chat_id)]
            logger.info(f"Cleared user state for chat_id {chat_id}")
    
    async def _reset_user_flow(self, chat_id):
        """Reset user flow and clear all states"""
        await self._clear_user_state(chat_id)
        # Clear any temporary data
        chat_id_str = str(chat_id)
        if chat_id_str in self.user_selected_interests:
            del self.user_selected_interests[chat_id_str]
        if chat_id_str in self.user_question_tracking:
            del self.user_question_tracking[chat_id_str]
        logger.info(f"Reset user flow for chat_id {chat_id}")
    
    async def _handle_name_input(self, chat_id, name_text, user):
        """Handle name input from user"""
        try:
            # Clean and validate the name
            name = name_text.strip()
            
            if not name or len(name) < 2:
                await self.bot.send_message(chat_id, "❌ Please enter a valid name (at least 2 characters).")
                return
            
            if len(name) > 100:
                await self.bot.send_message(chat_id, "❌ Name is too long. Please enter a shorter name (max 100 characters).")
                return
            
            # Ensure user exists before updating name
            existing_user = await self._get_user_by_dialog_id(str(chat_id))
            if not existing_user:
                # This should not happen if event registration worked properly
                logger.error(f"User not found during name input for chat_id: {chat_id}. This indicates a problem with event registration.")
                await self.bot.send_message(chat_id, "❌ Error: User account not found. Please register for an event first using /events command.")
                return
            
            # Update user name in database
            success = await self._update_user_name(chat_id, name)
            
            if success:
                await self.bot.send_message(
                    chat_id, 
                    f"✅ Thank you, {name}! Your name has been saved.\n\n"
                    f"🔗 Now please share your LinkedIn profile URL to help us understand your professional background:\n\n"
                    f"Example: https://www.linkedin.com/in/your-profile"
                )
                # Set state to indicate user is entering LinkedIn
                await self._set_user_state(chat_id, 'entering_linkedin')
            else:
                await self.bot.send_message(chat_id, "❌ Error updating your name. Please try again or contact support.")
                
        except Exception as e:
            logger.error(f"Error handling name input: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while processing your name. Please try again.")
    
    async def _update_user_name(self, chat_id, name):
        """Update user name in database"""
        try:
            # Get user by dialog_id
            user = await self._get_user_by_dialog_id(str(chat_id))
            
            if not user:
                logger.error(f"User not found for chat_id: {chat_id}")
                return False
            
            user_id = user['id']
            
            # Update user name via API
            update_data = {'name': name}
            
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_base_url}/users/{user_id}", 
                    json=update_data, 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"User name updated for user {user_id}: {result}")
                        return True
                    else:
                        error_text = await response.text()
                        logger.error(f"Error updating user name: {error_text}")
                        return False
                
        except Exception as e:
            logger.error(f"Error updating user name: {e}")
            return False
    
    async def _handle_linkedin_input(self, chat_id, linkedin_text, user):
        """Handle LinkedIn URL input from user"""
        try:
            # Clean and validate the LinkedIn URL
            linkedin_url = linkedin_text.strip()
            
            if not linkedin_url:
                await self.bot.send_message(chat_id, "❌ Please enter a valid LinkedIn URL.")
                return
            
            # Basic LinkedIn URL validation
            if not self._is_valid_linkedin_url(linkedin_url):
                await self.bot.send_message(
                    chat_id, 
                    "❌ Please enter a valid LinkedIn URL.\n\n"
                    "Example: https://www.linkedin.com/in/your-profile\n"
                    "or: linkedin.com/in/your-profile"
                )
                return
            
            # Ensure user exists before updating LinkedIn
            existing_user = await self._get_user_by_dialog_id(str(chat_id))
            if not existing_user:
                # This should not happen if event registration worked properly
                logger.error(f"User not found during LinkedIn input for chat_id: {chat_id}. This indicates a problem with event registration.")
                await self.bot.send_message(chat_id, "❌ Error: User account not found. Please register for an event first using /events command.")
                return
            
            # Update user LinkedIn URL in database
            success = await self._update_user_linkedin(chat_id, linkedin_url)
            
            if success:
                await self.bot.send_message(
                    chat_id, 
                    f"✅ Thank you! Your LinkedIn profile has been saved.\n\n"
                    f"🎯 Now let's learn about your interests! This helps us understand your personality and connect you with like-minded people.\n\n"
                    f"Please select the topics that interest you (you can choose as many as you want):"
                )
                # Show interests selection
                await self._show_interests_selection(chat_id)
            else:
                await self.bot.send_message(chat_id, "❌ Error updating your LinkedIn profile. Please try again or contact support.")
                
        except Exception as e:
            logger.error(f"Error handling LinkedIn input: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while processing your LinkedIn URL. Please try again.")
    
    def _is_valid_linkedin_url(self, url):
        """Validate LinkedIn URL format"""
        import re
        
        # Remove protocol if present for validation
        url = url.lower().replace('https://', '').replace('http://', '')
        
        # LinkedIn URL patterns
        patterns = [
            r'^www\.linkedin\.com/in/[a-zA-Z0-9\-]+/?$',
            r'^linkedin\.com/in/[a-zA-Z0-9\-]+/?$',
            r'^www\.linkedin\.com/in/[a-zA-Z0-9\-]+/.*$',
            r'^linkedin\.com/in/[a-zA-Z0-9\-]+/.*$'
        ]
        
        for pattern in patterns:
            if re.match(pattern, url):
                return True
        
        return False
    
    async def _update_user_linkedin(self, chat_id, linkedin_url):
        """Update user LinkedIn URL in database"""
        try:
            # Get user by dialog_id
            user = await self._get_user_by_dialog_id(str(chat_id))
            
            if not user:
                logger.error(f"User not found for chat_id: {chat_id} when updating LinkedIn")
                # Try to create user as fallback
                logger.info(f"Attempting to create user for chat_id: {chat_id}")
                # We need the telegram user data, but we don't have it here
                # This is a fallback - the user should have been created earlier
                return False
            
            user_id = user['id']
            logger.info(f"Updating LinkedIn for user {user_id} (chat_id: {chat_id})")
            
            # Update user LinkedIn URL via API
            update_data = {'linkedin_url': linkedin_url}
            
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_base_url}/users/{user_id}", 
                    json=update_data, 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"User LinkedIn updated for user {user_id}: {result}")
                        return True
                    else:
                        error_text = await response.text()
                        logger.error(f"Error updating user LinkedIn: Status {response.status}, Response: {error_text}")
                        logger.error(f"Update data: {update_data}")
                        return False
                
        except Exception as e:
            logger.error(f"Error updating user LinkedIn: {e}")
            return False
    
    async def _get_user_data(self, chat_id):
        """Get complete user data from database by chat_id"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_base_url}/users/", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        for user in data.get('users', []):
                            if user.get('dialog_id') == str(chat_id):
                                return user
                    return None
        except Exception as e:
            logger.error(f"Error getting user data: {e}")
            return None

    async def _get_user_name(self, chat_id):
        """Get user name for display"""
        try:
            user_data = await self._get_user_data(chat_id)
            return user_data.get('name', 'Unknown') if user_data else 'Unknown'
        except Exception as e:
            logger.error(f"Error getting user name: {e}")
            return 'Unknown'
    
    async def _show_interests_selection(self, chat_id):
        """Show interests selection interface"""
        try:
            # Initialize user's selected interests
            self.user_selected_interests[str(chat_id)] = []
            
            # Set state to interests selection
            await self._set_user_state(chat_id, 'selecting_interests')
            
            # Create keyboard with interest categories
            keyboard = []
            for i, interest in enumerate(self.interest_categories):
                # Create button with interest name and index
                keyboard.append([InlineKeyboardButton(
                    f"📌 {interest}",
                    callback_data=f"select_interest_{i}"
                )])
            
            # Add "Done" button
            keyboard.append([InlineKeyboardButton(
                "✅ Done selecting interests",
                callback_data="finish_interests"
            )])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id,
                "🎯 Select your interests by clicking the buttons below:\n\n"
                "You can select multiple interests. Click 'Done' when you're finished.",
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Error showing interests selection: {e}")
            await self.bot.send_message(chat_id, "❌ Error showing interests selection. Please try again.")
    
    async def _handle_interest_selection(self, chat_id, interest_index):
        """Handle interest selection"""
        try:
            chat_id_str = str(chat_id)
            
            # Initialize if not exists
            if chat_id_str not in self.user_selected_interests:
                self.user_selected_interests[chat_id_str] = []
            
            selected_interests = self.user_selected_interests[chat_id_str]
            interest_name = self.interest_categories[interest_index]
            
            if interest_name in selected_interests:
                # Remove if already selected
                selected_interests.remove(interest_name)
                action = "removed"
                emoji = "❌"
            else:
                # Add if not selected
                selected_interests.append(interest_name)
                action = "added"
                emoji = "✅"
            
            # Update the stored interests
            self.user_selected_interests[chat_id_str] = selected_interests
            
            # Send confirmation
            await self.bot.send_message(
                chat_id,
                f"{emoji} {interest_name} {action}!\n\n"
                f"Selected interests ({len(selected_interests)}):\n"
                f"{', '.join(selected_interests) if selected_interests else 'None'}\n\n"
                f"Continue selecting or click 'Done' when finished."
            )
            
        except Exception as e:
            logger.error(f"Error handling interest selection: {e}")
            await self.bot.send_message(chat_id, "❌ Error processing interest selection. Please try again.")
    
    async def _finish_interests_selection(self, chat_id):
        """Finish interests selection and start OpenAI questioning"""
        try:
            chat_id_str = str(chat_id)
            selected_interests = self.user_selected_interests.get(chat_id_str, [])
            
            if not selected_interests:
                await self.bot.send_message(
                    chat_id,
                    "❌ Please select at least one interest before finishing.\n\n"
                    "Click on the interest buttons to select them, then click 'Done'."
                )
                return
            
            # Save interests to database
            success = await self._update_user_interests(chat_id, selected_interests)
            
            if success:
                # Clear temporary storage
                if chat_id_str in self.user_selected_interests:
                    del self.user_selected_interests[chat_id_str]
                
                # Initialize question tracking
                await self._initialize_question_tracking(chat_id, selected_interests)
                
                # Start OpenAI questioning process
                await self._start_openai_questioning(chat_id)
            else:
                await self.bot.send_message(chat_id, "❌ Error saving your interests. Please try again or contact support.")
                
        except Exception as e:
            logger.error(f"Error finishing interests selection: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while saving your interests. Please try again.")
    
    async def _update_user_interests(self, chat_id, interests):
        """Update user interests in database"""
        try:
            # Get user by dialog_id
            user = await self._get_user_by_dialog_id(str(chat_id))
            
            if not user:
                logger.error(f"User not found for chat_id: {chat_id}")
                return False
            
            user_id = user['id']
            
            # Update user interests via API
            update_data = {'interests': interests}
            
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_base_url}/users/{user_id}", 
                    json=update_data, 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"User interests updated for user {user_id}: {result}")
                        return True
                    else:
                        error_text = await response.text()
                        logger.error(f"Error updating user interests: {error_text}")
                        return False
                
        except Exception as e:
            logger.error(f"Error updating user interests: {e}")
            return False
    
    async def _get_user_linkedin(self, chat_id):
        """Get user LinkedIn for display"""
        try:
            user_data = await self._get_user_data(chat_id)
            return user_data.get('linkedin_url', 'Not provided') if user_data else 'Not provided'
        except Exception as e:
            logger.error(f"Error getting user LinkedIn: {e}")
            return 'Not provided'
    
    async def _initialize_question_tracking(self, chat_id, selected_interests):
        """Initialize question tracking for OpenAI questioning"""
        try:
            from ai_integration.ai_service import ai_service
            
            chat_id_str = str(chat_id)
            
            # Initialize tracking structure
            self.user_question_tracking[chat_id_str] = {
                'current_topic_index': 0,
                'current_question_number': 1,
                'topics': selected_interests,
                'answers': {},  # topic -> [answer1, answer2, answer3]
                'descriptions': {}  # topic -> description
            }
            
            # Set state to OpenAI questioning
            await self._set_user_state(chat_id, 'openai_questioning')
            
            logger.info(f"Initialized question tracking for chat_id {chat_id} with {len(selected_interests)} topics")
            
        except Exception as e:
            logger.error(f"Error initializing question tracking: {e}")
    
    async def _start_openai_questioning(self, chat_id):
        """Start the OpenAI questioning process"""
        try:
            from ai_integration.ai_service import ai_service
            
            chat_id_str = str(chat_id)
            tracking = self.user_question_tracking.get(chat_id_str)
            
            if not tracking:
                await self.bot.send_message(chat_id, "❌ Error: Question tracking not initialized.")
                return
            
            current_topic = tracking['topics'][tracking['current_topic_index']]
            question_number = tracking['current_question_number']
            
            # Generate question using OpenAI
            previous_answers = tracking['answers'].get(current_topic, [])
            question = ai_service.generate_personality_question(current_topic, question_number, previous_answers)
            
            # Send question to user
            await self.bot.send_message(
                chat_id,
                f"🎯 **Question {question_number}/3 about {current_topic}:**\n\n"
                f"{question}\n\n"
                f"Please share your thoughts..."
            )
            
            logger.info(f"Sent question {question_number} for topic '{current_topic}' to chat_id {chat_id}")
            
        except Exception as e:
            logger.error(f"Error starting OpenAI questioning: {e}")
            await self.bot.send_message(chat_id, "❌ Error generating question. Please try again.")
    
    async def _handle_openai_answer(self, chat_id, answer_text):
        """Handle answer to OpenAI question"""
        try:
            from ai_integration.ai_service import ai_service
            
            chat_id_str = str(chat_id)
            tracking = self.user_question_tracking.get(chat_id_str)
            
            if not tracking:
                await self.bot.send_message(chat_id, "❌ Error: Question tracking not found.")
                return
            
            current_topic = tracking['topics'][tracking['current_topic_index']]
            question_number = tracking['current_question_number']
            
            # Store the answer
            if current_topic not in tracking['answers']:
                tracking['answers'][current_topic] = []
            tracking['answers'][current_topic].append(answer_text.strip())
            
            # Check if we have 3 answers for this topic
            if len(tracking['answers'][current_topic]) >= 3:
                # Generate description for this topic
                await self._generate_topic_description(chat_id, current_topic)
                
                # Move to next topic
                tracking['current_topic_index'] += 1
                tracking['current_question_number'] = 1
                
                # Check if we've completed all topics
                if tracking['current_topic_index'] >= len(tracking['topics']):
                    await self._finish_openai_questioning(chat_id)
                else:
                    # Start next topic
                    await self._start_openai_questioning(chat_id)
            else:
                # Ask next question for same topic
                tracking['current_question_number'] += 1
                await self._start_openai_questioning(chat_id)
                
        except Exception as e:
            logger.error(f"Error handling OpenAI answer: {e}")
            await self.bot.send_message(chat_id, "❌ Error processing your answer. Please try again.")
    
    async def _generate_topic_description(self, chat_id, topic):
        """Generate description for completed topic"""
        try:
            from ai_integration.ai_service import ai_service
            
            chat_id_str = str(chat_id)
            tracking = self.user_question_tracking.get(chat_id_str)
            
            if not tracking or topic not in tracking['answers']:
                return
            
            answers = tracking['answers'][topic]
            
            # Generate description using OpenAI
            description = ai_service.generate_topic_description(topic, answers)
            
            # Store description
            tracking['descriptions'][topic] = description
            
            logger.info(f"Generated description for topic '{topic}' for chat_id {chat_id}")
            
        except Exception as e:
            logger.error(f"Error generating topic description: {e}")
    
    async def _finish_openai_questioning(self, chat_id):
        """Finish OpenAI questioning and save results"""
        try:
            chat_id_str = str(chat_id)
            tracking = self.user_question_tracking.get(chat_id_str)
            
            if not tracking:
                await self.bot.send_message(chat_id, "❌ Error: Question tracking not found.")
                return
            
            # Prepare topic descriptions for database
            topic_descriptions = {}
            for topic in tracking['topics']:
                if topic in tracking['descriptions']:
                    topic_descriptions[topic] = tracking['descriptions'][topic]
                else:
                    topic_descriptions[topic] = ""  # Empty string for non-selected topics
            
            # Save topic descriptions to database
            success = await self._update_user_topic_descriptions(chat_id, topic_descriptions)
            
            if success:
                # Generate social media description (optional)
                try:
                    await self._generate_social_media_description(chat_id)
                except Exception as e:
                    logger.warning(f"Social media description generation failed (optional): {e}")
                
                # Create participant entity with comprehensive JSON
                await self._create_participant_entity(chat_id, tracking)
                
                # Clear tracking
                if chat_id_str in self.user_question_tracking:
                    del self.user_question_tracking[chat_id_str]
                
                # Clear user state
                await self._clear_user_state(chat_id)
                
                # Send completion message
                completed_topics = [topic for topic in tracking['topics'] if topic in tracking['descriptions']]
                await self.bot.send_message(
                    chat_id,
                    f"🎉 **Personality Investigation Complete!**\n\n"
                    f"✅ We've analyzed your responses for {len(completed_topics)} interest areas.\n\n"
                    f"📋 **Your Complete Profile:**\n"
                    f"• Name: {await self._get_user_name(chat_id)}\n"
                    f"• LinkedIn: {await self._get_user_linkedin(chat_id)}\n"
                    f"• Interests: {len(completed_topics)} categories analyzed\n"
                    f"• Personality insights: Generated for each topic\n"
                    f"• Participant profile: Created with comprehensive data\n\n"
                    f"🎯 **You are now fully registered for the event!**\n\n"
                    f"Thank you for sharing your thoughts. This information will help us connect you with like-minded people at the event."
                )
            else:
                await self.bot.send_message(chat_id, "❌ Error saving personality insights. Please try again or contact support.")
                
        except Exception as e:
            logger.error(f"Error finishing OpenAI questioning: {e}")
            await self.bot.send_message(chat_id, "❌ An error occurred while saving your personality insights. Please try again.")
    
    async def _generate_social_media_description(self, chat_id):
        """Generate social media description based on LinkedIn profile data (optional)"""
        try:
            # Get user data
            user_data = await self._get_user_data(chat_id)
            if not user_data:
                logger.warning(f"Could not get user data for chat_id: {chat_id}, skipping social media description")
                return
            
            # Get LinkedIn profile data from participant with ID=1
            linkedin_data = await self._get_linkedin_profile_data()
            
            if not linkedin_data:
                logger.warning(f"No LinkedIn profile data found, using basic user data as fallback")
                # Use basic user data as fallback
                linkedin_data = {
                    'current_position': user_data.get('name', ''),
                    'competencies': ', '.join(user_data.get('interests', [])),
                    'interests': user_data.get('interests', [])
                }
            
            # Generate social media description using AI
            from ai_integration.ai_service import ai_service
            social_description = ai_service.generate_social_media_description(linkedin_data)
            
            # Update user with social media description
            success = await self._update_user_social_media_description(chat_id, social_description)
            
            if success:
                logger.info(f"Generated social media description for chat_id: {chat_id}")
            else:
                logger.warning(f"Failed to save social media description for chat_id: {chat_id} (optional)")
                
        except Exception as e:
            logger.warning(f"Error generating social media description (optional): {e}")
            # Don't raise the exception, just log it as a warning
    
    async def _get_linkedin_profile_data(self):
        """Get LinkedIn profile data from participant with ID=1"""
        try:
            # This would typically fetch from a LinkedIn API or database
            # For now, return mock data as specified
            return {
                'current_position': 'Senior Software Engineer',
                'last_job_1': 'Lead Developer at TechCorp',
                'last_job_2': 'Software Engineer at StartupXYZ',
                'last_job_3': 'Junior Developer at WebAgency',
                'competencies': 'Python, JavaScript, React, Node.js, Machine Learning, Team Leadership',
                'interests': ['Technology', 'Innovation', 'Leadership', 'Machine Learning']
            }
        except Exception as e:
            logger.error(f"Error getting LinkedIn profile data: {e}")
            return None
    
    async def _update_user_social_media_description(self, chat_id, social_description):
        """Update user's social media description in database"""
        try:
            # Get user ID
            user_data = await self._get_user_data(chat_id)
            if not user_data:
                return False
            
            user_id = user_data['id']
            
            # Update via API
            async with aiohttp.ClientSession() as session:
                data = {'social_media_description': social_description}
                async with session.put(f"{self.api_base_url}/users/{user_id}", json=data, timeout=5) as response:
                    if response.status == 200:
                        logger.info(f"Updated social media description for user {user_id}")
                        return True
                    else:
                        logger.error(f"Error updating social media description: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error updating social media description: {e}")
            return False
    
    async def _create_participant_entity(self, chat_id, tracking):
        """Create participant entity with comprehensive JSON object"""
        try:
            # Get user data
            user_data = await self._get_user_data(chat_id)
            if not user_data:
                logger.error(f"Could not get user data for chat_id: {chat_id}")
                return
            
            # Get LinkedIn profile data
            linkedin_data = await self._get_linkedin_profile_data()
            
            # Get user's answers for each topic
            user_answers = tracking.get('answers', {})
            
            # Build comprehensive participant data
            participant_data = {
                "full_name": user_data.get('name', ''),
                "meetup_name": user_data.get('name', ''),  # Using same as full_name
                "current_position": linkedin_data.get('current_position', '') if linkedin_data else '',
                "last_job_1_position": linkedin_data.get('last_job_1', '') if linkedin_data else '',
                "last_job_1_description": "",  # Would need additional data
                "last_job_2_position": linkedin_data.get('last_job_2', '') if linkedin_data else '',
                "last_job_2_description": "",  # Would need additional data
                "last_job_3_position": linkedin_data.get('last_job_3', '') if linkedin_data else '',
                "last_job_3_description": "",  # Would need additional data
                "interests": ", ".join(user_data.get('interests', [])),
                "competencies": linkedin_data.get('competencies', '') if linkedin_data else '',
                "instagram": "",  # Not collected yet
                "Job and professional field": self._extract_from_answers(user_answers, "Job and professional field"),
                "Hobbies and free time activities": self._extract_from_answers(user_answers, "Hobbies and free time activities"),
                "Favorite movies TV series or books": self._extract_from_answers(user_answers, "Favorite movies TV series or books"),
                "Pets": self._extract_from_answers(user_answers, "Pets"),
                "Sports and physical activities": self._extract_from_answers(user_answers, "Sports and physical activities"),
                "Travel experiences": self._extract_from_answers(user_answers, "Travel experiences"),
                "Food preferences": self._extract_from_answers(user_answers, "Food preferences"),
                "Music taste": self._extract_from_answers(user_answers, "Music taste"),
                "Humor and memes": self._extract_from_answers(user_answers, "Humor and memes"),
                "Alcohol and favorite drinks": self._extract_from_answers(user_answers, "Alcohol and favorite drinks"),
                "Hidden talents": self._extract_from_answers(user_answers, "Hidden talents"),
                "Childhood dreams": self._extract_from_answers(user_answers, "Childhood dreams"),
                "Recent achievements": self._extract_from_answers(user_answers, "Recent achievements"),
                "Current challenges or goals": self._extract_from_answers(user_answers, "Current challenges or goals")
            }
            
            # Save participant data to database
            success = await self._save_participant_data(chat_id, participant_data)
            
            if success:
                logger.info(f"Created participant entity for chat_id: {chat_id}")
            else:
                logger.error(f"Failed to save participant data for chat_id: {chat_id}")
                
        except Exception as e:
            logger.error(f"Error creating participant entity: {e}")
    
    def _extract_from_answers(self, user_answers, topic):
        """Extract answers for a specific topic"""
        if topic in user_answers and user_answers[topic]:
            answers = user_answers[topic]
            if isinstance(answers, list):
                return " | ".join(answers)
            return str(answers)
        return ""
    
    async def _save_participant_data(self, chat_id, participant_data):
        """Save participant data to database"""
        try:
            # Get user ID
            user_data = await self._get_user_data(chat_id)
            if not user_data:
                return False
            
            user_id = user_data['id']
            
            # Create participant data record
            # This would typically save to a participants table or similar
            # For now, we'll save it as a JSON field in the user record
            async with aiohttp.ClientSession() as session:
                data = {'participant_data': participant_data}
                async with session.put(f"{self.api_base_url}/users/{user_id}", json=data, timeout=5) as response:
                    if response.status == 200:
                        logger.info(f"Saved participant data for user {user_id}")
                        return True
                    else:
                        logger.error(f"Error saving participant data: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Error saving participant data: {e}")
            return False
    
    async def _update_user_topic_descriptions(self, chat_id, topic_descriptions):
        """Update user topic descriptions in database"""
        try:
            # Get user by dialog_id
            user = await self._get_user_by_dialog_id(str(chat_id))
            
            if not user:
                logger.error(f"User not found for chat_id: {chat_id}")
                return False
            
            user_id = user['id']
            
            # Update user topic descriptions via API
            update_data = {'topic_descriptions': topic_descriptions}
            
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_base_url}/users/{user_id}", 
                    json=update_data, 
                    timeout=5
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"User topic descriptions updated for user {user_id}: {result}")
                        return True
                    else:
                        error_text = await response.text()
                        logger.error(f"Error updating user topic descriptions: {error_text}")
                        return False
                
        except Exception as e:
            logger.error(f"Error updating user topic descriptions: {e}")
            return False
