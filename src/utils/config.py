"""Configuration constants and settings for the application."""

import os
from pathlib import Path

# Application metadata
APP_NAME = "EPUB Reader"
APP_VERSION = "0.1.0"
APP_AUTHOR = "Your Name"
ORGANIZATION_NAME = "EPUBReader"
ORGANIZATION_DOMAIN = "epubreader.local"

# Directories
HOME_DIR = Path.home()
APP_DATA_DIR = HOME_DIR / ".epub_reader"
CONFIG_DIR = APP_DATA_DIR / "config"
CACHE_DIR = APP_DATA_DIR / "cache"
LOG_DIR = APP_DATA_DIR / "logs"
DB_DIR = APP_DATA_DIR / "database"

# Ensure directories exist
for directory in [APP_DATA_DIR, CONFIG_DIR, CACHE_DIR, LOG_DIR, DB_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Database
DATABASE_PATH = DB_DIR / "settings.db"

# Logging
LOG_FILE = LOG_DIR / "epub_reader.log"
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# UI Settings
DEFAULT_WINDOW_WIDTH = 1200
DEFAULT_WINDOW_HEIGHT = 800
DEFAULT_SPLITTER_RATIO = [250, 950]  # TOC width : Content width

# Reading settings
THEMES = {
    "default": "Default",
    "day": "Day",
    "night": "Night",
    "eye_protection": "Eye Protection",
    "parchment": "Parchment"
}

READING_MODES = {
    "adaptive": "Adaptive",
    "single_page": "Single Page",
    "double_page": "Double Page"
}

FONTS = {
    "auto": "Auto",
    "simhei": "SimHei (黑体)",
    "simsun": "SimSun (宋体)",
    "youyuan": "YouYuan (幼圆)",
    "kaiti": "KaiTi (楷体)",
    "microsoft_yahei": "Microsoft YaHei (微软雅黑)"
}

# Font mapping for cross-platform support
FONT_MAPPINGS = {
    "simhei": ["SimHei", "STHeiti", "Arial", "sans-serif"],
    "simsun": ["SimSun", "STSong", "Serif", "serif"],
    "youyuan": ["YouYuan", "STYuanti", "Comic Sans MS", "cursive"],
    "kaiti": ["KaiTi", "STKaiti", "Times New Roman", "serif"],
    "microsoft_yahei": ["Microsoft YaHei", "PingFang SC", "Arial", "sans-serif"]
}

# Default settings
DEFAULT_THEME = "default"
DEFAULT_READING_MODE = "adaptive"
DEFAULT_FONT = "auto"
DEFAULT_ZOOM_LEVEL = 100  # Percentage
MIN_ZOOM_LEVEL = 50
MAX_ZOOM_LEVEL = 200
ZOOM_STEP = 10

# Content rendering
CONTENT_CACHE_SIZE = 10  # Number of chapters to cache
IMAGE_MAX_SIZE = (2000, 2000)  # Maximum image dimensions

# Search settings
SEARCH_HIGHLIGHT_COLOR = "#ffeb3b"
MAX_SEARCH_RESULTS = 1000

# File settings
SUPPORTED_EPUB_EXTENSIONS = [".epub"]
MAX_RECENT_FILES = 10

# Performance settings
LAZY_LOADING_ENABLED = True
ADJACENT_CHAPTERS_TO_PRELOAD = 2  # Load N chapters before and after current

# Validation
MAX_EPUB_SIZE_MB = 100  # Maximum EPUB file size in MB
