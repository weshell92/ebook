"""Content editing functionality."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
from ebooklib import epub

from utils.logger import get_logger
from utils.validators import sanitize_html

logger = get_logger(__name__)


class UndoStackItem:
    """Represents a single undo/redo action."""
    
    def __init__(self, chapter_index: int, old_content: str, new_content: str):
        """
        Initialize undo stack item.
        
        Args:
            chapter_index: Index of edited chapter
            old_content: Content before edit
            new_content: Content after edit
        """
        self.chapter_index = chapter_index
        self.old_content = old_content
        self.new_content = new_content
        self.timestamp = datetime.now()


class TextEditor:
    """Handles text content editing."""
    
    def __init__(self):
        """Initialize text editor."""
        self._undo_stack: List[UndoStackItem] = []
        self._redo_stack: List[UndoStackItem] = []
        self._max_undo_levels = 50
    
    def record_edit(self, chapter_index: int, old_content: str, new_content: str):
        """
        Record an edit for undo/redo.
        
        Args:
            chapter_index: Index of edited chapter
            old_content: Content before edit
            new_content: Content after edit
        """
        item = UndoStackItem(chapter_index, old_content, new_content)
        self._undo_stack.append(item)
        
        # Clear redo stack on new edit
        self._redo_stack.clear()
        
        # Limit undo stack size
        if len(self._undo_stack) > self._max_undo_levels:
            self._undo_stack.pop(0)
        
        logger.debug(f"Recorded edit for chapter {chapter_index}")
    
    def can_undo(self) -> bool:
        """Check if undo is available."""
        return len(self._undo_stack) > 0
    
    def can_redo(self) -> bool:
        """Check if redo is available."""
        return len(self._redo_stack) > 0
    
    def undo(self) -> Optional[UndoStackItem]:
        """
        Undo last edit.
        
        Returns:
            UndoStackItem with undo information, or None if nothing to undo
        """
        if not self.can_undo():
            return None
        
        item = self._undo_stack.pop()
        self._redo_stack.append(item)
        
        logger.debug(f"Undo edit for chapter {item.chapter_index}")
        return item
    
    def redo(self) -> Optional[UndoStackItem]:
        """
        Redo last undone edit.
        
        Returns:
            UndoStackItem with redo information, or None if nothing to redo
        """
        if not self.can_redo():
            return None
        
        item = self._redo_stack.pop()
        self._undo_stack.append(item)
        
        logger.debug(f"Redo edit for chapter {item.chapter_index}")
        return item
    
    def clear_history(self):
        """Clear undo/redo history."""
        self._undo_stack.clear()
        self._redo_stack.clear()
        logger.debug("Cleared edit history")
    
    @staticmethod
    def sanitize_edited_content(html: str) -> str:
        """
        Sanitize user-edited HTML content.
        
        Args:
            html: Raw HTML content
            
        Returns:
            Sanitized HTML
        """
        return sanitize_html(html)


class Annotation:
    """Represents a single annotation/highlight."""
    
    def __init__(self, annotation_id: int, chapter_index: int, 
                 text: str, note: str, position: Dict[str, Any]):
        """
        Initialize annotation.
        
        Args:
            annotation_id: Unique annotation ID
            chapter_index: Chapter index
            text: Highlighted text
            note: User note/comment
            position: Position information (start, end, etc.)
        """
        self.id = annotation_id
        self.chapter_index = chapter_index
        self.text = text
        self.note = note
        self.position = position
        self.created_at = datetime.now()
        self.modified_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert annotation to dictionary."""
        return {
            'id': self.id,
            'chapter_index': self.chapter_index,
            'text': self.text,
            'note': self.note,
            'position': self.position,
            'created_at': self.created_at.isoformat(),
            'modified_at': self.modified_at.isoformat()
        }


