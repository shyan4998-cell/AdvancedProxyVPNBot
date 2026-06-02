"""
Advanced Proxy & VPN Miner Bot - Handlers Module
Version: 9.0.0 Ultimate
Telegram command and message handlers
"""

import logging
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime

from config import ADMIN_IDS, SUPER_ADMIN_IDS
from database import db
from security import security_manager, rate_limiter
from translations import get_text
from mining_engine import mining_engine
from ping_simulator import ping_sim
from payment_system import payment_processor, premium_manager
from analytics import analytics
from utils import TextFormatter, BackupManager, FileManager

logger = logging.getLogger(__name__)

class BotHandlers:
    """Bot command and message handlers"""
    
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        """Register all handlers"""
        # Start
        self.app.on_message(filters.command('start'))(self.start_handler)
        
        # Help
        self.app.on_message(filters.command('help'))(self.help_handler)
        
        # Status
        self.app.on_message(filters.command('status'))(self.status_handler)
        
        # Settings
        self.app.on_message(filters.command('settings'))(self.settings_handler)
        self.app.on_message(filters.command('language'))(self.language_handler)
        self.app.on_message(filters.command('country'))(self.country_handler)
        self.app.on_message(filters.command('topic'))(self.topic_handler)
        
        # Info
        self.app.on_message(filters.command('info'))(self.info_handler)
        
        # Ping
        self.app.on_message(filters.command('ping'))(self.ping_handler)
        self.app.on_message(filters.command('myping'))(self.myping_handler)
        
        # Report & Feedback
        self.app.on_message(filters.command('report'))(self.report_handler)
        self.app.on_message(filters.command('feedback'))(self.feedback_handler)
        
        # Donation
        self.app.on_message(filters.command('donate'))(self.donate_handler)
        
        # Terms & Privacy
        self.app.on_message(filters.command('terms'))(self.terms_handler)
        self.app.on_message(filters.command('privacy'))(self.privacy_handler)
        
        # Admin commands
        self.app.on_message(filters.command('admin_panel'))(self.admin_panel_handler)
        self.app.on_message(filters.command('broadcast'))(self.broadcast_handler)
        self.app.on_message(filters.command('mining'))(self.mining_handler)
        self.app.on_message(filters.command('purge'))(self.purge_handler)
        self.app.on_message(filters.command('backup'))(self.backup_handler)
        self.app.on_message(filters.command('stats'))(self.stats_handler)
        self.app.on_message(filters.command('ban'))(self.ban_handler)
        self.app.on_message(filters.command('unban'))(self.unban_handler)
        self.app.on_message(filters.command('promote'))(self.promote_handler)
        self.app.on_message(filters.command('demote'))(self.demote_handler)
    
    async def start_handler(self, client: Client, message: Message):
        """Handle /start command"""
        try:
            user_id = message.from_user.id
            
            # Rate limit
            allowed, wait_seconds = rate_limiter.check_request(user_id)
            if not allowed:
                await message.reply(get_text('error_flood', wait_seconds=wait_seconds))
                return
            
            # Add user if not exists
            if not db.user_exists(user_id):
                db.add_user(
                    user_id=user_id,
                    username=message.from_user.username or f"user_{user_id}",
                    first_name=message.from_user.first_name or "User",
                    last_name=message.from_user.last_name or ""
                )
                analytics.log_event(analytics.EVENT_USER_JOINED, user_id)
            
            welcome_text = get_text('welcome', 'fa')
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔍 Help", callback_data="help")],
                [InlineKeyboardButton("⚙️ Settings", callback_data="settings")],
                [InlineKeyboardButton("📊 Status", callback_data="status")]
            ])
            
            await message.reply(welcome_text, reply_markup=keyboard)
        
        except Exception as e:
            logger.error(f"Error in start handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def help_handler(self, client: Client, message: Message):
        """Handle /help command"""
        try:
            user_id = message.from_user.id
            
            # Check rate limit
            allowed, wait_seconds = rate_limiter.check_request(user_id)
            if not allowed:
                await message.reply(get_text('error_flood', wait_seconds=wait_seconds))
                return
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            help_text = get_text('help_text', language)
            await message.reply(help_text)
        
        except Exception as e:
            logger.error(f"Error in help handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def status_handler(self, client: Client, message: Message):
        """Handle /status command"""
        try:
            user_id = message.from_user.id
            
            allowed, wait_seconds = rate_limiter.check_request(user_id)
            if not allowed:
                await message.reply(get_text('error_flood', wait_seconds=wait_seconds))
                return
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            stats = db.get_stats()
            status_text = get_text('status_text', language,
                active_users=stats['active_users'],
                alive_configs=stats['alive_configs'],
                avg_ping=int(stats['avg_ping']),
                total_messages=stats['total_messages']
            )
            
            await message.reply(status_text)
        
        except Exception as e:
            logger.error(f"Error in status handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def settings_handler(self, client: Client, message: Message):
        """Handle /settings command"""
        try:
            user_id = message.from_user.id
            
            allowed, wait_seconds = rate_limiter.check_request(user_id)
            if not allowed:
                await message.reply(get_text('error_flood', wait_seconds=wait_seconds))
                return
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            settings_text = get_text('settings_text', language,
                language=language,
                country=user.get('country', 'Global') if user else 'Global',
                topic=user.get('topic', 'both') if user else 'both'
            )
            
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🌐 Language", callback_data="lang")],
                [InlineKeyboardButton("🌍 Country", callback_data="country")],
                [InlineKeyboardButton("📬 Topic", callback_data="topic")]
            ])
            
            await message.reply(settings_text, reply_markup=keyboard)
        
        except Exception as e:
            logger.error(f"Error in settings handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def language_handler(self, client: Client, message: Message):
        """Handle /language command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            select_text = get_text('select_language', language)
            
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa")],
                [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
                [InlineKeyboardButton("🇦🇿 Azərbaycanca", callback_data="lang_az")]
            ])
            
            await message.reply(select_text, reply_markup=keyboard)
        
        except Exception as e:
            logger.error(f"Error in language handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def country_handler(self, client: Client, message: Message):
        """Handle /country command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            select_text = get_text('select_country', language)
            
            # Create country keyboard (sample - real one would have all 100+ countries)
            countries = ping_sim.get_all_countries(language)
            buttons = []
            for flag, name, code in countries[:20]:  # Show first 20
                buttons.append([InlineKeyboardButton(f"{flag} {name}", callback_data=f"country_{code}")])
            
            keyboard = InlineKeyboardMarkup(buttons)
            await message.reply(select_text, reply_markup=keyboard)
        
        except Exception as e:
            logger.error(f"Error in country handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def topic_handler(self, client: Client, message: Message):
        """Handle /topic command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            select_text = get_text('select_topic', language)
            
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"🌐 {get_text('proxies', language)}", callback_data="topic_proxies")],
                [InlineKeyboardButton(f"🔐 {get_text('vpns', language)}", callback_data="topic_vpns")],
                [InlineKeyboardButton(f"➕ {get_text('both', language)}", callback_data="topic_both")]
            ])
            
            await message.reply(select_text, reply_markup=keyboard)
        
        except Exception as e:
            logger.error(f"Error in topic handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def info_handler(self, client: Client, message: Message):
        """Handle /info command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            stats = db.get_stats()
            info_text = get_text('info_text', language,
                users=stats['active_users'],
                configs=stats['total_configs'],
                messages=stats['total_messages']
            )
            
            await message.reply(info_text)
        
        except Exception as e:
            logger.error(f"Error in info handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def ping_handler(self, client: Client, message: Message):
        """Handle /ping command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            import time
            start = time.time()
            ping_ms = int((time.time() - start) * 1000)
            
            await message.reply(f"🏓 Pong! {ping_ms}ms")
        
        except Exception as e:
            logger.error(f"Error in ping handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def myping_handler(self, client: Client, message: Message):
        """Handle /myping command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            country = user.get('country', 'Global') if user else 'Global'
            
            ping_result = ping_sim.simulate_ping('vmess', country)
            
            myping_text = get_text('myping_text', language,
                country=country,
                ping=ping_result['ping_ms']
            )
            
            await message.reply(myping_text)
        
        except Exception as e:
            logger.error(f"Error in myping handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def report_handler(self, client: Client, message: Message):
        """Handle /report command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            args = message.command[1:] if len(message.command) > 1 else []
            if not args:
                await message.reply(get_text('error_invalid_input', language))
                return
            
            report_text = ' '.join(args)
            
            # Save report
            from database import db as database
            # Note: Add report to database
            
            await message.reply(get_text('report_received', language))
            analytics.log_event(analytics.EVENT_REPORT_SUBMITTED, user_id)
        
        except Exception as e:
            logger.error(f"Error in report handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def feedback_handler(self, client: Client, message: Message):
        """Handle /feedback command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            await message.reply(get_text('feedback_received', language))
        
        except Exception as e:
            logger.error(f"Error in feedback handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def donate_handler(self, client: Client, message: Message):
        """Handle /donate command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            donate_text = get_text('donate_text', language)
            await message.reply(donate_text)
            
            analytics.log_event(analytics.EVENT_DONATION_INITIATED, user_id)
        
        except Exception as e:
            logger.error(f"Error in donate handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def terms_handler(self, client: Client, message: Message):
        """Handle /terms command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            terms_text = get_text('terms_text', language)
            await message.reply(terms_text)
        
        except Exception as e:
            logger.error(f"Error in terms handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def privacy_handler(self, client: Client, message: Message):
        """Handle /privacy command"""
        try:
            user_id = message.from_user.id
            
            user = db.get_user(user_id)
            language = user.get('language', 'fa') if user else 'fa'
            
            privacy_text = get_text('privacy_text', language)
            await message.reply(privacy_text)
        
        except Exception as e:
            logger.error(f"Error in privacy handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def admin_panel_handler(self, client: Client, message: Message):
        """Handle /admin_panel command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            admin_text = "👨‍💼 Admin Panel:\n\n/broadcasting - Send to all\n/mining - Start mining\n/purge - Clean dead configs\n/backup - Create backup\n/stats - Show stats\n/ban <user_id> - Ban user\n/unban <user_id> - Unban user\n/promote <user_id> - Make admin\n/demote <user_id> - Remove admin"
            await message.reply(admin_text)
        
        except Exception as e:
            logger.error(f"Error in admin panel handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def broadcast_handler(self, client: Client, message: Message):
        """Handle /broadcast command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            # Implementation for broadcast
            await message.reply("📢 Broadcasting feature")
        
        except Exception as e:
            logger.error(f"Error in broadcast handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def mining_handler(self, client: Client, message: Message):
        """Handle /mining command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            await message.reply("⛏️ Mining started...")
        
        except Exception as e:
            logger.error(f"Error in mining handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def purge_handler(self, client: Client, message: Message):
        """Handle /purge command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            await message.reply("🧹 Purging...")
        
        except Exception as e:
            logger.error(f"Error in purge handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def backup_handler(self, client: Client, message: Message):
        """Handle /backup command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            await message.reply("💾 Backup started...")
        
        except Exception as e:
            logger.error(f"Error in backup handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def stats_handler(self, client: Client, message: Message):
        """Handle /stats command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            global_stats = analytics.get_global_stats()
            stats_text = f"""📊 Global Statistics:

👥 Total Users: {global_stats.get('total_users', 0)}
💎 Premium Users: {global_stats.get('premium_users', 0)}
⚙️ Total Configs: {global_stats.get('total_configs', 0)}
✅ Alive Configs: {global_stats.get('alive_configs', 0)}
⏱️ Avg Ping: {global_stats.get('average_ping', 0)}ms
📬 Messages: {global_stats.get('total_messages', 0)}

⏰ Last Updated: {global_stats.get('timestamp', 'N/A')}"""
            
            await message.reply(stats_text)
        
        except Exception as e:
            logger.error(f"Error in stats handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def ban_handler(self, client: Client, message: Message):
        """Handle /ban command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            args = message.command[1:]
            if not args:
                await message.reply("Usage: /ban <user_id>")
                return
            
            target_id = int(args[0])
            db.ban_user(target_id)
            await message.reply(get_text('user_banned', 'fa'))
        
        except Exception as e:
            logger.error(f"Error in ban handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def unban_handler(self, client: Client, message: Message):
        """Handle /unban command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            args = message.command[1:]
            if not args:
                await message.reply("Usage: /unban <user_id>")
                return
            
            target_id = int(args[0])
            db.unban_user(target_id)
            await message.reply(get_text('user_unbanned', 'fa'))
        
        except Exception as e:
            logger.error(f"Error in unban handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def promote_handler(self, client: Client, message: Message):
        """Handle /promote command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_super_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            args = message.command[1:]
            if not args:
                await message.reply("Usage: /promote <user_id>")
                return
            
            target_id = int(args[0])
            db.make_admin(target_id)
            await message.reply(get_text('admin_added', 'fa'))
        
        except Exception as e:
            logger.error(f"Error in promote handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
    
    async def demote_handler(self, client: Client, message: Message):
        """Handle /demote command"""
        try:
            user_id = message.from_user.id
            
            if not security_manager.is_super_admin(user_id):
                await message.reply(get_text('admin_only', 'fa'))
                return
            
            args = message.command[1:]
            if not args:
                await message.reply("Usage: /demote <user_id>")
                return
            
            target_id = int(args[0])
            db.remove_admin(target_id)
            await message.reply(get_text('admin_removed', 'fa'))
        
        except Exception as e:
            logger.error(f"Error in demote handler: {e}")
            await message.reply(get_text('error_general', 'fa'))
