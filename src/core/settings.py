"""User settings and preferences management."""

import sqlite3
import json
from typing import Any, Optional, Dict
from pathlib import Path
from datetime import datetime

from utils.logger import get_logger
from utils.config import (
    DATABASE_PATH, DEFAULT_THEME, DEFAULT_READING_MODE,
    DEFAULT_FONT, DEFAULT_ZOOM_LEVEL, DEFAULT_WINDOW_WIDTH,
    DEFAULT_WINDOW_HEIGHT
)

logger = get_logger(__name__)


class SettingsManager:
    """Manages application settings and user preferences."""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        """
        Initialize settings manager.
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
        self._conn: Optional[sqlite3.Connection] = None
        self._initialize_database()
        self._cache: Dict[str, Any] = {}
        self._load_cache()
    
    def _initialize_database(self):
        """Create database tables if they don't exist."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Reading history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reading_history (
                    book_path TEXT PRIMARY KEY,
                    chapter_index INTEGER NOT NULL,
                    page INTEGER NOT NULL,
                    scroll_position REAL DEFAULT 0,
                    last_read TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Bookmarks table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookmarks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_path TEXT NOT NULL,
                    chapter_index INTEGER NOT NULL,
                    page INTEGER NOT NULL,
                    title TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Annotations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS annotations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_path TEXT NOT NULL,
                    chapter_index INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    note TEXT,
                    position TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Recent files table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS recent_files (
                    book_path TEXT PRIMARY KEY,
                    title TEXT,
                    author TEXT,
                    last_opened TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            conn.close()
            
            logger.info(f"Database initialized: {self.db_path}")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
    
    def _load_cache(self):
        """Load settings into cache."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT key, value FROM settings")
            for key, value in cursor.fetchall():
                try:
                    self._cache[key] = json.loads(value)
                except json.JSONDecodeError:
                    self._cache[key] = value
            
            conn.close()
            logger.debug(f"Loaded {len(self._cache)} settings into cache")
            
        except Exception as e:
            logger.error(f"Failed to load settings cache: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value.
        
        Args:
            key: Setting key
            default: Default value if key not found
            
        Returns:
            Setting value or default
        """
        return self._cache.get(key, default)
    
    def set(self, key: str, value: Any):
        """
        Set a setting value.
        
        Args:
            key: Setting key
            value: Setting value
        """
        try:
            # Update cache
            self._cache[key] = value
            
            # Update database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Serialize value to JSON
            json_value = json.dumps(value)
            
            cursor.execute("""
                INSERT OR REPLACE INTO settings (key, value, updated_at)
                VALUES (?, ?, ?)
            """, (key, json_value, datetime.now()))
            
            conn.commit()
            conn.close()
            
            logger.debug(f"Set setting: {key} = {value}")
            
        except Exception as e:
            logger.error(f"Failed to set setting {key}: {e}")
    
    def load_settings(self):
        """Load all settings (refresh cache)."""
        self._load_cache()
    
    def save_settings(self):
        """Save settings (cache is already saved on set)."""
        pass  # Settings are saved immediately on set()
    
    # Convenience methods for common settings
    
    def get_theme(self) -> str:
        """Get current theme."""
        return self.get('theme', DEFAULT_THEME)
    
    def set_theme(self, theme: str):
        """Set current theme."""
        self.set('theme', theme)
    
    def get_font(self) -> str:
        """Get current font."""
        return self.get('font', DEFAULT_FONT)
    
    def set_font(self, font: str):
        """Set current font."""
        self.set('font', font)
    
    def get_reading_mode(self) -> str:
        """Get current reading mode."""
        return self.get('reading_mode', DEFAULT_READING_MODE)
    
    def set_reading_mode(self, mode: str):
        """Set current reading mode."""
        self.set('reading_mode', mode)
    
    def get_zoom_level(self) -> int:
        """Get current zoom level."""
        return self.get('zoom_level', DEFAULT_ZOOM_LEVEL)
    
    def set_zoom_level(self, zoom: int):
        """Set current zoom level."""
        self.set('zoom_level', zoom)
    
    def get_window_geometry(self) -> Dict[str, int]:
        """Get window geometry."""
        return self.get('window_geometry', {
            'width': DEFAULT_WINDOW_WIDTH,
            'height': DEFAULT_WINDOW_HEIGHT,
            'x': 100,
            'y': 100
        })
    
    def set_window_geometry(self, geometry: Dict[str, int]):
        """Set window geometry."""
        self.set('window_geometry', geometry)


class ReadingHistory:
    """Manages reading history and positions."""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        """
        Initialize reading history manager.
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
    
    def save_position(self, book_path: str, chapter: int, 
                     page: int, scroll: float = 0):
        """
        Save reading position for a book.
        
        Args:
            book_path: Path to book file
            chapter: Current chapter index
            page: Current page number
            scroll: Scroll position (0-1)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO reading_history 
                (book_path, chapter_index, page, scroll_position, last_read)
                VALUES (?, ?, ?, ?, ?)
            """, (book_path, chapter, page, scroll, datetime.now()))
            
            conn.commit()
            conn.close()
            
            logger.debug(f"Saved position for {book_path}: ch{chapter} p{page}")
            
        except Exception as e:
            logger.error(f"Failed to save reading position: {e}")
    
    def load_position(self, book_path: str) -> Optional[Dict[str, Any]]:
        """
        Load saved reading position for a book.
        
        Args:
            book_path: Path to book file
            
        Returns:
            Dictionary with position info or None
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT chapter_index, page, scroll_position, last_read
                FROM reading_history
                WHERE book_path = ?
            """, (book_path,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'chapter_index': row[0],
                    'page': row[1],
                    'scroll_position': row[2],
                    'last_read': row[3]
                }
            
        except Exception as e:
            logger.error(f"Failed to load reading position: {e}")
        
        return None
    
    def add_recent_file(self, book_path: str, title: str, author: str):
        """
        Add book to recent files list.
        
        Args:
            book_path: Path to book file
            title: Book title
            author: Book author
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO recent_files 
                (book_path, title, author, last_opened)
                VALUES (?, ?, ?, ?)
            """, (book_path, title, author, datetime.now()))
            
            conn.commit()
            conn.close()
            
            logger.debug(f"Added recent file: {title}")
            
        except Exception as e:
            logger.error(f"Failed to add recent file: {e}")
    
    def get_recent_files(self, limit: int = 10) -> list:
        """
        Get list of recently opened files.
        
        Args:
            limit: Maximum number of files to return
            
        Returns:
            List of dictionaries with file information
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT book_path, title, author, last_opened
                FROM recent_files
                ORDER BY last_opened DESC
                LIMIT ?
            """, (limit,))
            
            files = []
            for row in cursor.fetchall():
                files.append({
                    'book_path': row[0],
                    'title': row[1],
                    'author': row[2],
                    'last_opened': row[3]
                })
            
            conn.close()
            return files
            
        except Exception as e:
            logger.error(f"Failed to get recent files: {e}")
            return []
