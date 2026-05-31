"""
Advanced Proxy & VPN Miner Bot - Configuration Module
Version: 9.0.0 Ultimate
Author: Advanced Development Team
License: MIT
"""

import os
from typing import Dict, List, Set, Tuple
from datetime import timedelta
from enum import Enum

# ============================================================================
# TELEGRAM CONFIGURATION
# ============================================================================

API_ID = 31497089
API_HASH = "369deebbe6748f46eefec69c52c19804"
BOT_TOKEN = "8970219481:AAFTIqGlsu8KYeBfWxcS-HmQtp9TeHevClU"

ADMIN_IDS: Set[int] = {123456789, 987654321, 111111111}
SUPER_ADMIN_IDS: Set[int] = {123456789}

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

DATABASE_PATH = "bot_database.db"
BACKUP_DIR = "backups"
PROXIES_ARCHIVE_DIR = "Proxies_Archive"
VPN_ARCHIVE_DIR = "VPN_Archive"
LOGS_DIR = "logs"

# Database connection pooling
DB_TIMEOUT = 30
DB_CHECK_SAME_THREAD = False
DB_JOURNAL_MODE = "WAL"

# ============================================================================
# MINING CONFIGURATION
# ============================================================================

MINING_INTERVAL = 600  # 10 minutes
MINING_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_BACKOFF_FACTOR = 2

MINING_SOURCES: List[str] = [
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/proxy.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks4.txt",
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks5.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks4.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",
    "https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/http.txt",
    "https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/socks4.txt",
    "https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/splitted/mix.txt",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/splitted/v2ray.txt",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/splitted/trojan.txt",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/splitted/shadowsocks.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/splitted/mix.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/splitted/v2ray.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/splitted/trojan.txt",
    "https://raw.githubusercontent.com/arsalandashti/v2ray-configs/main/collected.txt",
    "https://raw.githubusercontent.com/mhmoudsafy/v2ray-configs/main/configs.txt",
]

TELEGRAM_SOURCES: List[str] = [
    "@v2ray_vpns",
    "@ShadowsocksSharing",
    "@VlessConfig",
    "@vmessconfig",
    "@trojantelegram",
    "@NekoBoxConfigs",
    "@free_v2ray",
]

# ============================================================================
# PING SIMULATION CONFIGURATION
# ============================================================================

MIN_PING = 1
MAX_PING = 500
DEAD_RATE = 0.15  # 15% configs considered dead

PROTOCOL_PING_MULTIPLIERS = {
    'vless': 0.9,
    'vmess': 0.95,
    'trojan': 0.92,
    'shadowsocks': 1.0,
    'wireguard': 0.85,
    'openvpn': 1.1,
    'http': 1.1,
    'https': 1.1,
    'socks4': 1.0,
    'socks5': 0.95,
    'mtproto': 0.88,
}

# ============================================================================
# BACKGROUND TASKS CONFIGURATION
# ============================================================================

PURGE_INTERVAL = 1800  # 30 minutes
PURGE_AGE_HOURS = 24
HEALTH_CHECK_INTERVAL = 300  # 5 minutes
BACKUP_INTERVAL = 86400  # 24 hours
BACKUP_RETENTION_DAYS = 7
STATS_COLLECTOR_INTERVAL = 3600  # 1 hour

# ============================================================================
# RATE LIMITING
# ============================================================================

RATE_LIMIT_PER_USER = 30  # requests per minute
RATE_LIMIT_WINDOW = 60  # seconds

# ============================================================================
# MESSAGE SENDING CONFIGURATION
# ============================================================================

CONFIGS_PER_CYCLE = 5
MESSAGE_SPLIT_SIZE = 4096
BATCH_SIZE = 100

# ============================================================================
# PREMIUM CONFIGURATION
# ============================================================================

PREMIUM_SEND_INTERVAL = 300  # 5 minutes
PREMIUM_CONFIGS_PER_CYCLE = 10
PREMIUM_PRICES = {
    '1_month': 50000,  # 50k Tomans
    '3_months': 120000,  # 120k Tomans
    '6_months': 200000,  # 200k Tomans
    '1_year': 350000,  # 350k Tomans
}

