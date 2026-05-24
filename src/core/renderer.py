"""Content rendering with theming and styling."""

from typing import Optional, Dict
from pathlib import Path

from utils.logger import get_logger
from utils.config import (
    THEMES, FONTS, FONT_MAPPINGS, DEFAULT_THEME,
    DEFAULT_FONT, DEFAULT_ZOOM_LEVEL, MIN_ZOOM_LEVEL, MAX_ZOOM_LEVEL
)

logger = get_logger(__name__)


class ThemeManager:
    """Manages visual themes for content rendering."""
    
    # CSS templates for different themes
    THEME_CSS = {
        "default": """
            body {
                background-color: #ffffff;
                color: #000000;
                line-height: 1.6;
            }
        """,
        "day": """
            body {
                background-color: #ffffff;
                color: #000000;
                line-height: 1.6;
            }
        """,
        "night": """
            body {
                background-color: #1e1e1e;
                color: #d4d4d4;
                line-height: 1.6;
            }
            a {
                color: #4fc3f7;
            }
        """,
        "eye_protection": """
            body {
                background-color: #c7edcc;
                color: #333333;
                line-height: 1.6;
            }
        """,
        "parchment": """
            body {
                background-color: #f4ecd8;
                color: #5c4b37;
                line-height: 1.6;
            }
        """
    }
    
    @classmethod
    def get_css(cls, theme_name: str) -> str:
        """
        Get CSS for a theme.
        
        Args:
            theme_name: Name of the theme
            
        Returns:
            CSS string
        """
        return cls.THEME_CSS.get(theme_name, cls.THEME_CSS["default"])
    
    @classmethod
    def get_font_family(cls, font_name: str) -> str:
        """
        Get CSS font-family string for a font.
        
        Args:
            font_name: Font name key
            
        Returns:
            CSS font-family value
        """
        if font_name == "auto" or font_name not in FONT_MAPPINGS:
            return "inherit"
        
        fonts = FONT_MAPPINGS[font_name]
        return ", ".join(f'"{f}"' if " " in f else f for f in fonts)


