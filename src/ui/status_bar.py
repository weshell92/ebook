"""Status bar with navigation controls."""

from PyQt6.QtWidgets import QStatusBar, QLabel, QPushButton, QSlider, QWidget, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal

from utils.logger import get_logger

logger = get_logger(__name__)


class NavigationStatusBar(QWidget):
    """Custom status bar with navigation controls."""
    
    # Navigation signals
    first_page_clicked = pyqtSignal()
    prev_page_clicked = pyqtSignal()
    next_page_clicked = pyqtSignal()
    last_page_clicked = pyqtSignal()
    progress_changed = pyqtSignal(float)  # percentage
    
    def __init__(self, parent=None):
        """Initialize navigation status bar."""
        super().__init__(parent)
        
        # TODO: Implement full navigation status bar
        # - Page counter label
        # - Navigation buttons (first, prev, next, last)
        # - Progress slider with drag-to-seek
        # - Progress percentage label
        
        logger.debug("Navigation status bar initialized")