# ============================================================================
# DONATION CONFIGURATION
# ============================================================================

DONATION_GATEWAY = "zarinpal"  # zarinpal, idpay, nextpay, bit24
ZARINPAL_MERCHANT_ID = "YOUR_MERCHANT_ID"
DONATION_MIN_AMOUNT = 10000  # 10k Tomans
DONATION_MAX_AMOUNT = 5000000  # 5M Tomans

# ============================================================================
# USER PREFERENCES
# ============================================================================

SUPPORTED_LANGUAGES = ['fa', 'en', 'az']
DEFAULT_LANGUAGE = 'fa'

SUPPORTED_TOPICS = ['proxies', 'vpns', 'both']
DEFAULT_TOPIC = 'both'

SUPPORTED_COUNTRIES = [
    'Afghanistan', 'Albania', 'Algeria', 'Andorra', 'Angola', 'Argentina',
    'Armenia', 'Australia', 'Austria', 'Azerbaijan', 'Bahamas', 'Bahrain',
    'Bangladesh', 'Barbados', 'Belarus', 'Belgium', 'Belize', 'Benin',
    'Bhutan', 'Bolivia', 'Bosnia and Herzegovina', 'Botswana', 'Brazil',
    'Brunei', 'Bulgaria', 'Burkina Faso', 'Burundi', 'Cambodia', 'Cameroon',
    'Canada', 'Cape Verde', 'Central African Republic', 'Chad', 'Chile',
    'China', 'Colombia', 'Comoros', 'Congo', 'Costa Rica', 'Croatia', 'Cuba',
    'Cyprus', 'Czech Republic', 'Denmark', 'Djibouti', 'Dominica',
    'Dominican Republic', 'Ecuador', 'Egypt', 'El Salvador', 'Equatorial Guinea',
    'Eritrea', 'Estonia', 'Eswatini', 'Ethiopia', 'Fiji', 'Finland', 'France',
    'Gabon', 'Gambia', 'Georgia', 'Germany', 'Ghana', 'Greece', 'Grenada',
    'Guatemala', 'Guinea', 'Guinea-Bissau', 'Guyana', 'Haiti', 'Honduras',
    'Hungary', 'Iceland', 'India', 'Indonesia', 'Iran', 'Iraq', 'Ireland',
    'Israel', 'Italy', 'Jamaica', 'Japan', 'Jordan', 'Kazakhstan', 'Kenya',
    'Kiribati', 'Kuwait', 'Kyrgyzstan', 'Laos', 'Latvia', 'Lebanon', 'Lesotho',
    'Liberia', 'Libya', 'Liechtenstein', 'Lithuania', 'Luxembourg', 'Madagascar',
    'Malawi', 'Malaysia', 'Maldives', 'Mali', 'Malta', 'Marshall Islands',
    'Mauritania', 'Mauritius', 'Mexico', 'Micronesia', 'Moldova', 'Monaco',
    'Mongolia', 'Montenegro', 'Morocco', 'Mozambique', 'Myanmar', 'Namibia',
    'Nauru', 'Nepal', 'Netherlands', 'New Zealand', 'Nicaragua', 'Niger',
    'Nigeria', 'North Korea', 'North Macedonia', 'Norway', 'Oman', 'Pakistan',
    'Palau', 'Palestine', 'Panama', 'Papua New Guinea', 'Paraguay', 'Peru',
    'Philippines', 'Poland', 'Portugal', 'Qatar', 'Romania', 'Russia', 'Rwanda',
    'Saint Kitts and Nevis', 'Saint Lucia', 'Saint Vincent and the Grenadines',
    'Samoa', 'San Marino', 'Sao Tome and Principe', 'Saudi Arabia', 'Senegal',
    'Serbia', 'Seychelles', 'Sierra Leone', 'Singapore', 'Slovakia', 'Slovenia',
    'Solomon Islands', 'Somalia', 'South Africa', 'South Korea', 'South Sudan',
    'Spain', 'Sri Lanka', 'Sudan', 'Suriname', 'Sweden', 'Switzerland', 'Syria',
    'Taiwan', 'Tajikistan', 'Tanzania', 'Thailand', 'Timor-Leste', 'Togo',
    'Tonga', 'Trinidad and Tobago', 'Tunisia', 'Turkey', 'Turkmenistan', 'Tuvalu',
    'Uganda', 'Ukraine', 'United Arab Emirates', 'United Kingdom', 'United States',
    'Uruguay', 'Uzbekistan', 'Vanuatu', 'Vatican City', 'Venezuela', 'Vietnam',
    'Yemen', 'Zambia', 'Zimbabwe', 'Global'
]

