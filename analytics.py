"""
Advanced Proxy & VPN Miner Bot - Analytics Module
Version: 9.0.0 Ultimate
Event tracking and statistics collection
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

from database import db

logger = logging.getLogger(__name__)

class Analytics:
    """Analytics and event tracking"""
    
    # Event types
    EVENT_USER_JOINED = 'user_joined'
    EVENT_SETTINGS_CHANGED = 'settings_changed'
    EVENT_CONFIG_SENT = 'config_sent'
    EVENT_CONFIG_RECEIVED = 'config_received'
    EVENT_REPORT_SUBMITTED = 'report_submitted'
    EVENT_DONATION_INITIATED = 'donation_initiated'
    EVENT_DONATION_COMPLETED = 'donation_completed'
    EVENT_PREMIUM_ACTIVATED = 'premium_activated'
    EVENT_ERROR = 'error'
    EVENT_SUCCESS = 'success'
    
    @staticmethod
    def log_event(event_type: str, user_id: int, event_data: Dict = None, status: str = 'success'):
        """Log analytics event"""
        try:
            data_str = json.dumps(event_data) if event_data else '{}'
            db.log_event(event_type, data_str, user_id, status)
            logger.info(f"Event logged: {event_type} for user {user_id}")
        except Exception as e:
            logger.error(f"Error logging event: {e}")
    
    @staticmethod
    def get_event_count(event_type: str, days: int = 1) -> int:
        """Get count of events in last N days"""
        try:
            cutoff_time = datetime.now() - timedelta(days=days)
            
            logs = db.get_logs()
            count = 0
            
            for log in logs:
                try:
                    if log.get('level') == event_type:
                        log_time = datetime.fromisoformat(log.get('created_at', ''))
                        if log_time >= cutoff_time:
                            count += 1
                except:
                    pass
            
            return count
        
        except Exception as e:
            logger.error(f"Error getting event count: {e}")
            return 0
    
    @staticmethod
    def get_user_stats(user_id: int) -> Dict:
        """Get user statistics"""
        try:
            user = db.get_user(user_id)
            if not user:
                return {}
            
            return {
                'user_id': user_id,
                'username': user.get('username'),
                'total_configs_received': user.get('total_received', 0),
                'donations': user.get('donation_count', 0),
                'total_donated': user.get('total_donated', 0),
                'is_premium': user.get('is_premium', 0),
                'created_at': user.get('created_at'),
                'last_seen': user.get('last_seen')
            }
        
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {}
    
    @staticmethod
    def get_global_stats() -> Dict:
        """Get global bot statistics"""
        try:
            stats = db.get_stats()
            
            return {
                'total_users': stats.get('active_users', 0),
                'premium_users': stats.get('premium_users', 0),
                'total_configs': stats.get('total_configs', 0),
                'alive_configs': stats.get('alive_configs', 0),
                'average_ping': stats.get('avg_ping', 0),
                'active_messages': stats.get('active_messages', 0),
                'total_messages': stats.get('total_messages', 0),
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error getting global stats: {e}")
            return {}
    
    @staticmethod
    def get_hourly_stats(hours: int = 24) -> List[Dict]:
        """Get hourly statistics for last N hours"""
        try:
            stats_list = []
            
            for i in range(hours):
                hour_time = datetime.now() - timedelta(hours=hours-i-1)
                next_hour = hour_time + timedelta(hours=1)
                
                logs = db.get_logs()
                hour_stats = {
                    'hour': hour_time.strftime('%Y-%m-%d %H:00'),
                    'events': 0,
                    'errors': 0
                }
                
                for log in logs:
                    try:
                        log_time = datetime.fromisoformat(log.get('created_at', ''))
                        if hour_time <= log_time < next_hour:
                            hour_stats['events'] += 1
                            if log.get('level') == 'ERROR':
                                hour_stats['errors'] += 1
                    except:
                        pass
                
                stats_list.append(hour_stats)
            
            return stats_list
        
        except Exception as e:
            logger.error(f"Error getting hourly stats: {e}")
            return []
    
    @staticmethod
    def get_top_users(limit: int = 10) -> List[Dict]:
        """Get top users by donation"""
        try:
            users = db.get_all_users()
            
            # Sort by total donated
            sorted_users = sorted(users, key=lambda x: x.get('total_donated', 0), reverse=True)
            
            return [
                {
                    'user_id': u['user_id'],
                    'username': u.get('username'),
                    'total_donated': u.get('total_donated', 0),
                    'donations': u.get('donation_count', 0)
                }
                for u in sorted_users[:limit]
            ]
        
        except Exception as e:
            logger.error(f"Error getting top users: {e}")
            return []

# Global instance
analytics = Analytics()
