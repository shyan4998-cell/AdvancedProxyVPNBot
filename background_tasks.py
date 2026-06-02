"""
Advanced Proxy & VPN Miner Bot - Background Tasks Module
Version: 9.0.0 Ultimate
Automated background engines and schedulers
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import traceback

from config import (
    MINING_INTERVAL, PURGE_INTERVAL, PURGE_AGE_HOURS,
    HEALTH_CHECK_INTERVAL, BACKUP_INTERVAL, BACKUP_RETENTION_DAYS,
    STATS_COLLECTOR_INTERVAL, PREMIUM_SEND_INTERVAL, CONFIGS_PER_CYCLE,
    PREMIUM_CONFIGS_PER_CYCLE
)
from database import db
from mining_engine import mining_engine
from ping_simulator import ping_sim
from archive_manager import archive_manager
from utils import BackupManager, FileManager
from translations import get_text

logger = logging.getLogger(__name__)

class BackgroundTasks:
    """Background automated tasks"""
    
    def __init__(self, bot):
        self.bot = bot
        self.running = False
        self.tasks = []
    
    async def start_all(self):
        """Start all background tasks"""
        self.running = True
        logger.info("Starting background tasks...")
        
        self.tasks = [
            asyncio.create_task(self.autopilot_engine()),
            asyncio.create_task(self.purge_engine()),
            asyncio.create_task(self.health_check_engine()),
            asyncio.create_task(self.backup_engine()),
            asyncio.create_task(self.stats_collector_engine()),
            asyncio.create_task(self.premium_distribution_engine()),
        ]
        
        await asyncio.gather(*self.tasks, return_exceptions=True)
    
    async def stop_all(self):
        """Stop all background tasks"""
        self.running = False
        logger.info("Stopping background tasks...")
        
        for task in self.tasks:
            if not task.done():
                task.cancel()
        
        await asyncio.gather(*self.tasks, return_exceptions=True)
    
    async def autopilot_engine(self):
        """Main mining and distribution engine"""
        while self.running:
            try:
                logger.info("Autopilot cycle started")
                
                # Mine configs from sources
                configs = await mining_engine.mine_from_sources()
                logger.info(f"Mined {len(configs)} configs")
                
                # Save to database
                saved_count = 0
                for config in configs:
                    if db.add_config(
                        config_id=config['config_id'],
                        config_type=config['config_type'],
                        config_content=config['config_content'],
                        host=config.get('host'),
                        port=config.get('port'),
                        source='miner'
                    ):
                        saved_count += 1
                        
                        # Add to archive
                        archive_manager.add_proxy(
                            config['config_type'],
                            config['config_content']
                        ) if config['config_type'] in ['http', 'https', 'socks4', 'socks5'] else \
                        archive_manager.add_vpn(
                            config['config_type'],
                            config['config_content']
                        )
                
                logger.info(f"Saved {saved_count} new configs")
                
                # Get active users
                users = db.get_all_users({'is_active': 1, 'is_banned': 0})
                logger.info(f"Found {len(users)} active users")
                
                # Distribute configs to users
                for user in users:
                    try:
                        user_id = user['user_id']
                        language = user.get('language', 'fa')
                        country = user.get('country', 'Global')
                        topic = user.get('topic', 'both')
                        
                        # Get configs based on user preferences
                        if topic == 'proxies':
                            configs_to_send = db.get_all_alive_configs(limit=CONFIGS_PER_CYCLE)
                            configs_to_send = [c for c in configs_to_send if c['config_type'] in ['http', 'https', 'socks4', 'socks5']]
                        elif topic == 'vpns':
                            configs_to_send = db.get_all_alive_configs(limit=CONFIGS_PER_CYCLE)
                            configs_to_send = [c for c in configs_to_send if c['config_type'] not in ['http', 'https', 'socks4', 'socks5']]
                        else:
                            configs_to_send = db.get_all_alive_configs(limit=CONFIGS_PER_CYCLE)
                        
                        if not configs_to_send:
                            continue
                        
                        # Send to user
                        for config in configs_to_send:
                            try:
                                # Test ping
                                ping_result = ping_sim.simulate_ping(config['config_type'], country)
                                
                                # Update config
                                db.update_config(
                                    config['config_id'],
                                    ping_ms=ping_result['ping_ms'],
                                    is_alive=ping_result['is_alive'],
                                    times_used=config['times_used'] + 1,
                                    last_tested=datetime.now()
                                )
                                
                                # Send message
                                message_text = get_text('new_config', language,
                                    type=config['config_type'],
                                    host=config.get('host', 'N/A'),
                                    port=config.get('port', 'N/A'),
                                    ping=ping_result['ping_ms'],
                                    status='Alive' if ping_result['is_alive'] else 'Dead'
                                )
                                
                                await self.bot.send_message(user_id, message_text)
                                
                                # Save message
                                db.save_message(
                                    chat_id=user_id,
                                    telegram_message_id=0,
                                    config_id=config['config_id'],
                                    config_content=config['config_content'],
                                    config_type=config['config_type'],
                                    ping_ms=ping_result['ping_ms'],
                                    user_id=user_id
                                )
                                
                            except Exception as e:
                                logger.warning(f"Error sending to user {user_id}: {e}")
                    
                    except Exception as e:
                        logger.error(f"Error processing user {user.get('user_id')}: {e}")
                
                logger.info("Autopilot cycle completed")
                await asyncio.sleep(MINING_INTERVAL)
            
            except Exception as e:
                logger.error(f"Autopilot error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)
    
    async def purge_engine(self):
        """Remove dead configs and old messages"""
        while self.running:
            try:
                logger.info("Purge cycle started")
                
                # Get old messages
                old_messages = db.get_old_messages(hours=PURGE_AGE_HOURS)
                logger.info(f"Found {len(old_messages)} old messages")
                
                deleted_count = 0
                for message in old_messages:
                    try:
                        # Try to delete from Telegram
                        try:
                            await self.bot.delete_message(message['chat_id'], message['telegram_message_id'])
                        except:
                            pass
                        
                        # Mark as deleted in database
                        db.mark_message_deleted(message['id'])
                        deleted_count += 1
                    except Exception as e:
                        logger.warning(f"Error deleting message: {e}")
                
                logger.info(f"Purged {deleted_count} old messages")
                
                # Mark dead configs
                all_configs = db.get_all_alive_configs()
                dead_ids = [c['config_id'] for c in all_configs if not c['is_alive']]
                
                if dead_ids:
                    db.mark_configs_dead(dead_ids)
                    logger.info(f"Marked {len(dead_ids)} configs as dead")
                
                logger.info("Purge cycle completed")
                await asyncio.sleep(PURGE_INTERVAL)
            
            except Exception as e:
                logger.error(f"Purge error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)
    
    async def health_check_engine(self):
        """Monitor bot and system health"""
        while self.running:
            try:
                logger.info("Health check started")
                
                health_status = {
                    'database': False,
                    'telegram': False,
                    'mining_sources': False,
                    'timestamp': datetime.now().isoformat()
                }
                
                # Check database
                try:
                    stats = db.get_stats()
                    health_status['database'] = True
                    logger.info(f"Database: OK - {stats['active_users']} users, {stats['alive_configs']} configs")
                except Exception as e:
                    logger.error(f"Database check failed: {e}")
                
                # Check Telegram connection
                try:
                    me = await self.bot.get_me()
                    health_status['telegram'] = True
                    logger.info(f"Telegram: OK - {me.username}")
                except Exception as e:
                    logger.error(f"Telegram check failed: {e}")
                
                # Check mining sources
                try:
                    sources = db.get_mining_sources(active_only=True)
                    if len(sources) >= 3:
                        health_status['mining_sources'] = True
                        logger.info(f"Mining sources: OK - {len(sources)} active sources")
                    else:
                        logger.warning(f"Mining sources: LOW - only {len(sources)} sources")
                except Exception as e:
                    logger.error(f"Mining sources check failed: {e}")
                
                # Log health status
                db.log_message('INFO', 'Health check', json.dumps(health_status), 'health_check')
                
                logger.info(f"Health check completed: {health_status}")
                await asyncio.sleep(HEALTH_CHECK_INTERVAL)
            
            except Exception as e:
                logger.error(f"Health check error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)
    
    async def backup_engine(self):
        """Create periodic database backups"""
        while self.running:
            try:
                logger.info("Backup cycle started")
                
                from config import DATABASE_PATH
                
                # Create backup
                backup_path = BackupManager.create_backup(DATABASE_PATH)
                if backup_path:
                    db.add_backup(backup_path, os.path.getsize(backup_path))
                    logger.info(f"Backup created: {backup_path}")
                else:
                    logger.error("Backup creation failed")
                
                # Clean old backups
                BackupManager.cleanup_old_backups(BACKUP_RETENTION_DAYS)
                
                logger.info("Backup cycle completed")
                await asyncio.sleep(BACKUP_INTERVAL)
            
            except Exception as e:
                logger.error(f"Backup error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)
    
    async def stats_collector_engine(self):
        """Collect and store analytics"""
        while self.running:
            try:
                logger.info("Stats collection started")
                
                stats = db.get_stats()
                
                db.log_event(
                    'daily_stats',
                    f"Active users: {stats['active_users']}, Configs: {stats['alive_configs']}, Avg ping: {stats['avg_ping']}ms",
                    status='success'
                )
                
                logger.info(f"Stats collected: {stats}")
                await asyncio.sleep(STATS_COLLECTOR_INTERVAL)
            
            except Exception as e:
                logger.error(f"Stats collection error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)
    
    async def premium_distribution_engine(self):
        """Send configs to premium users more frequently"""
        while self.running:
            try:
                logger.info("Premium distribution cycle started")
                
                # Get premium users
                premium_users = db.get_all_users({'is_premium': 1})
                logger.info(f"Found {len(premium_users)} premium users")
                
                for user in premium_users:
                    try:
                        user_id = user['user_id']
                        language = user.get('language', 'fa')
                        country = user.get('country', 'Global')
                        topic = user.get('topic', 'both')
                        
                        # Get best configs (lowest ping)
                        if topic == 'proxies':
                            configs_to_send = db.get_all_alive_configs(limit=PREMIUM_CONFIGS_PER_CYCLE)
                            configs_to_send = [c for c in configs_to_send if c['config_type'] in ['http', 'https', 'socks4', 'socks5']]
                        elif topic == 'vpns':
                            configs_to_send = db.get_all_alive_configs(limit=PREMIUM_CONFIGS_PER_CYCLE)
                            configs_to_send = [c for c in configs_to_send if c['config_type'] not in ['http', 'https', 'socks4', 'socks5']]
                        else:
                            configs_to_send = db.get_all_alive_configs(limit=PREMIUM_CONFIGS_PER_CYCLE)
                        
                        # Send to premium user
                        for config in configs_to_send:
                            try:
                                message_text = get_text('new_config', language,
                                    type=config['config_type'],
                                    host=config.get('host', 'N/A'),
                                    port=config.get('port', 'N/A'),
                                    ping=config.get('ping_ms', 0),
                                    status='Alive' if config.get('is_alive') else 'Dead'
                                )
                                
                                await self.bot.send_message(user_id, f"{message_text}\n\n{get_text('premium_feature', language)}")
                            except Exception as e:
                                logger.warning(f"Error sending premium config: {e}")
                    
                    except Exception as e:
                        logger.error(f"Error processing premium user: {e}")
                
                logger.info("Premium distribution cycle completed")
                await asyncio.sleep(PREMIUM_SEND_INTERVAL)
            
            except Exception as e:
                logger.error(f"Premium distribution error: {e}\n{traceback.format_exc()}")
                await asyncio.sleep(60)

import json
import os
