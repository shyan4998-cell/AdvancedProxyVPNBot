"""
Advanced Proxy & VPN Miner Bot - Mining Engine Module
Version: 9.0.0 Ultimate
Complete extraction and parsing logic
"""

import asyncio
import aiohttp
import re
import hashlib
import logging
import random
import base64
import json
from typing import List, Dict, Set, Tuple, Optional
from datetime import datetime
from urllib.parse import urlparse
import time

from config import (
    MINING_SOURCES, TELEGRAM_SOURCES, MINING_TIMEOUT, MAX_RETRIES,
    RETRY_BACKOFF_FACTOR, USER_AGENTS, REGEX_PATTERNS, PROXIES_ARCHIVE_DIR,
    VPN_ARCHIVE_DIR
)
from database import db

logger = logging.getLogger(__name__)

class MiningEngine:
    """Complete mining engine for extracting proxies and VPN configs"""
    
    def __init__(self):
        self.extracted_configs: Set[str] = set()
        self.session = None
        self.lock = asyncio.Lock()
    
    async def init_session(self):
        """Initialize aiohttp session"""
        if not self.session:
            timeout = aiohttp.ClientTimeout(total=MINING_TIMEOUT)
            connector = aiohttp.TCPConnector(limit_per_host=5, limit=100)
            self.session = aiohttp.ClientSession(
                timeout=timeout,
                connector=connector
            )
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def _get_random_user_agent(self) -> str:
        """Get random user agent"""
        return random.choice(USER_AGENTS)
    
    async def _fetch_url_with_retry(self, url: str) -> Optional[str]:
        """Fetch URL with exponential backoff retry"""
        await self.init_session()
        
        for attempt in range(MAX_RETRIES):
            try:
                headers = {'User-Agent': self._get_random_user_agent()}
                async with self.session.get(url, headers=headers, ssl=False, timeout=aiohttp.ClientTimeout(total=MINING_TIMEOUT)) as response:
                    if response.status == 200:
                        return await response.text()
                    elif response.status == 403 or response.status == 429:
                        await asyncio.sleep(2 ** attempt)
                    else:
                        logger.warning(f"Status {response.status} for {url}")
            except asyncio.TimeoutError:
                logger.warning(f"Timeout on attempt {attempt + 1} for {url}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_BACKOFF_FACTOR ** attempt)
            except Exception as e:
                logger.warning(f"Error fetching {url} (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_BACKOFF_FACTOR ** attempt)
        
        return None
    
    def _extract_mtproto(self, text: str) -> List[Dict]:
        """Extract MTProto configs"""
        configs = []
        pattern = REGEX_PATTERNS['mtproto']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                host = match.group(1)
                port = int(match.group(2))
                secret = match.group(3)
                
                config = f"tg://proxy?server={host}&port={port}&secret={secret}"
                config_id = hashlib.md5(config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'mtproto',
                    'config_content': config,
                    'host': host,
                    'port': port,
                    'secret': secret
                })
            except Exception as e:
                logger.debug(f"Error parsing MTProto: {e}")
        
        return configs
    
    def _extract_vless(self, text: str) -> List[Dict]:
        """Extract VLESS configs"""
        configs = []
        pattern = REGEX_PATTERNS['vless']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                user_id = match.group(1)
                host = match.group(2)
                port = int(match.group(3))
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'vless',
                    'config_content': full_config,
                    'host': host,
                    'port': port,
                    'username': user_id
                })
            except Exception as e:
                logger.debug(f"Error parsing VLESS: {e}")
        
        return configs
    
    def _extract_vmess(self, text: str) -> List[Dict]:
        """Extract VMESS configs"""
        configs = []
        pattern = REGEX_PATTERNS['vmess']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                config_str = match.group(0)
                payload_b64 = match.group(1)
                
                try:
                    decoded = base64.b64decode(payload_b64)
                    config_json = json.loads(decoded)
                    
                    config_id = hashlib.md5(config_str.encode()).hexdigest()[:16]
                    
                    configs.append({
                        'config_id': config_id,
                        'config_type': 'vmess',
                        'config_content': config_str,
                        'host': config_json.get('add', ''),
                        'port': config_json.get('port', 0),
                        'username': config_json.get('id', '')
                    })
                except:
                    pass
            except Exception as e:
                logger.debug(f"Error parsing VMESS: {e}")
        
        return configs
    
    def _extract_trojan(self, text: str) -> List[Dict]:
        """Extract Trojan configs"""
        configs = []
        pattern = REGEX_PATTERNS['trojan']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                password = match.group(1)
                host = match.group(2)
                port = int(match.group(3))
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'trojan',
                    'config_content': full_config,
                    'host': host,
                    'port': port,
                    'password': password
                })
            except Exception as e:
                logger.debug(f"Error parsing Trojan: {e}")
        
        return configs
    
    def _extract_shadowsocks(self, text: str) -> List[Dict]:
        """Extract Shadowsocks configs"""
        configs = []
        pattern = REGEX_PATTERNS['shadowsocks']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                
                try:
                    payload_b64 = match.group(1)
                    decoded = base64.b64decode(payload_b64)
                    decoded_str = decoded.decode('utf-8')
                    
                    if '@' in decoded_str:
                        method_pass, addr = decoded_str.rsplit('@', 1)
                        method, password = method_pass.split(':', 1)
                        
                        if ':' in addr:
                            host, port = addr.rsplit(':', 1)
                            port = int(port)
                            
                            config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                            
                            configs.append({
                                'config_id': config_id,
                                'config_type': 'shadowsocks',
                                'config_content': full_config,
                                'host': host,
                                'port': port,
                                'password': password,
                                'encryption': method
                            })
                except:
                    pass
            except Exception as e:
                logger.debug(f"Error parsing Shadowsocks: {e}")
        
        return configs
    
    def _extract_socks4_socks5(self, text: str) -> List[Dict]:
        """Extract SOCKS4/5 proxies"""
        configs = []
        
        for protocol in ['socks4', 'socks5']:
            pattern = REGEX_PATTERNS[protocol]
            matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
            
            for match in matches:
                try:
                    full_config = match.group(0)
                    
                    if protocol == 'socks4':
                        username = match.group(1)
                        port = int(match.group(2))
                        host = match.group(3)
                    else:
                        username = match.group(1)
                        password = match.group(2)
                        host = match.group(3)
                        port = int(match.group(4))
                    
                    config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                    
                    config_data = {
                        'config_id': config_id,
                        'config_type': protocol,
                        'config_content': full_config,
                        'host': host,
                        'port': port,
                        'username': username
                    }
                    
                    if protocol == 'socks5' and 'password' in locals():
                        config_data['password'] = password
                    
                    configs.append(config_data)
                except Exception as e:
                    logger.debug(f"Error parsing {protocol}: {e}")
        
        return configs
    
    def _extract_http_https(self, text: str) -> List[Dict]:
        """Extract HTTP/HTTPS proxies"""
        configs = []
        
        for protocol in ['http_proxy', 'https_proxy']:
            pattern = REGEX_PATTERNS[protocol]
            matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
            
            for match in matches:
                try:
                    full_config = match.group(0)
                    username = match.group(1)
                    password = match.group(2)
                    host = match.group(3)
                    port = int(match.group(4))
                    
                    config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                    proto_type = 'https' if 'https' in protocol else 'http'
                    
                    configs.append({
                        'config_id': config_id,
                        'config_type': proto_type,
                        'config_content': full_config,
                        'host': host,
                        'port': port,
                        'username': username,
                        'password': password
                    })
                except Exception as e:
                    logger.debug(f"Error parsing {protocol}: {e}")
        
        return configs
    
    def _extract_wireguard(self, text: str) -> List[Dict]:
        """Extract WireGuard configs"""
        configs = []
        pattern = REGEX_PATTERNS['wireguard']
        matches = re.finditer(pattern, text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                endpoint_match = re.search(r'Endpoint\s*=\s*([\d.]+):(\d+)', full_config)
                if endpoint_match:
                    host = endpoint_match.group(1)
                    port = int(endpoint_match.group(2))
                else:
                    host = '0.0.0.0'
                    port = 51820
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'wireguard',
                    'config_content': full_config,
                    'host': host,
                    'port': port
                })
            except Exception as e:
                logger.debug(f"Error parsing WireGuard: {e}")
        
        return configs
    
    def _extract_openvpn(self, text: str) -> List[Dict]:
        """Extract OpenVPN configs"""
        configs = []
        
        openvpn_blocks = re.findall(r'<openvpn>([\s\S]*?)</openvpn>', text, re.MULTILINE | re.IGNORECASE)
        
        for block in openvpn_blocks:
            try:
                config_id = hashlib.md5(block.encode()).hexdigest()[:16]
                
                remote_match = re.search(r'remote\s+([\d.a-zA-Z.-]+)\s+(\d+)', block)
                if remote_match:
                    host = remote_match.group(1)
                    port = int(remote_match.group(2))
                else:
                    host = '0.0.0.0'
                    port = 1194
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'openvpn',
                    'config_content': f'<openvpn>{block}</openvpn>',
                    'host': host,
                    'port': port
                })
            except Exception as e:
                logger.debug(f"Error parsing OpenVPN: {e}")
        
        return configs
    
    def _extract_hysteria2(self, text: str) -> List[Dict]:
        """Extract Hysteria2 configs"""
        configs = []
        pattern = REGEX_PATTERNS['hysteria2']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                password = match.group(1)
                host = match.group(2)
                port = int(match.group(3))
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'hysteria2',
                    'config_content': full_config,
                    'host': host,
                    'port': port,
                    'password': password
                })
            except Exception as e:
                logger.debug(f"Error parsing Hysteria2: {e}")
        
        return configs
    
    def _extract_tuic(self, text: str) -> List[Dict]:
        """Extract TUIC configs"""
        configs = []
        pattern = REGEX_PATTERNS['tuic']
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                full_config = match.group(0)
                password = match.group(1)
                host = match.group(2)
                port = int(match.group(3))
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'tuic',
                    'config_content': full_config,
                    'host': host,
                    'port': port,
                    'password': password
                })
            except Exception as e:
                logger.debug(f"Error parsing TUIC: {e}")
        
        return configs
    
    def _extract_ip_port_simple(self, text: str) -> List[Dict]:
        """Extract simple IP:PORT proxies"""
        configs = []
        pattern = REGEX_PATTERNS['ip_port']
        matches = re.finditer(pattern, text, re.MULTILINE)
        
        seen = set()
        for match in matches:
            try:
                full_config = match.group(0)
                if full_config in seen:
                    continue
                seen.add(full_config)
                
                parts = full_config.rsplit(':', 1)
                host = parts[0]
                port = int(parts[1])
                
                config_id = hashlib.md5(full_config.encode()).hexdigest()[:16]
                
                configs.append({
                    'config_id': config_id,
                    'config_type': 'http',
                    'config_content': full_config,
                    'host': host,
                    'port': port
                })
            except Exception as e:
                logger.debug(f"Error parsing IP:PORT: {e}")
        
        return configs
    
    def extract_from_text(self, text: str, source: str = 'unknown') -> List[Dict]:
        """Extract all config types from text"""
        if not text:
            return []
        
        all_configs = []
        
        all_configs.extend(self._extract_mtproto(text))
        all_configs.extend(self._extract_vless(text))
        all_configs.extend(self._extract_vmess(text))
        all_configs.extend(self._extract_trojan(text))
        all_configs.extend(self._extract_shadowsocks(text))
        all_configs.extend(self._extract_socks4_socks5(text))
        all_configs.extend(self._extract_http_https(text))
        all_configs.extend(self._extract_wireguard(text))
        all_configs.extend(self._extract_openvpn(text))
        all_configs.extend(self._extract_hysteria2(text))
        all_configs.extend(self._extract_tuic(text))
        all_configs.extend(self._extract_ip_port_simple(text))
        
        unique_configs = []
        seen_ids = set()
        
        for config in all_configs:
            config_id = config['config_id']
            if config_id not in seen_ids and config_id not in self.extracted_configs:
                unique_configs.append(config)
                seen_ids.add(config_id)
                self.extracted_configs.add(config_id)
        
        return unique_configs
    
    async def mine_from_sources(self, limit: int = None) -> List[Dict]:
        """Mine configs from all sources"""
        all_configs = []
        tasks = []
        
        sources = db.get_mining_sources(active_only=True)
        
        for source in sources:
            tasks.append(self._mine_single_source(source))
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in results:
                if isinstance(result, list):
                    all_configs.extend(result)
        
        if limit:
            all_configs = all_configs[:limit]
        
        return all_configs
    
    async def _mine_single_source(self, source: Dict) -> List[Dict]:
        """Mine from single source"""
        try:
            content = await self._fetch_url_with_retry(source['url'])
            if not content:
                db.update_mining_source(source['id'], fail_count=source['fail_count'] + 1)
                return []
            
            configs = self.extract_from_text(content, source=source['url'])
            
            db.update_mining_source(
                source['id'],
                success_count=source['success_count'] + 1,
                configs_found=source['configs_found'] + len(configs),
                last_mined=datetime.now()
            )
            
            return configs
        except Exception as e:
            logger.error(f"Error mining from {source['url']}: {e}")
            db.update_mining_source(source['id'], fail_count=source['fail_count'] + 1, last_error=str(e))
            return []
    
    async def save_configs(self, configs: List[Dict]) -> int:
        """Save configs to database"""
        count = 0
        for config in configs:
            try:
                if db.add_config(
                    config_id=config['config_id'],
                    config_type=config['config_type'],
                    config_content=config['config_content'],
                    host=config.get('host'),
                    port=config.get('port'),
                    source='miner'
                ):
                    count += 1
            except Exception as e:
                logger.debug(f"Error saving config: {e}")
        
        return count

# Global mining engine instance
mining_engine = MiningEngine()
