"""
Advanced Proxy & VPN Miner Bot - Archive Manager Module
Version: 9.0.0 Ultimate
Managing archive files for configs and proxies
"""

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

from config import PROXIES_ARCHIVE_DIR, VPN_ARCHIVE_DIR

logger = logging.getLogger(__name__)

class ArchiveManager:
    """Manage config and proxy archives"""
    
    def __init__(self):
        Path(PROXIES_ARCHIVE_DIR).mkdir(parents=True, exist_ok=True)
        Path(VPN_ARCHIVE_DIR).mkdir(parents=True, exist_ok=True)
    
    def add_proxy(self, proxy_type: str, content: str) -> bool:
        """Add proxy to archive"""
        return self._add_to_archive(PROXIES_ARCHIVE_DIR, proxy_type, content)
    
    def add_vpn(self, config_type: str, content: str) -> bool:
        """Add VPN config to archive"""
        return self._add_to_archive(VPN_ARCHIVE_DIR, config_type, content)
    
    def _add_to_archive(self, directory: str, file_type: str, content: str) -> bool:
        """Add content to archive file"""
        try:
            file_path = os.path.join(directory, f"{file_type}.txt")
            
            # Check for duplicates
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    existing_content = f.read()
                    if content in existing_content:
                        return False
            
            # Append to file
            with open(file_path, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] {content}\n")
            
            logger.info(f"Added to {directory}/{file_type}.txt")
            return True
        except Exception as e:
            logger.error(f"Error adding to archive: {e}")
            return False
    
    def get_proxy_file_path(self, proxy_type: str) -> str:
        """Get proxy file path"""
        return os.path.join(PROXIES_ARCHIVE_DIR, f"{proxy_type}.txt")
    
    def get_vpn_file_path(self, config_type: str) -> str:
        """Get VPN file path"""
        return os.path.join(VPN_ARCHIVE_DIR, f"{config_type}.txt")
    
    def get_proxy_count(self, proxy_type: str) -> int:
        """Get count of proxies in file"""
        file_path = self.get_proxy_file_path(proxy_type)
        if not os.path.exists(file_path):
            return 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return len([line for line in f if line.strip()])
        except:
            return 0
    
    def get_vpn_count(self, config_type: str) -> int:
        """Get count of VPN configs in file"""
        file_path = self.get_vpn_file_path(config_type)
        if not os.path.exists(file_path):
            return 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return len([line for line in f if line.strip()])
        except:
            return 0
    
    def get_archive_stats(self) -> Dict:
        """Get archive statistics"""
        stats = {
            'proxies': {},
            'vpns': {},
            'total_proxy_count': 0,
            'total_vpn_count': 0
        }
        
        # Count proxies
        for file_name in os.listdir(PROXIES_ARCHIVE_DIR):
            if file_name.endswith('.txt'):
                proxy_type = file_name[:-4]
                count = self.get_proxy_count(proxy_type)
                stats['proxies'][proxy_type] = count
                stats['total_proxy_count'] += count
        
        # Count VPNs
        for file_name in os.listdir(VPN_ARCHIVE_DIR):
            if file_name.endswith('.txt'):
                config_type = file_name[:-4]
                count = self.get_vpn_count(config_type)
                stats['vpns'][config_type] = count
                stats['total_vpn_count'] += count
        
        return stats
    
    def clear_archive(self, archive_type: str = 'all') -> bool:
        """Clear archive files"""
        try:
            if archive_type in ['proxies', 'all']:
                for file_name in os.listdir(PROXIES_ARCHIVE_DIR):
                    if file_name.endswith('.txt'):
                        os.remove(os.path.join(PROXIES_ARCHIVE_DIR, file_name))
            
            if archive_type in ['vpns', 'all']:
                for file_name in os.listdir(VPN_ARCHIVE_DIR):
                    if file_name.endswith('.txt'):
                        os.remove(os.path.join(VPN_ARCHIVE_DIR, file_name))
            
            logger.info(f"Archive cleared: {archive_type}")
            return True
        except Exception as e:
            logger.error(f"Error clearing archive: {e}")
            return False

# Global instance
archive_manager = ArchiveManager()
