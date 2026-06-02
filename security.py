"""
Advanced Proxy & VPN Miner Bot - Security Module
Version: 9.0.0 Ultimate
Rate limiting, input validation, and security checks
"""

import logging
import time
import hashlib
from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from config import (
    RATE_LIMIT_PER_USER, RATE_LIMIT_WINDOW, BANNED_KEYWORDS,
    MAX_INPUT_LENGTH, BAN_DURATION_HOURS, ADMIN_IDS, SUPER_ADMIN_IDS
)
from database import db

logger = logging.getLogger(__name__)

class RateLimiter:
    """Rate limiting for users"""
    
    def __init__(self):
        self.user_requests: Dict[int, list] = defaultdict(list)
        self.lock = None
    
    def check_request(self, user_id: int) -> Tuple[bool, Optional[int]]:
        """Check if user exceeded rate limit
        Returns: (allowed, wait_seconds)
        """
        now = time.time()
        
        # Clean old requests
        self.user_requests[user_id] = [
            req_time for req_time in self.user_requests[user_id]
            if now - req_time < RATE_LIMIT_WINDOW
        ]
        
        # Check limit
        if len(self.user_requests[user_id]) >= RATE_LIMIT_PER_USER:
            oldest_request = self.user_requests[user_id][0]
            wait_seconds = int(RATE_LIMIT_WINDOW - (now - oldest_request)) + 1
            return False, wait_seconds
        
        # Add new request
        self.user_requests[user_id].append(now)
        return True, None
    
    def reset_user(self, user_id: int):
        """Reset user's rate limit"""
        self.user_requests[user_id] = []

class SecurityManager:
    """Security management and validation"""
    
    @staticmethod
    def sanitize_input(text: str, max_length: int = MAX_INPUT_LENGTH) -> str:
        """Sanitize user input"""
        if not text:
            return ""
        
        if len(text) > max_length:
            text = text[:max_length]
        
        # Remove dangerous characters
        dangerous_chars = ['<', '>', '"', "'", ';', '`', '\\', '/']
        for char in dangerous_chars:
            text = text.replace(char, '')
        
        return text.strip()
    
    @staticmethod
    def is_admin(user_id: int) -> bool:
        """Check if user is admin"""
        return user_id in ADMIN_IDS
    
    @staticmethod
    def is_super_admin(user_id: int) -> bool:
        """Check if user is super admin"""
        return user_id in SUPER_ADMIN_IDS
    
    @staticmethod
    def is_banned(user_id: int) -> bool:
        """Check if user is banned"""
        user = db.get_user(user_id)
        if not user:
            return False
        return user.get('is_banned', 0) == 1
    
    @staticmethod
    def is_limited(user_id: int) -> bool:
        """Check if user is limited"""
        user = db.get_user(user_id)
        if not user:
            return False
        
        if user.get('is_limited', 0) == 0:
            return False
        
        limit_until = user.get('limit_until')
        if not limit_until:
            return False
        
        try:
            limit_time = datetime.fromisoformat(limit_until)
            return datetime.now() < limit_time
        except:
            return False
    
    @staticmethod
    def contains_banned_keywords(text: str) -> bool:
        """Check if text contains banned keywords"""
        text_lower = text.lower()
        for keyword in BANNED_KEYWORDS:
            if keyword.lower() in text_lower:
                return True
        return False
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password"""
        return SecurityManager.hash_password(password) == hashed
    
    @staticmethod
    def generate_token(user_id: int) -> str:
        """Generate security token"""
        token_str = f"{user_id}{time.time()}{hashlib.sha256(str(time.time()).encode()).hexdigest()}"
        return hashlib.sha256(token_str.encode()).hexdigest()[:32]

# Global instances
rate_limiter = RateLimiter()
security_manager = SecurityManager()
