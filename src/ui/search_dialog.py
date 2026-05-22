"""Search dialog for finding text in EPUB."""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QCheckBox, QListWidget, QLabel
)
from PyQt6.QtCore import pyqtSignal

from utils.logger import get_logger

logger = get_logger(__name__)


class SearchDialog(QDialog):
    """Search and find dialog."""
    
    # Signal emitted when search is performed
    search_requested = pyqtSignal(str, bool, bool)  # query, case_sensitive, whole_word
    
    def __init__(self, parent=None):
        """Initialize search dialog."""
        super().__init__(parent)
        
        self.setWindowTitle("Search")
        self.setMinimumWidth(500)
        
        # TODO: Implement search dialog UI
        # - Search input field
        # - Case sensitive checkbox
        # - Whole word checkbox
        # - Search button
        # - Results list
        # - Navigation buttons (next, prev)
        
        logger.debug("Search dialog initialized")