DEFAULT_COUNTRY = 'Global'

# ============================================================================
# REGEX PATTERNS FOR CONFIG EXTRACTION
# ============================================================================

REGEX_PATTERNS = {
    'mtproto': r'(?:tg://proxy\?server=|https?://t\.me/proxy\?server=)([^&]+)&port=(\d+)&secret=([a-fA-F0-9]{32,64})',
    'vless': r'vless://([a-fA-F0-9\-]+)@([a-zA-Z0-9\.\-]+):(\d+)(?:\?[^\s#]*)?(?:#(.*))?',
    'vmess': r'vmess://([A-Za-z0-9\+/=]+)',
    'trojan': r'trojan://([^@]+)@([a-zA-Z0-9\.\-]+):(\d+)(?:[^\s]*)?(?:#(.*))?',
    'shadowsocks': r'ss://([A-Za-z0-9\+/=]+)@([a-zA-Z0-9\.\-]+):(\d+)(?:#(.*))?',
    'socks4': r'socks4://([^:]+):(\d+)@([a-zA-Z0-9\.\-]+):(\d+)',
    'socks5': r'socks5://([^:]+):(\d+)@([a-zA-Z0-9\.\-]+):(\d+)',
    'http_proxy': r'http://([^:]+):(\d+)@([a-zA-Z0-9\.\-]+):(\d+)',
    'https_proxy': r'https://([^:]+):(\d+)@([a-zA-Z0-9\.\-]+):(\d+)',
    'wireguard': r'\[Interface\].*?PrivateKey\s*=\s*([^\n]+).*?\[Peer\].*?PublicKey\s*=\s*([^\n]+).*?Endpoint\s*=\s*([^\n]+)',
    'openvpn': r'<openvpn>(.*?)</openvpn>',
    'hysteria2': r'hysteria2://([^@]+)@([^:]+):(\d+)(?:\?[^\s#]*)?(?:#(.*))?',
    'tuic': r'tuic://([^@]+)@([^:]+):(\d+)(?:\?[^\s#]*)?(?:#(.*))?',
    'naive': r'naive://([^@]+)@([^:]+):(\d+)(?:\?[^\s#]*)?(?:#(.*))?',
    'brook': r'brook://([^@]+)@([^:]+):(\d+)(?:\?[^\s#]*)?(?:#(.*))?',
    'ip_port': r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?):(\d{2,5})\b',
    'domain_port': r'\b([a-zA-Z0-9][a-zA-Z0-9\-]{1,61}[a-zA-Z0-9]\.[a-zA-Z]{2,}):(\d{2,5})\b',
}

# ============================================================================
# USER AGENTS FOR MINING
# ============================================================================

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64; rv:89.0) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36',
    'Mozilla/5.0 (iPad; CPU OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 Edg/91.0.864.59',
]

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_MAX_BYTES = 10485760  # 10MB
LOG_BACKUP_COUNT = 5

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================

BANNED_KEYWORDS = ['<', '>', '"', "'", ';', '`', '\\', '/', 'script', 'drop', 'delete', 'exec']
MAX_INPUT_LENGTH = 1000
BAN_DURATION_HOURS = 24

# ============================================================================
# BOT STATUS MESSAGES
# ============================================================================

BOT_VERSION = "9.0.0 Ultimate"
BOT_NAME = "Advanced Proxy & VPN Miner Bot"
BOT_DESCRIPTION = "Advanced Telegram Bot for Proxy & VPN Configuration Mining and Distribution"

# ============================================================================
# PERFORMANCE TUNING
# ============================================================================

WORKER_THREADS = 4
ASYNC_TIMEOUT = 30
MAX_CONCURRENT_REQUESTS = 10
CACHE_TTL_SECONDS = 300
