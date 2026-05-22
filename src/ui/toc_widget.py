"""Table of contents widget."""

from PyQt6.QtWidgets import QTreeView
from PyQt6.QtCore import pyqtSignal

from utils.logger import get_logger

logger = get_logger(__name__)


class TOCWidget(QTreeView):
    """Table of contents tree view widget."""
    
    # Signal emitted when a TOC item is clicked
    chapter_selected = pyqtSignal(int)  # chapter_index
    
    def __init__(self, parent=None):
        """Initialize TOC widget."""
        super().__init__(parent)
        
        # TODO: Implement TOC tree view
        # - Create tree model for TOC
        # - Handle item selection
        # - Show bookmark icons
        # - Context menu for bookmarks
        
        logger.debug("TOC widget initialized")
