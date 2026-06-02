"""
Advanced Proxy & VPN Miner Bot - Payment System Module
Version: 9.0.0 Ultimate
Handling donations and premium subscriptions
"""

import logging
import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import uuid

from config import (
    DONATION_GATEWAY, ZARINPAL_MERCHANT_ID, DONATION_MIN_AMOUNT,
    DONATION_MAX_AMOUNT, PREMIUM_PRICES
)
from database import db

logger = logging.getLogger(__name__)

class PaymentProcessor:
    """Handle payments and subscriptions"""
    
    def __init__(self):
        self.merchant_id = ZARINPAL_MERCHANT_ID
        self.gateway = DONATION_GATEWAY
    
    async def create_donation_request(self, user_id: int, amount: int, description: str = 'Donation') -> Optional[str]:
        """Create donation payment request"""
        try:
            if amount < DONATION_MIN_AMOUNT or amount > DONATION_MAX_AMOUNT:
                logger.warning(f"Invalid donation amount: {amount}")
                return None
            
            # Generate unique transaction ID
            transaction_id = str(uuid.uuid4())
            
            if self.gateway == 'zarinpal':
                payment_url = await self._create_zarinpal_request(amount, transaction_id, description)
            elif self.gateway == 'idpay':
                payment_url = await self._create_idpay_request(amount, transaction_id, description)
            else:
                return None
            
            # Save to database
            db.add_donation(user_id, amount, self.gateway, transaction_id)
            
            logger.info(f"Created donation request for user {user_id}: {transaction_id}")
            return payment_url
        
        except Exception as e:
            logger.error(f"Error creating donation request: {e}")
            return None
    
    async def _create_zarinpal_request(self, amount: int, transaction_id: str, description: str) -> Optional[str]:
        """Create Zarinpal payment request"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                data = {
                    'merchant_id': self.merchant_id,
                    'amount': amount,
                    'callback_url': 'https://your-domain.com/callback/zarinpal',
                    'description': description,
                    'metadata': {'transaction_id': transaction_id}
                }
                
                async with session.post(
                    'https://api.zarinpal.com/rest/web/pay/request.json',
                    json=data,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    result = await resp.json()
                    
                    if result.get('Status') == 100:
                        authority = result.get('Authority')
                        return f"https://www.zarinpal.com/pg/StartPay/{authority}"
            
            return None
        
        except Exception as e:
            logger.error(f"Zarinpal request error: {e}")
            return None
    
    async def _create_idpay_request(self, amount: int, transaction_id: str, description: str) -> Optional[str]:
        """Create Idpay payment request"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                headers = {
                    'Content-Type': 'application/json',
                    'X-API-KEY': 'your_idpay_api_key',
                    'X-SANDBOX': '1'  # Remove in production
                }
                
                data = {
                    'order_id': transaction_id,
                    'amount': amount,
                    'phone': '',
                    'mail': '',
                    'name': 'Donation',
                    'desc': description,
                    'callback': 'https://your-domain.com/callback/idpay'
                }
                
                async with session.post(
                    'https://api.idpay.ir/v1.1/payment',
                    json=data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    result = await resp.json()
                    
                    if result.get('http_status') == 201:
                        track_id = result.get('id')
                        return f"https://idpay.ir/web/gateway/{track_id}"
            
            return None
        
        except Exception as e:
            logger.error(f"Idpay request error: {e}")
            return None
    
    async def verify_donation(self, transaction_id: str, reference_id: str) -> bool:
        """Verify donation payment"""
        try:
            if self.gateway == 'zarinpal':
                verified = await self._verify_zarinpal(transaction_id, reference_id)
            elif self.gateway == 'idpay':
                verified = await self._verify_idpay(transaction_id, reference_id)
            else:
                return False
            
            if verified:
                db.verify_donation(transaction_id)
                logger.info(f"Donation verified: {transaction_id}")
            
            return verified
        
        except Exception as e:
            logger.error(f"Error verifying donation: {e}")
            return False
    
    async def _verify_zarinpal(self, transaction_id: str, reference_id: str) -> bool:
        """Verify with Zarinpal"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                data = {
                    'merchant_id': self.merchant_id,
                    'authority': reference_id,
                    'amount': 0  # Will be checked
                }
                
                async with session.post(
                    'https://api.zarinpal.com/rest/web/verify.json',
                    json=data,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    result = await resp.json()
                    return result.get('Status') == 100
            
            return False
        
        except Exception as e:
            logger.error(f"Zarinpal verification error: {e}")
            return False
    
    async def _verify_idpay(self, transaction_id: str, reference_id: str) -> bool:
        """Verify with Idpay"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                headers = {
                    'Content-Type': 'application/json',
                    'X-API-KEY': 'your_idpay_api_key',
                    'X-SANDBOX': '1'  # Remove in production
                }
                
                data = {
                    'id': reference_id,
                    'order_id': transaction_id
                }
                
                async with session.post(
                    'https://api.idpay.ir/v1.1/payment/verify',
                    json=data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    result = await resp.json()
                    return result.get('http_status') == 200 and result.get('status') == 10
            
            return False
        
        except Exception as e:
            logger.error(f"Idpay verification error: {e}")
            return False

class PremiumManager:
    """Manage premium subscriptions"""
    
    @staticmethod
    def create_subscription(user_id: int, plan_type: str) -> bool:
        """Create premium subscription"""
        try:
            if plan_type not in PREMIUM_PRICES:
                logger.warning(f"Invalid plan type: {plan_type}")
                return False
            
            # Calculate expiration
            if plan_type == '1_month':
                expires_at = datetime.now() + timedelta(days=30)
            elif plan_type == '3_months':
                expires_at = datetime.now() + timedelta(days=90)
            elif plan_type == '6_months':
                expires_at = datetime.now() + timedelta(days=180)
            elif plan_type == '1_year':
                expires_at = datetime.now() + timedelta(days=365)
            else:
                return False
            
            db.add_premium_subscription(user_id, plan_type, expires_at)
            logger.info(f"Premium subscription created for user {user_id}: {plan_type}")
            
            return True
        
        except Exception as e:
            logger.error(f"Error creating subscription: {e}")
            return False
    
    @staticmethod
    def is_premium(user_id: int) -> bool:
        """Check if user has active premium"""
        try:
            user = db.get_user(user_id)
            if not user:
                return False
            
            if user.get('is_premium', 0) == 0:
                return False
            
            premium_until = user.get('premium_until')
            if not premium_until:
                return False
            
            try:
                limit_time = datetime.fromisoformat(premium_until)
                return datetime.now() < limit_time
            except:
                return False
        
        except Exception as e:
            logger.error(f"Error checking premium: {e}")
            return False
    
    @staticmethod
    def get_premium_info(user_id: int) -> Optional[Dict]:
        """Get premium subscription info"""
        try:
            subscription = db.get_premium_subscription(user_id)
            if not subscription:
                return None
            
            return {
                'plan_type': subscription.get('plan_type'),
                'started_at': subscription.get('started_at'),
                'expires_at': subscription.get('expires_at'),
                'is_active': datetime.fromisoformat(subscription.get('expires_at', '')) > datetime.now(),
                'days_remaining': (datetime.fromisoformat(subscription.get('expires_at', '')) - datetime.now()).days
            }
        
        except Exception as e:
            logger.error(f"Error getting premium info: {e}")
            return None

# Global instances
payment_processor = PaymentProcessor()
premium_manager = PremiumManager()
