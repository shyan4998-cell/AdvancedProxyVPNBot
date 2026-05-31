"""
Advanced Proxy & VPN Miner Bot - Database Module
Version: 9.0.0 Ultimate
Complete SQLite3 implementation with Views, Triggers, and Indexes
"""

import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
from pathlib import Path
import threading
from contextlib import contextmanager

from config import (
    DATABASE_PATH, DB_TIMEOUT, DB_CHECK_SAME_THREAD,
    DB_JOURNAL_MODE, BACKUP_DIR, LOGS_DIR
)

logger = logging.getLogger(__name__)

class Database:
    """SQLite3 Database Manager with connection pooling and thread safety"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.lock = threading.RLock()
        self._init_database()
    
    def _get_connection(self):
        """Get database connection with optimizations"""
        conn = sqlite3.connect(self.db_path, timeout=DB_TIMEOUT, check_same_thread=DB_CHECK_SAME_THREAD)
        conn.row_factory = sqlite3.Row
        conn.execute(f'PRAGMA journal_mode={DB_JOURNAL_MODE}')
        conn.execute('PRAGMA synchronous=NORMAL')
        conn.execute('PRAGMA cache_size=-64000')
        conn.execute('PRAGMA temp_store=MEMORY')
        return conn
    
    @contextmanager
    def _transaction(self):
        """Context manager for database transactions"""
        conn = self._get_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database transaction error: {e}")
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """Initialize database schema with all tables, indexes, views, and triggers"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            try:
                # ============================================================
                # USERS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT UNIQUE,
                        first_name TEXT,
                        last_name TEXT,
                        language TEXT DEFAULT 'fa',
                        country TEXT DEFAULT 'Global',
                        topic TEXT DEFAULT 'both',
                        is_active INTEGER DEFAULT 1,
                        is_admin INTEGER DEFAULT 0,
                        is_banned INTEGER DEFAULT 0,
                        is_limited INTEGER DEFAULT 0,
                        limit_until TIMESTAMP,
                        total_received INTEGER DEFAULT 0,
                        preferences TEXT DEFAULT '{}',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_premium INTEGER DEFAULT 0,
                        premium_until TIMESTAMP,
                        donation_count INTEGER DEFAULT 0,
                        total_donated INTEGER DEFAULT 0
                    )
                ''')
                
                # ============================================================
                # CONFIGS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS configs (
                        config_id TEXT PRIMARY KEY,
                        config_type TEXT NOT NULL,
                        config_content TEXT NOT NULL,
                        host TEXT,
                        port INTEGER,
                        username TEXT,
                        password TEXT,
                        secret TEXT,
                        ping_ms INTEGER DEFAULT 0,
                        is_alive INTEGER DEFAULT 1,
                        source TEXT,
                        times_used INTEGER DEFAULT 0,
                        times_tested INTEGER DEFAULT 0,
                        first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_tested TIMESTAMP,
                        protocol_version TEXT,
                        encryption TEXT,
                        obfuscation TEXT,
                        country_origin TEXT
                    )
                ''')
                
                # ============================================================
                # MESSAGES TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        chat_id INTEGER NOT NULL,
                        telegram_message_id INTEGER,
                        config_id TEXT,
                        config_content TEXT,
                        config_type TEXT,
                        ping_ms INTEGER,
                        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_deleted INTEGER DEFAULT 0,
                        user_id INTEGER,
                        delivery_status TEXT DEFAULT 'pending',
                        FOREIGN KEY(config_id) REFERENCES configs(config_id),
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # MINING SOURCES TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS mining_sources (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        url TEXT UNIQUE NOT NULL,
                        type TEXT DEFAULT 'url',
                        is_active INTEGER DEFAULT 1,
                        last_mined TIMESTAMP,
                        success_count INTEGER DEFAULT 0,
                        fail_count INTEGER DEFAULT 0,
                        configs_found INTEGER DEFAULT 0,
                        average_response_time INTEGER DEFAULT 0,
                        last_error TEXT,
                        added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        priority INTEGER DEFAULT 5
                    )
                ''')
                
                # ============================================================
                # ANALYTICS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analytics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_type TEXT NOT NULL,
                        event_data TEXT,
                        user_id INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status TEXT DEFAULT 'success',
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # LOGS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        level TEXT NOT NULL,
                        message TEXT NOT NULL,
                        data TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        source TEXT
                    )
                ''')
                
                # ============================================================
                # BACKUPS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS backups (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        backup_path TEXT UNIQUE,
                        backup_size INTEGER,
                        backup_type TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        restoration_count INTEGER DEFAULT 0,
                        last_restored TIMESTAMP
                    )
                ''')
                
                # ============================================================
                # DONATIONS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS donations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        amount INTEGER NOT NULL,
                        gateway TEXT,
                        transaction_id TEXT UNIQUE,
                        status TEXT DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        verified_at TIMESTAMP,
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # PREMIUM SUBSCRIPTIONS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS premium_subscriptions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER UNIQUE NOT NULL,
                        plan_type TEXT,
                        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        expires_at TIMESTAMP NOT NULL,
                        renewal_enabled INTEGER DEFAULT 1,
                        total_paid INTEGER DEFAULT 0,
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # BROADCAST TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS broadcasts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender_id INTEGER NOT NULL,
                        content TEXT NOT NULL,
                        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        recipients_count INTEGER DEFAULT 0,
                        success_count INTEGER DEFAULT 0,
                        failed_count INTEGER DEFAULT 0,
                        FOREIGN KEY(sender_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # REPORTS TABLE
                # ============================================================
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS reports (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        report_type TEXT,
                        content TEXT NOT NULL,
                        status TEXT DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        resolved_at TIMESTAMP,
                        admin_notes TEXT,
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                
                # ============================================================
                # CREATE INDEXES
                # ============================================================
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_lang ON users(language)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_country ON users(country)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_topic ON users(topic)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_last_seen ON users(last_seen)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_premium ON users(is_premium)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_banned ON users(is_banned)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_configs_type ON configs(config_type)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_configs_alive ON configs(is_alive)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_configs_ping ON configs(ping_ms)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_configs_last_seen ON configs(last_seen)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_configs_source ON configs(source)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_sent ON messages(sent_at)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_deleted ON messages(is_deleted)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_config ON messages(config_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_user ON messages(user_id)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_type ON analytics(event_type)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_date ON analytics(created_at)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_user ON analytics(user_id)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_logs_level ON logs(level)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_logs_created ON logs(created_at)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_donations_user ON donations(user_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_donations_status ON donations(status)')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_reports_user ON reports(user_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_reports_status ON reports(status)')
                
                # ============================================================
                # CREATE VIEWS
                # ============================================================
                cursor.execute('''
                    CREATE VIEW IF NOT EXISTS v_daily_stats AS
                    SELECT 
                        DATE(sent_at) as date,
                        COUNT(*) as total_messages,
                        COUNT(DISTINCT chat_id) as active_users,
                        AVG(ping_ms) as avg_ping,
                        SUM(CASE WHEN is_deleted = 0 THEN 1 ELSE 0 END) as active_messages
                    FROM messages
                    GROUP BY DATE(sent_at)
                ''')
                
                cursor.execute('''
                    CREATE VIEW IF NOT EXISTS v_config_stats AS
                    SELECT 
                        config_type,
                        COUNT(*) as total_configs,
                        SUM(CASE WHEN is_alive = 1 THEN 1 ELSE 0 END) as alive_configs,
                        AVG(ping_ms) as avg_ping,
                        MIN(ping_ms) as min_ping,
                        MAX(ping_ms) as max_ping,
                        SUM(times_used) as total_used
                    FROM configs
                    GROUP BY config_type
                ''')
                
                cursor.execute('''
                    CREATE VIEW IF NOT EXISTS v_active_users AS
                    SELECT 
                        language,
                        country,
                        topic,
                        COUNT(*) as user_count,
                        SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as active_count,
                        SUM(CASE WHEN is_premium = 1 THEN 1 ELSE 0 END) as premium_count
                    FROM users
                    GROUP BY language, country, topic
                ''')
                
                cursor.execute('''
                    CREATE VIEW IF NOT EXISTS v_mining_stats AS
                    SELECT 
                        url,
                        type,
                        success_count,
                        fail_count,
                        CASE 
                            WHEN (success_count + fail_count) > 0 
                            THEN ROUND(100.0 * success_count / (success_count + fail_count), 2)
                            ELSE 0
                        END as success_rate,
                        configs_found,
                        average_response_time,
                        is_active
                    FROM mining_sources
                ''')
                
                # ============================================================
                # CREATE TRIGGERS
                # ============================================================
                cursor.execute('''
                    CREATE TRIGGER IF NOT EXISTS tr_update_user_last_seen
                    AFTER UPDATE ON users
                    FOR EACH ROW
                    BEGIN
                        UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE user_id = NEW.user_id;
                    END
                ''')
                
                cursor.execute('''
                    CREATE TRIGGER IF NOT EXISTS tr_update_config_last_seen
                    AFTER UPDATE ON configs
                    FOR EACH ROW
                    BEGIN
                        UPDATE configs SET last_seen = CURRENT_TIMESTAMP WHERE config_id = NEW.config_id;
                    END
                ''')
                
                cursor.execute('''
                    CREATE TRIGGER IF NOT EXISTS tr_prevent_duplicate_config
                    BEFORE INSERT ON configs
                    FOR EACH ROW
                    BEGIN
                        SELECT RAISE(IGNORE) WHERE EXISTS(
                            SELECT 1 FROM configs WHERE config_id = NEW.config_id
                        );
                    END
                ''')
                
                cursor.execute('''
                    CREATE TRIGGER IF NOT EXISTS tr_update_user_premium_status
                    AFTER UPDATE ON premium_subscriptions
                    FOR EACH ROW
                    BEGIN
                        UPDATE users SET is_premium = 1, premium_until = NEW.expires_at 
                        WHERE user_id = NEW.user_id AND NEW.expires_at > CURRENT_TIMESTAMP;
                    END
                ''')
                
                cursor.execute('''
                    CREATE TRIGGER IF NOT EXISTS tr_log_config_usage
                    AFTER UPDATE ON configs
                    FOR EACH ROW
                    BEGIN
                        INSERT INTO logs(level, message, source) 
                        VALUES('INFO', 'Config used: ' || NEW.config_id, 'configs_table');
                    END
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully with all tables, indexes, views, and triggers")
                
            except Exception as e:
                logger.error(f"Error initializing database: {e}")
                conn.rollback()
                raise
            finally:
                conn.close()
    
    # ====================================================================
    # USER OPERATIONS
    # ====================================================================
    
    def user_exists(self, user_id: int) -> bool:
        """Check if user exists"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
            result = cursor.fetchone() is not None
            conn.close()
            return result
    
    def add_user(self, user_id: int, username: str, first_name: str, last_name: str = "", language: str = "fa") -> bool:
        """Add new user to database"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO users (user_id, username, first_name, last_name, language)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (user_id, username or f"user_{user_id}", first_name or "User", last_name or "", language))
                    logger.info(f"User {user_id} added successfully")
                    return True
            except sqlite3.IntegrityError:
                logger.warning(f"User {user_id} already exists")
                return False
            except Exception as e:
                logger.error(f"Error adding user {user_id}: {e}")
                return False
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user information"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return dict(row)
            return None
    
    def update_user(self, user_id: int, **kwargs) -> bool:
        """Update user information"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    valid_fields = ['username', 'first_name', 'last_name', 'language', 'country', 'topic', 
                                   'is_active', 'is_admin', 'is_banned', 'is_limited', 'limit_until', 
                                   'total_received', 'preferences', 'is_premium', 'premium_until']
                    
                    updates = {k: v for k, v in kwargs.items() if k in valid_fields}
                    if not updates:
                        return False
                    
                    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
                    values = list(updates.values()) + [user_id]
                    
                    cursor.execute(f"UPDATE users SET {set_clause} WHERE user_id = ?", values)
                    return cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Error updating user {user_id}: {e}")
                return False
    
    def get_all_users(self, filters: Dict = None) -> List[Dict]:
        """Get all users with optional filters"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM users WHERE 1=1"
            params = []
            
            if filters:
                if 'is_active' in filters:
                    query += " AND is_active = ?"
                    params.append(filters['is_active'])
                if 'language' in filters:
                    query += " AND language = ?"
                    params.append(filters['language'])
                if 'country' in filters:
                    query += " AND country = ?"
                    params.append(filters['country'])
                if 'is_premium' in filters:
                    query += " AND is_premium = ?"
                    params.append(filters['is_premium'])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    def ban_user(self, user_id: int, reason: str = "") -> bool:
        """Ban a user"""
        return self.update_user(user_id, is_banned=1)
    
    def unban_user(self, user_id: int) -> bool:
        """Unban a user"""
        return self.update_user(user_id, is_banned=0)
    
    def make_admin(self, user_id: int) -> bool:
        """Make user an admin"""
        return self.update_user(user_id, is_admin=1)
    
    def remove_admin(self, user_id: int) -> bool:
        """Remove admin status"""
        return self.update_user(user_id, is_admin=0)
    
    # ====================================================================
    # CONFIG OPERATIONS
    # ====================================================================
    
    def config_exists(self, config_id: str) -> bool:
        """Check if config exists"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM configs WHERE config_id = ?", (config_id,))
            result = cursor.fetchone() is not None
            conn.close()
            return result
    
    def add_config(self, config_id: str, config_type: str, config_content: str, 
                   host: str = None, port: int = None, ping_ms: int = 0, source: str = None,
                   **kwargs) -> bool:
        """Add new configuration"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO configs 
                        (config_id, config_type, config_content, host, port, ping_ms, source, 
                         is_alive, first_seen, last_seen)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ''', (config_id, config_type, config_content, host, port, ping_ms, source, 1))
                    return True
            except sqlite3.IntegrityError:
                logger.warning(f"Config {config_id} already exists")
                return False
            except Exception as e:
                logger.error(f"Error adding config: {e}")
                return False
    
    def get_config(self, config_id: str) -> Optional[Dict]:
        """Get config by ID"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM configs WHERE config_id = ?", (config_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return dict(row)
            return None
    
    def get_configs_by_type(self, config_type: str, limit: int = 10, alive_only: bool = True) -> List[Dict]:
        """Get configs by type"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM configs WHERE config_type = ?"
            params = [config_type]
            
            if alive_only:
                query += " AND is_alive = 1"
            
            query += " ORDER BY ping_ms ASC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    def get_all_alive_configs(self, limit: int = None) -> List[Dict]:
        """Get all alive configurations"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM configs WHERE is_alive = 1 ORDER BY ping_ms ASC"
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    def update_config(self, config_id: str, **kwargs) -> bool:
        """Update config"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    valid_fields = ['ping_ms', 'is_alive', 'times_used', 'times_tested', 
                                   'last_tested', 'last_seen']
                    
                    updates = {k: v for k, v in kwargs.items() if k in valid_fields}
                    if not updates:
                        return False
                    
                    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
                    values = list(updates.values()) + [config_id]
                    
                    cursor.execute(f"UPDATE configs SET {set_clause} WHERE config_id = ?", values)
                    return cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Error updating config {config_id}: {e}")
                return False
    
    def delete_config(self, config_id: str) -> bool:
        """Delete config"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM configs WHERE config_id = ?", (config_id,))
                    return cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Error deleting config {config_id}: {e}")
                return False
    
    def mark_configs_dead(self, config_ids: List[str]) -> int:
        """Mark multiple configs as dead"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    placeholders = ','.join(['?' for _ in config_ids])
                    cursor.execute(f"UPDATE configs SET is_alive = 0 WHERE config_id IN ({placeholders})", config_ids)
                    return cursor.rowcount
            except Exception as e:
                logger.error(f"Error marking configs dead: {e}")
                return 0
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            stats = {}
            
            cursor.execute("SELECT COUNT(*) as count FROM users WHERE is_active = 1")
            stats['active_users'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM users WHERE is_premium = 1")
            stats['premium_users'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM configs WHERE is_alive = 1")
            stats['alive_configs'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM configs")
            stats['total_configs'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT AVG(ping_ms) as avg_ping FROM configs WHERE is_alive = 1")
            avg_ping = cursor.fetchone()['avg_ping']
            stats['avg_ping'] = avg_ping if avg_ping else 0
            
            cursor.execute("SELECT COUNT(*) as count FROM messages WHERE is_deleted = 0")
            stats['active_messages'] = cursor.fetchone()['count']
            
            cursor.execute("SELECT COUNT(*) as count FROM messages")
            stats['total_messages'] = cursor.fetchone()['count']
            
            conn.close()
            return stats
    
    # ====================================================================
    # MESSAGE OPERATIONS
    # ====================================================================
    
    def save_message(self, chat_id: int, telegram_message_id: int, config_id: str, 
                     config_content: str, config_type: str, ping_ms: int, user_id: int) -> bool:
        """Save message to database"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO messages 
                        (chat_id, telegram_message_id, config_id, config_content, config_type, ping_ms, user_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (chat_id, telegram_message_id, config_id, config_content, config_type, ping_ms, user_id))
                    return True
            except Exception as e:
                logger.error(f"Error saving message: {e}")
                return False
    
    def mark_message_deleted(self, message_id: int) -> bool:
        """Mark message as deleted"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE messages SET is_deleted = 1 WHERE id = ?", (message_id,))
                    return cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Error marking message deleted: {e}")
                return False
    
    def get_old_messages(self, hours: int = 24) -> List[Dict]:
        """Get messages older than specified hours"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cutoff_time = datetime.now() - timedelta(hours=hours)
            cursor.execute('''
                SELECT * FROM messages 
                WHERE is_deleted = 0 AND sent_at < ?
                ORDER BY sent_at ASC
            ''', (cutoff_time,))
            
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    # ====================================================================
    # MINING SOURCES OPERATIONS
    # ====================================================================
    
    def add_mining_source(self, url: str, source_type: str = 'url') -> bool:
        """Add mining source"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO mining_sources (url, type, is_active)
                        VALUES (?, ?, 1)
                    ''', (url, source_type))
                    return True
            except sqlite3.IntegrityError:
                logger.warning(f"Source {url} already exists")
                return False
            except Exception as e:
                logger.error(f"Error adding mining source: {e}")
                return False
    
    def get_mining_sources(self, active_only: bool = True) -> List[Dict]:
        """Get mining sources"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM mining_sources"
            if active_only:
                query += " WHERE is_active = 1"
            query += " ORDER BY priority DESC"
            
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    def update_mining_source(self, source_id: int, **kwargs) -> bool:
        """Update mining source"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    valid_fields = ['is_active', 'success_count', 'fail_count', 'configs_found',
                                   'average_response_time', 'last_error', 'last_mined', 'priority']
                    
                    updates = {k: v for k, v in kwargs.items() if k in valid_fields}
                    if not updates:
                        return False
                    
                    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
                    values = list(updates.values()) + [source_id]
                    
                    cursor.execute(f"UPDATE mining_sources SET {set_clause} WHERE id = ?", values)
                    return cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Error updating mining source: {e}")
                return False
    
    # ====================================================================
    # ANALYTICS OPERATIONS
    # ====================================================================
    
    def log_event(self, event_type: str, event_data: str = None, user_id: int = None, status: str = 'success') -> bool:
        """Log analytics event"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO analytics (event_type, event_data, user_id, status)
                        VALUES (?, ?, ?, ?)
                    ''', (event_type, event_data, user_id, status))
                    return True
            except Exception as e:
                logger.error(f"Error logging event: {e}")
                return False
    
    def log_message(self, level: str, message: str, data: str = None, source: str = None) -> bool:
        """Log message"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO logs (level, message, data, source)
                        VALUES (?, ?, ?, ?)
                    ''', (level, message, data, source))
                    return True
            except Exception as e:
                logger.error(f"Error logging message: {e}")
                return False
    
    def get_logs(self, limit: int = 50, level: str = None) -> List[Dict]:
        """Get logs"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM logs WHERE 1=1"
            params = []
            
            if level:
                query += " AND level = ?"
                params.append(level)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    # ====================================================================
    # DONATION OPERATIONS
    # ====================================================================
    
    def add_donation(self, user_id: int, amount: int, gateway: str = 'zarinpal', 
                     transaction_id: str = None) -> bool:
        """Add donation"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO donations (user_id, amount, gateway, transaction_id, status)
                        VALUES (?, ?, ?, ?, 'pending')
                    ''', (user_id, amount, gateway, transaction_id))
                    return True
            except Exception as e:
                logger.error(f"Error adding donation: {e}")
                return False
    
    def verify_donation(self, transaction_id: str) -> bool:
        """Verify donation"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE donations 
                        SET status = 'verified', verified_at = CURRENT_TIMESTAMP
                        WHERE transaction_id = ?
                    ''', (transaction_id,))
                    
                    if cursor.rowcount > 0:
                        cursor.execute('''
                            SELECT user_id, amount FROM donations WHERE transaction_id = ?
                        ''', (transaction_id,))
                        result = cursor.fetchone()
                        if result:
                            user_id, amount = result['user_id'], result['amount']
                            cursor.execute('''
                                UPDATE users 
                                SET total_donated = total_donated + ?, donation_count = donation_count + 1
                                WHERE user_id = ?
                            ''', (amount, user_id))
                            return True
            except Exception as e:
                logger.error(f"Error verifying donation: {e}")
            return False
    
    def get_donations(self, user_id: int = None, status: str = None) -> List[Dict]:
        """Get donations"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM donations WHERE 1=1"
            params = []
            
            if user_id:
                query += " AND user_id = ?"
                params.append(user_id)
            if status:
                query += " AND status = ?"
                params.append(status)
            
            query += " ORDER BY created_at DESC"
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
    
    # ====================================================================
    # PREMIUM OPERATIONS
    # ====================================================================
    
    def add_premium_subscription(self, user_id: int, plan_type: str, expires_at: datetime) -> bool:
        """Add premium subscription"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO premium_subscriptions 
                        (user_id, plan_type, expires_at, renewal_enabled)
                        VALUES (?, ?, ?, 1)
                    ''', (user_id, plan_type, expires_at))
                    
                    cursor.execute('''
                        UPDATE users SET is_premium = 1, premium_until = ?
                        WHERE user_id = ?
                    ''', (expires_at, user_id))
                    
                    return True
            except Exception as e:
                logger.error(f"Error adding premium subscription: {e}")
                return False
    
    def get_premium_subscription(self, user_id: int) -> Optional[Dict]:
        """Get premium subscription"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM premium_subscriptions WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return dict(row)
            return None
    
    # ====================================================================
    # BACKUP OPERATIONS
    # ====================================================================
    
    def add_backup(self, backup_path: str, backup_size: int, backup_type: str = 'full') -> bool:
        """Add backup record"""
        with self.lock:
            try:
                with self._transaction() as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO backups (backup_path, backup_size, backup_type)
                        VALUES (?, ?, ?)
                    ''', (backup_path, backup_size, backup_type))
                    return True
            except Exception as e:
                logger.error(f"Error adding backup: {e}")
                return False
    
    def get_backups(self) -> List[Dict]:
        """Get all backups"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM backups ORDER BY created_at DESC")
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]

# Global database instance
db = Database()
