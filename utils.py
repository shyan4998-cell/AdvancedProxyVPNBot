"""
Advanced Proxy & VPN Miner Bot - Utils Module
Version: 9.0.0 Ultimate
Utility functions and helpers
"""

import os
import shutil
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import hashlib
import base64
import random
import string

from config import (
    PROXIES_ARCHIVE_DIR, VPN_ARCHIVE_DIR, LOGS_DIR, BACKUP_DIR,
    BOT_VERSION, BOT_NAME, BOT_DESCRIPTION
)

logger = logging.getLogger(__name__)

class FileManager:
    """File and archive management"""
    
    @staticmethod
    def ensure_directories():
        """Create necessary directories"""
        for directory in [PROXIES_ARCHIVE_DIR, VPN_ARCHIVE_DIR, LOGS_DIR, BACKUP_DIR]:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def add_to_archive(archive_type: str, config_type: str, content: str) -> bool:
        """Add config to archive"""
        try:
            if archive_type == 'proxy':
                directory = PROXIES_ARCHIVE_DIR
            else:
                directory = VPN_ARCHIVE_DIR
            
            filename = f"{directory}/{config_type}.txt"
            
            # Check for duplicates
            if os.path.exists(filename):
                with open(filename, 'r') as f:
                    if content in f.read():
                        return False
            
            # Append to file
            with open(filename, 'a') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] {content}\n")
            
            return True
        except Exception as e:
            logger.error(f"Error adding to archive: {e}")
            return False
    
    @staticmethod
    def get_archive_size(archive_type: str) -> int:
        """Get archive size in bytes"""
        try:
            directory = PROXIES_ARCHIVE_DIR if archive_type == 'proxy' else VPN_ARCHIVE_DIR
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
            return total_size
        except Exception as e:
            logger.error(f"Error getting archive size: {e}")
            return 0
    
    @staticmethod
    def cleanup_old_archives(days: int = 30):
        """Clean up old archive files"""
        try:
            cutoff_time = datetime.now() - timedelta(days=days)
            
            for directory in [PROXIES_ARCHIVE_DIR, VPN_ARCHIVE_DIR]:
                for filename in os.listdir(directory):
                    filepath = os.path.join(directory, filename)
                    if os.path.isfile(filepath):
                        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                        if mtime < cutoff_time:
                            os.remove(filepath)
                            logger.info(f"Deleted old archive: {filepath}")
        except Exception as e:
            logger.error(f"Error cleaning archives: {e}")

class BackupManager:
    """Database and file backup management"""
    
    @staticmethod
    def create_backup(db_path: str) -> Optional[str]:
        """Create database backup"""
        try:
            backup_dir = Path(BACKUP_DIR)
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f"backup_{timestamp}.db"
            backup_path = backup_dir / backup_name
            
            shutil.copy2(db_path, str(backup_path))
            logger.info(f"Backup created: {backup_path}")
            
            return str(backup_path)
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return None
    
    @staticmethod
    def restore_backup(backup_path: str, db_path: str) -> bool:
        """Restore database from backup"""
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Backup not found: {backup_path}")
                return False
            
            shutil.copy2(backup_path, db_path)
            logger.info(f"Database restored from: {backup_path}")
            
            return True
        except Exception as e:
            logger.error(f"Error restoring backup: {e}")
            return False
    
    @staticmethod
    def cleanup_old_backups(days: int = 7):
        """Delete old backups"""
        try:
            backup_dir = Path(BACKUP_DIR)
            cutoff_time = datetime.now() - timedelta(days=days)
            
            for backup_file in backup_dir.glob('backup_*.db'):
                mtime = datetime.fromtimestamp(backup_file.stat().st_mtime)
                if mtime < cutoff_time:
                    backup_file.unlink()
                    logger.info(f"Deleted old backup: {backup_file}")
        except Exception as e:
            logger.error(f"Error cleaning backups: {e}")

class TextFormatter:
    """Text formatting utilities"""
    
    @staticmethod
    def format_size(bytes_size: int) -> str:
        """Format bytes to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
    
    @staticmethod
    def format_duration(seconds: int) -> str:
        """Format seconds to duration string"""
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    @staticmethod
    def format_config_info(config: Dict) -> str:
        """Format config to display string"""
        return f"""Config: {config.get('config_type', 'unknown')}
        Host: {config.get('host', 'N/A')}
        Port: {config.get('port', 'N/A')}
        Ping: {config.get('ping_ms', 'N/A')}ms
        Status: {'Alive' if config.get('is_alive') else 'Dead'}
        """

class ValidationHelper:
    """Input validation helpers"""
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Validate URL"""
        try:
            from urllib.parse import urlparse
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except:
            return False
    
    @staticmethod
    def is_valid_ip(ip: str) -> bool:
        """Validate IP address"""
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        
        try:
            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False
            return True
        except:
            return False
    
    @staticmethod
    def is_valid_port(port: int) -> bool:
        """Validate port number"""
        return 1 <= port <= 65535
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

class CryptoHelper:
    """Encryption and hashing utilities"""
    
    @staticmethod
    def generate_hash(data: str, algorithm: str = 'sha256') -> str:
        """Generate hash"""
        if algorithm == 'md5':
            return hashlib.md5(data.encode()).hexdigest()
        elif algorithm == 'sha1':
            return hashlib.sha1(data.encode()).hexdigest()
        else:
            return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def encode_base64(data: str) -> str:
        """Encode to base64"""
        return base64.b64encode(data.encode()).decode()
    
    @staticmethod
    def decode_base64(data: str) -> Optional[str]:
        """Decode from base64"""
        try:
            return base64.b64decode(data).decode()
        except:
            return None
    
    @staticmethod
    def generate_token(length: int = 32) -> str:
        """Generate random token"""
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

class JSONHelper:
    """JSON utilities"""
    
    @staticmethod
    def safe_dumps(obj: Any, indent: int = 2) -> str:
        """Safe JSON dumps"""
        try:
            return json.dumps(obj, indent=indent, default=str)
        except:
            return '{}'
    
    @staticmethod
    def safe_loads(data: str) -> Dict:
        """Safe JSON loads"""
        try:
            return json.loads(data)
        except:
            return {}

class PerformanceHelper:
    """Performance monitoring"""
    
    @staticmethod
    def measure_time(func):
        """Measure function execution time"""
        async def wrapper(*args, **kwargs):
            start = asyncio.get_event_loop().time()
            result = await func(*args, **kwargs)
            end = asyncio.get_event_loop().time()
            logger.info(f"{func.__name__} took {end - start:.2f}s")
            return result
        return wrapper

# Initialize directories on import
FileManager.ensure_directories()
