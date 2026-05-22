"""Toolbar widgets and controls."""

from PyQt6.QtWidgets import QComboBox, QPushButton, QWidget
from PyQt6.QtCore import pyqtSignal

from utils.logger import get_logger
from utils.config import THEMES, READING_MODES, FONTS

logger = get_logger(__name__)


class ThemeSelector(QComboBox):
    """Theme selection combo box."""
    
    theme_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        """Initialize theme selector."""
        super().__init__(parent)
        
        # Add theme options
        for theme_key, theme_name in THEMES.items():
            self.addItem(theme_name, theme_key)
        
        # Connect signal
        self.currentIndexChanged.connect(self._on_selection_changed)
    
    def _on_selection_changed(self):
        """Handle selection change."""
        theme_key = self.currentData()
        self.theme_changed.emit(theme_key)


class ReadingModeSelector(QComboBox):
    """Reading mode selection combo box."""
    
    mode_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        """Initialize reading mode selector."""
        super().__init__(parent)
        
        # Add mode options
        for mode_key, mode_name in READING_MODES.items():
            self.addItem(mode_name, mode_key)
        
        # Connect signal
        self.currentIndexChanged.connect(self._on_selection_changed)
    
    def _on_selection_changed(self):
        """Handle selection change."""
        mode_key = self.currentData()
        self.mode_changed.emit(mode_key)


class FontSelector(QComboBox):
    """Font selection combo box."""
    
    font_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        """Initialize font selector."""
        super().__init__(parent)
        
        # Add font options
        for font_key, font_name in FONTS.items():
            self.addItem(font_name, font_key)
        
        # Connect signal
        self.currentIndexChanged.connect(self._on_selection_changed)
    
    def _on_selection_changed(self):
        """Handle selection change."""
        font_key = self.currentData()
        self.font_changed.emit(font_key)