class ContentRenderer:
    """Handles rendering of EPUB content with styling."""
    
    def __init__(self):
        """Initialize content renderer."""
        self.theme = DEFAULT_THEME
        self.font = DEFAULT_FONT
        self.zoom = DEFAULT_ZOOM_LEVEL
    
    def render_chapter(self, content: str, title: str = "", book=None) -> str:
        """
        Render chapter HTML with applied styling.
        
        Args:
            content: Original HTML content
            title: Chapter title
            book: EPUBBook instance (for image resolution)
            
        Returns:
            Styled HTML content
        """
        # Process images if book is provided
        if book:
            content = self._process_images(content, book)
        
        return self.generate_styled_html(content, self.theme, self.font, self.zoom)
    
    def generate_styled_html(self, content: str, theme: str,
                            font: str, zoom: int) -> str:
        """
        Generate complete HTML with styling.
        
        Args:
            content: Original content HTML
            theme: Theme name
            font: Font name
            zoom: Zoom level percentage
            
        Returns:
            Complete styled HTML document
        """
        # Get theme CSS
        theme_css = ThemeManager.get_css(theme)
        
        # Get font family
        font_family = ThemeManager.get_font_family(font)
        
        # Calculate font size based on zoom
        base_font_size = 16  # Base font size in pixels
        font_size = base_font_size * (zoom / 100)
        
        # Build custom CSS
        custom_css = f"""
        <style>
            {theme_css}
            
            body {{
                font-family: {font_family};
                font-size: {font_size}px;
                margin: 20px;
                padding: 20px;
            }}
            
            img {{
                max-width: 100%;
                height: auto;
            }}
            
            /* Preserve pre and code formatting */
            pre, code {{
                font-family: 'Courier New', monospace;
                background-color: rgba(0, 0, 0, 0.05);
                padding: 2px 4px;
                border-radius: 3px;
            }}
            
            /* Table styling */
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 10px 0;
            }}
            
            th, td {{
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }}
        </style>
        """
        
        # Check if content already has HTML structure
        if '<html' in content.lower():
            # Insert custom CSS before closing head tag
            if '</head>' in content:
                content = content.replace('</head>', f'{custom_css}</head>', 1)
            else:
                # No head tag, insert at beginning
                content = custom_css + content
        else:
            # Wrap content in full HTML structure
            content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                {custom_css}
            </head>
            <body>
                {content}
            </body>
            </html>
            """
        
        return content
    
    def apply_theme(self, theme: str):
        """
        Set current theme.
        
        Args:
            theme: Theme name
        """
        if theme in THEMES:
            self.theme = theme
            logger.debug(f"Applied theme: {theme}")
        else:
            logger.warning(f"Unknown theme: {theme}, using default")
            self.theme = DEFAULT_THEME
    
    def set_font(self, font: str):
        """
        Set current font.
        
        Args:
            font: Font name
        """
        if font in FONTS or font == "auto":
            self.font = font
            logger.debug(f"Set font: {font}")
        else:
            logger.warning(f"Unknown font: {font}, using default")
            self.font = DEFAULT_FONT
    
    def set_zoom(self, zoom: int):
        """
        Set zoom level.
        
        Args:
            zoom: Zoom level percentage
        """
        if MIN_ZOOM_LEVEL <= zoom <= MAX_ZOOM_LEVEL:
            self.zoom = zoom
            logger.debug(f"Set zoom: {zoom}%")
        else:
            logger.warning(
                f"Zoom level {zoom}% out of range "
                f"({MIN_ZOOM_LEVEL}-{MAX_ZOOM_LEVEL}%), "
                f"using default"
            )
            self.zoom = DEFAULT_ZOOM_LEVEL
    
    def increase_zoom(self, step: int = 10) -> int:
        """
        Increase zoom level.
        
        Args:
            step: Zoom step size
            
        Returns:
            New zoom level
        """
        new_zoom = min(self.zoom + step, MAX_ZOOM_LEVEL)
        self.set_zoom(new_zoom)
        return self.zoom
    
    def decrease_zoom(self, step: int = 10) -> int:
        """
        Decrease zoom level.
        
        Args:
            step: Zoom step size
            
        Returns:
            New zoom level
        """
        new_zoom = max(self.zoom - step, MIN_ZOOM_LEVEL)
        self.set_zoom(new_zoom)
        return self.zoom
    
    def _process_images(self, content: str, book) -> str:
        """
        Process images in HTML content, converting to base64 data URIs.
        
        Args:
            content: HTML content with image tags
            book: EPUBBook instance
            
        Returns:
            HTML with image srcs converted to base64 data URIs
        """
        import re
        import base64
        from bs4 import BeautifulSoup
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Find all img tags
            for img in soup.find_all('img'):
                src = img.get('src')
                if not src:
                    continue
                
                # Skip if already a data URI
                if src.startswith('data:'):
                    continue
                
                # Get image data from book
                img_data = book.get_image(src)
                if img_data:
                    # Determine MIME type from extension
                    ext = src.lower().split('.')[-1]
                    mime_types = {
                        'jpg': 'image/jpeg',
                        'jpeg': 'image/jpeg',
                        'png': 'image/png',
                        'gif': 'image/gif',
                        'svg': 'image/svg+xml',
                        'webp': 'image/webp'
                    }
                    mime_type = mime_types.get(ext, 'image/jpeg')
                    
                    # Convert to base64
                    img_base64 = base64.b64encode(img_data).decode('utf-8')
                    data_uri = f"data:{mime_type};base64,{img_base64}"
                    img['src'] = data_uri
                    logger.debug(f"Converted image to base64: {src}")
            
            return str(soup)
        except Exception as e:
            logger.warning(f"Failed to process images: {e}")
            return content


def create_custom_css(theme_config: Dict) -> str:
    """
    Create custom CSS from theme configuration.
    
    Args:
        theme_config: Dictionary with theme settings
        
    Returns:
        CSS string
    """
    bg_color = theme_config.get('background_color', '#ffffff')
    text_color = theme_config.get('text_color', '#000000')
    link_color = theme_config.get('link_color', '#0066cc')
    font_family = theme_config.get('font_family', 'inherit')
    font_size = theme_config.get('font_size', '16px')
    line_height = theme_config.get('line_height', '1.6')
    
    css = f"""
    body {{
        background-color: {bg_color};
        color: {text_color};
        font-family: {font_family};
        font-size: {font_size};
        line-height: {line_height};
    }}
    
    a {{
        color: {link_color};
    }}
    """
    
    return css
