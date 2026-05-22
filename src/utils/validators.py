"""Input validation utilities."""

from pathlib import Path
from typing import Optional
import re

from .logger import get_logger
from .config import SUPPORTED_EPUB_EXTENSIONS, MAX_EPUB_SIZE_MB

logger = get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_epub_file(file_path: Path) -> bool:
    """
    Validate that a file is a valid EPUB file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if file is valid
        
    Raises:
        ValidationError: If file is invalid
    """
    # Check if file exists
    if not file_path.exists():
        raise ValidationError(f"File does not exist: {file_path}")
    
    # Check if it's a file
    if not file_path.is_file():
        raise ValidationError(f"Path is not a file: {file_path}")
    
    # Check file extension
    if file_path.suffix.lower() not in SUPPORTED_EPUB_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file type: {file_path.suffix}. "
            f"Supported types: {', '.join(SUPPORTED_EPUB_EXTENSIONS)}"
        )
    
    # Check file size
    size_mb = file_path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_EPUB_SIZE_MB:
        raise ValidationError(
            f"File too large: {size_mb:.1f} MB. "
            f"Maximum size: {MAX_EPUB_SIZE_MB} MB"
        )
    
    # Check if file is readable
    try:
        with open(file_path, 'rb') as f:
            # Read first few bytes to verify it's a ZIP file (EPUB is ZIP-based)
            header = f.read(4)
            if header[:2] != b'PK':  # ZIP file signature
                raise ValidationError(f"File is not a valid EPUB (invalid ZIP signature)")
    except PermissionError:
        raise ValidationError(f"Permission denied: Cannot read file {file_path}")
    except Exception as e:
        raise ValidationError(f"Failed to read file: {e}")
    
    return True


def validate_zoom_level(zoom: int) -> bool:
    """
    Validate zoom level is within acceptable range.
    
    Args:
        zoom: Zoom level percentage
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If zoom level is invalid
    """
    from .config import MIN_ZOOM_LEVEL, MAX_ZOOM_LEVEL
    
    if not isinstance(zoom, int):
        raise ValidationError(f"Zoom level must be an integer, got {type(zoom)}")
    
    if zoom < MIN_ZOOM_LEVEL or zoom > MAX_ZOOM_LEVEL:
        raise ValidationError(
            f"Zoom level must be between {MIN_ZOOM_LEVEL}% and {MAX_ZOOM_LEVEL}%, got {zoom}%"
        )
    
    return True


def validate_theme(theme: str) -> bool:
    """
    Validate theme name.
    
    Args:
        theme: Theme name
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If theme is invalid
    """
    from .config import THEMES
    
    if theme not in THEMES:
        raise ValidationError(
            f"Invalid theme: {theme}. "
            f"Valid themes: {', '.join(THEMES.keys())}"
        )
    
    return True


def validate_reading_mode(mode: str) -> bool:
    """
    Validate reading mode.
    
    Args:
        mode: Reading mode
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If mode is invalid
    """
    from .config import READING_MODES
    
    if mode not in READING_MODES:
        raise ValidationError(
            f"Invalid reading mode: {mode}. "
            f"Valid modes: {', '.join(READING_MODES.keys())}"
        )
    
    return True


def validate_font(font: str) -> bool:
    """
    Validate font name.
    
    Args:
        font: Font name
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If font is invalid
    """
    from .config import FONTS
    
    if font not in FONTS:
        raise ValidationError(
            f"Invalid font: {font}. "
            f"Valid fonts: {', '.join(FONTS.keys())}"
        )
    
    return True


def sanitize_html(html: str) -> str:
    """
    Sanitize HTML content to prevent XSS and other security issues.
    
    Args:
        html: HTML content to sanitize
        
    Returns:
        Sanitized HTML
    """
    # This is a basic implementation
    # In production, consider using a library like bleach
    
    # Remove script tags
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove event handlers
    html = re.sub(r'\s*on\w+\s*=\s*["\'][^"\']*["\']', '', html, flags=re.IGNORECASE)
    html = re.sub(r'\s*on\w+\s*=\s*[^\s>]*', '', html, flags=re.IGNORECASE)
    
    # Remove javascript: URLs
    html = re.sub(r'javascript:', '', html, flags=re.IGNORECASE)
    
    return html


def validate_page_number(page: int, total_pages: int) -> bool:
    """
    Validate page number is within range.
    
    Args:
        page: Page number (1-indexed)
        total_pages: Total number of pages
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If page number is invalid
    """
    if not isinstance(page, int):
        raise ValidationError(f"Page number must be an integer, got {type(page)}")
    
    if page < 1 or page > total_pages:
        raise ValidationError(
            f"Page number must be between 1 and {total_pages}, got {page}"
        )
    
    return True
