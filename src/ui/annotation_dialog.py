"""Annotation management dialog."""

from PyQt6.QtWidgets import QDialog

from utils.logger import get_logger

logger = get_logger(__name__)


class AnnotationDialog(QDialog):
    """Dialog for managing annotations and highlights."""
    
    def __init__(self, parent=None):
        """Initialize annotation dialog."""
        super().__init__(parent)
        
        self.setWindowTitle("Annotations")
        
        # TODO: Implement annotation dialog
        # - List of annotations
        # - Add annotation button
        # - Edit annotation
        # - Delete annotation
        # - Jump to annotation location
        
        logger.debug("Annotation dialog initialized")
