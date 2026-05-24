"""Table of contents widget."""

from PyQt6.QtWidgets import QTreeWidget, QTreeWidgetItem
from PyQt6.QtCore import pyqtSignal, Qt

from utils.logger import get_logger

logger = get_logger(__name__)


class TOCWidget(QTreeWidget):
    """Table of contents tree view widget."""
    
    # Signal emitted when a TOC item is clicked
    chapter_selected = pyqtSignal(int)  # chapter_index
    
    def __init__(self, parent=None):
        """Initialize TOC widget."""
        super().__init__(parent)
        
        # Configure tree widget
        self.setHeaderLabel("目录 (Table of Contents)")
        self.setAlternatingRowColors(True)
        self.itemClicked.connect(self._on_item_clicked)
        
        logger.debug("TOC widget initialized")
    
    def load_toc(self, toc_items: list):
        """
        Load table of contents.
        
        Args:
            toc_items: List of TOC items with structure:
                [{'title': str, 'index': int, 'children': list}, ...]
        """
        self.clear()
        self._build_tree(toc_items, self)
        self.expandAll()
        logger.info(f"Loaded {len(toc_items)} TOC items")
    
    def _build_tree(self, items: list, parent):
        """
        Recursively build TOC tree.
        
        Args:
            items: List of TOC items
            parent: Parent widget or item
        """
        for item_data in items:
            if isinstance(item_data, dict):
                title = item_data.get('title', 'Untitled')
                index = item_data.get('index', -1)
                children = item_data.get('children', [])
            else:
                # Handle simple list of chapter objects
                title = getattr(item_data, 'title', 'Untitled')
                index = getattr(item_data, 'index', -1)
                children = []
            
            tree_item = QTreeWidgetItem([title])
            tree_item.setData(0, Qt.ItemDataRole.UserRole, index)
            
            if isinstance(parent, QTreeWidget):
                parent.addTopLevelItem(tree_item)
            else:
                parent.addChild(tree_item)
            
            if children:
                self._build_tree(children, tree_item)
    
    def _on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """
        Handle TOC item click.
        
        Args:
            item: Clicked tree item
            column: Column index
        """
        chapter_index = item.data(0, Qt.ItemDataRole.UserRole)
        if chapter_index is not None and chapter_index >= 0:
            logger.debug(f"TOC item clicked: {item.text(0)} (index: {chapter_index})")
            self.chapter_selected.emit(chapter_index)