class AnnotationManager:
    """Manages annotations and highlights."""
    
    def __init__(self):
        """Initialize annotation manager."""
        self._annotations: Dict[int, Annotation] = {}
        self._next_id = 1
    
    def add_annotation(self, chapter_index: int, text: str, 
                      note: str, position: Dict[str, Any]) -> Annotation:
        """
        Add a new annotation.
        
        Args:
            chapter_index: Chapter index
            text: Highlighted text
            note: User note
            position: Position information
            
        Returns:
            Created annotation
        """
        annotation = Annotation(
            self._next_id,
            chapter_index,
            text,
            note,
            position
        )
        
        self._annotations[annotation.id] = annotation
        self._next_id += 1
        
        logger.debug(f"Added annotation {annotation.id} to chapter {chapter_index}")
        return annotation
    
    def remove_annotation(self, annotation_id: int) -> bool:
        """
        Remove an annotation.
        
        Args:
            annotation_id: Annotation ID to remove
            
        Returns:
            True if removed successfully
        """
        if annotation_id in self._annotations:
            del self._annotations[annotation_id]
            logger.debug(f"Removed annotation {annotation_id}")
            return True
        return False
    
    def get_annotation(self, annotation_id: int) -> Optional[Annotation]:
        """Get annotation by ID."""
        return self._annotations.get(annotation_id)
    
    def get_annotations_for_chapter(self, chapter_index: int) -> List[Annotation]:
        """
        Get all annotations for a chapter.
        
        Args:
            chapter_index: Chapter index
            
        Returns:
            List of annotations
        """
        return [
            ann for ann in self._annotations.values()
            if ann.chapter_index == chapter_index
        ]
    
    def get_all_annotations(self) -> List[Annotation]:
        """Get all annotations."""
        return list(self._annotations.values())
    
    def update_annotation_note(self, annotation_id: int, note: str) -> bool:
        """
        Update annotation note.
        
        Args:
            annotation_id: Annotation ID
            note: New note text
            
        Returns:
            True if updated successfully
        """
        if annotation_id in self._annotations:
            self._annotations[annotation_id].note = note
            self._annotations[annotation_id].modified_at = datetime.now()
            logger.debug(f"Updated annotation {annotation_id}")
            return True
        return False


class MetadataEditor:
    """Handles EPUB metadata editing."""
    
    def __init__(self, book):
        """
        Initialize metadata editor.
        
        Args:
            book: EPUBBook instance
        """
        self.book = book
    
    def update_title(self, title: str) -> bool:
        """
        Update book title.
        
        Args:
            title: New title
            
        Returns:
            True if updated successfully
        """
        try:
            if self.book.book:
                self.book.book.set_title(title)
                self.book._metadata['title'] = title
                logger.info(f"Updated title to: {title}")
                return True
        except Exception as e:
            logger.error(f"Failed to update title: {e}")
        return False
    
    def update_author(self, author: str) -> bool:
        """
        Update book author.
        
        Args:
            author: New author name
            
        Returns:
            True if updated successfully
        """
        try:
            if self.book.book:
                # Remove existing creators
                dc_namespace = epub.NAMESPACES['DC']
                if dc_namespace in self.book.book.metadata:
                    self.book.book.metadata[dc_namespace]['creator'] = []
                # Add new creator
                self.book.book.add_author(author)
                self.book._metadata['creator'] = author
                logger.info(f"Updated author to: {author}")
                return True
        except Exception as e:
            logger.error(f"Failed to update author: {e}")
        return False
    
    def update_language(self, language: str) -> bool:
        """
        Update book language.
        
        Args:
            language: Language code (e.g., 'en', 'zh')
            
        Returns:
            True if updated successfully
        """
        try:
            if self.book.book:
                self.book.book.set_language(language)
                self.book._metadata['language'] = language
                logger.info(f"Updated language to: {language}")
                return True
        except Exception as e:
            logger.error(f"Failed to update language: {e}")
        return False
    
    def update_publisher(self, publisher: str) -> bool:
        """
        Update publisher.
        
        Args:
            publisher: Publisher name
            
        Returns:
            True if updated successfully
        """
        try:
            if self.book.book:
                self.book.book.add_metadata('DC', 'publisher', publisher)
                self.book._metadata['publisher'] = publisher
                logger.info(f"Updated publisher to: {publisher}")
                return True
        except Exception as e:
            logger.error(f"Failed to update publisher: {e}")
        return False
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get all metadata.
        
        Returns:
            Dictionary of metadata
        """
        return self.book.metadata.copy()


# JavaScript code to inject for enabling editing mode
EDIT_MODE_JS = """
// Enable contenteditable on body
document.body.contentEditable = true;
document.body.style.outline = '1px dashed #999';

// Track changes
let isDirty = false;
document.body.addEventListener('input', function() {
    isDirty = true;
});

// Provide function to get edited content
function getEditedContent() {
    return document.body.innerHTML;
}

// Provide function to check if content is dirty
function isContentDirty() {
    return isDirty;
}
"""
