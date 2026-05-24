"""Content viewer widget using QWebEngineView."""

from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEnginePage
from PyQt6.QtCore import QUrl, pyqtSlot

from utils.logger import get_logger

logger = get_logger(__name__)


class ContentViewer(QWebEngineView):
    """Content display widget for rendering EPUB content."""
    
    def __init__(self, parent=None):
        """Initialize content viewer."""
        super().__init__(parent)
        
        # Enable dev tools for debugging
        self.settings().setAttribute(
            self.settings().WebAttribute.LocalContentCanAccessRemoteUrls,
            True
        )
        
        # Set background color
        self.setStyleSheet("background-color: white;")
        
        logger.debug("Content viewer initialized")
    
    def load_content(self, html: str, base_url: str = ""):
        """
        Load HTML content into viewer.
        
        Args:
            html: HTML content to display
            base_url: Base URL for relative links
        """
        if base_url:
            self.setHtml(html, QUrl(base_url))
        else:
            self.setHtml(html)
        logger.debug("Content loaded into viewer")
    
    def enable_edit_mode(self):
        """Enable content editing."""
        # Inject JavaScript to make content editable
        js_code = """
        document.body.contentEditable = true;
        document.designMode = 'on';
        """
        self.page().runJavaScript(js_code)
        logger.debug("Edit mode enabled")
    
    def disable_edit_mode(self):
        """Disable content editing."""
        js_code = """
        document.body.contentEditable = false;
        document.designMode = 'off';
        """
        self.page().runJavaScript(js_code)
        logger.debug("Edit mode disabled")
    
    def get_edited_content(self, callback):
        """
        Get edited HTML content.
        
        Args:
            callback: Function to call with the HTML content
        """
        self.page().toHtml(callback)
