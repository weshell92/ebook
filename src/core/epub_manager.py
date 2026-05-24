"""EPUB file parsing, loading, and saving functionality."""

from typing import List, Optional, Dict, Any
from pathlib import Path
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

from utils.logger import get_logger
from utils.validators import validate_epub_file, ValidationError

logger = get_logger(__name__)


class EPUBChapter:
    """Represents a single chapter/document in an EPUB."""
    
    def __init__(self, item: epub.EpubHtml, order: int):
        """
        Initialize EPUB chapter.
        
        Args:
            item: EpubHtml item from ebooklib
            order: Order in the spine
        """
        self.item = item
        self.order = order
        self._title = None
        self._content = None
    
    @property
    def title(self) -> str:
        """Get chapter title."""
        if self._title is None:
            self._title = self.item.get_name() or f"Chapter {self.order + 1}"
        return self._title
    
    @property
    def file_name(self) -> str:
        """Get chapter filename."""
        return self.item.get_name()
    
    @property
    def content(self) -> str:
        """Get chapter HTML content."""
        if self._content is None:
            self._content = self.item.get_content().decode('utf-8', errors='ignore')
        return self._content
    
    @content.setter
    def content(self, value: str):
        """Set chapter HTML content."""
        self._content = value
        self.item.set_content(value.encode('utf-8'))
    
    def get_text(self) -> str:
        """
        Extract plain text from HTML content.
        
        Returns:
            Plain text content
        """
        soup = BeautifulSoup(self.content, 'html.parser')
        return soup.get_text()
    
    def set_content(self, html: str):
        """
        Set chapter content from HTML string.
        
        Args:
            html: HTML content
        """
        self.content = html


class EPUBBook:
    """Main EPUB container class."""
    
    def __init__(self):
        """Initialize empty EPUB book."""
        self.book: Optional[epub.EpubBook] = None
        self.file_path: Optional[Path] = None
        self._chapters: List[EPUBChapter] = []
        self._toc: List[Dict[str, Any]] = []
        self._metadata: Dict[str, Any] = {}
        self._cover_image: Optional[bytes] = None
        self._images: Dict[str, bytes] = {}  # filename -> image data
    
    @property
    def title(self) -> str:
        """Get book title."""
        return self._metadata.get('title', 'Unknown Title')
    
    @property
    def author(self) -> str:
        """Get book author."""
        authors = self._metadata.get('creator', [])
        if isinstance(authors, list) and authors:
            return authors[0]
        return str(authors) if authors else 'Unknown Author'
    
    @property
    def language(self) -> str:
        """Get book language."""
        return self._metadata.get('language', 'en')
    
    @property
    def chapters(self) -> List[EPUBChapter]:
        """Get list of chapters."""
        return self._chapters
    
    @property
    def toc(self) -> List[Dict[str, Any]]:
        """Get table of contents."""
        return self._toc
    
    @property
    def metadata(self) -> Dict[str, Any]:
        """Get book metadata."""
        return self._metadata
    
    @property
    def cover_image(self) -> Optional[bytes]:
        """Get cover image data."""
        return self._cover_image
    
    def load(self, file_path: Path) -> bool:
        """
        Load EPUB file from path.
        
        Args:
            file_path: Path to EPUB file
            
        Returns:
            True if loaded successfully
        """
        try:
            # Validate file
            validate_epub_file(file_path)
            
            logger.info(f"Loading EPUB: {file_path}")
            
            # Read EPUB
            self.book = epub.read_epub(str(file_path))
            self.file_path = file_path
            
            # Extract metadata
            self._extract_metadata()
            
            # Extract chapters
            self._extract_chapters()
            
            # Extract TOC
            self._extract_toc()
            
            # Extract cover
            self._extract_cover()
            
            # Extract images
            self._extract_images()
            
            logger.info(f"Successfully loaded EPUB: {self.title} by {self.author}")
            logger.info(f"Chapters: {len(self._chapters)}")
            
            return True
            
        except ValidationError as e:
            logger.error(f"Validation error: {e}")
            return False
        except Exception as e:
            logger.error(f"Failed to load EPUB: {e}", exc_info=True)
            return False
    
    def save(self, file_path: Optional[Path] = None) -> bool:
        """
        Save EPUB to file.
        
        Args:
            file_path: Path to save to (uses original path if None)
            
        Returns:
            True if saved successfully
        """
        if self.book is None:
            logger.error("No book loaded to save")
            return False
        
        save_path = file_path or self.file_path
        if save_path is None:
            logger.error("No file path specified for saving")
            return False
        
        try:
            logger.info(f"Saving EPUB to: {save_path}")
            
            # Update chapters in book
            for chapter in self._chapters:
                # Content is already updated in the item
                pass
            
            # Write EPUB
            epub.write_epub(str(save_path), self.book)
            
            logger.info(f"Successfully saved EPUB to: {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save EPUB: {e}", exc_info=True)
            return False
    
    def get_chapter(self, index: int) -> Optional[EPUBChapter]:
        """
        Get chapter by index.
        
        Args:
            index: Chapter index (0-based)
            
        Returns:
            EPUBChapter or None if index out of range
        """
        if 0 <= index < len(self._chapters):
            return self._chapters[index]
        return None
    
    def update_chapter(self, index: int, content: str) -> bool:
        """
        Update chapter content.
        
        Args:
            index: Chapter index (0-based)
            content: New HTML content
            
        Returns:
            True if updated successfully
        """
        chapter = self.get_chapter(index)
        if chapter:
            chapter.set_content(content)
            logger.info(f"Updated chapter {index} with {len(content)} bytes of content")
            return True
        logger.error(f"Failed to update chapter {index}: chapter not found")
        return False
        return False
    
    def _extract_metadata(self):
        """Extract metadata from EPUB."""
        if self.book is None:
            return
        
        self._metadata = {}
        
        # Get all metadata
        for key in ['title', 'creator', 'language', 'identifier', 
                   'publisher', 'date', 'description', 'rights']:
            value = self.book.get_metadata('DC', key)
            if value:
                # Extract text from tuples
                if isinstance(value, list):
                    self._metadata[key] = [v[0] if isinstance(v, tuple) else v for v in value]
                    if len(self._metadata[key]) == 1:
                        self._metadata[key] = self._metadata[key][0]
                else:
                    self._metadata[key] = value
        
        logger.debug(f"Extracted metadata: {self._metadata}")
    
    def _extract_chapters(self):
        """Extract chapters from EPUB."""
        if self.book is None:
            return
        
        self._chapters = []
        
        # Get items in reading order from spine
        spine_items = [item[0] for item in self.book.spine]
        
        for index, item_id in enumerate(spine_items):
            item = self.book.get_item_with_id(item_id)
            if isinstance(item, epub.EpubHtml):
                chapter = EPUBChapter(item, index)
                self._chapters.append(chapter)
        
        logger.debug(f"Extracted {len(self._chapters)} chapters")
    
    def _extract_toc(self):
        """Extract table of contents from EPUB."""
        if self.book is None:
            return
        
        self._toc = []
        
        def parse_toc_item(item, level=0):
            """Recursively parse TOC items."""
            if isinstance(item, epub.Link):
                return {
                    'title': item.title,
                    'href': item.href,
                    'level': level,
                    'children': []
                }
            elif isinstance(item, tuple):
                section = {
                    'title': item[0].title if hasattr(item[0], 'title') else 'Section',
                    'href': item[0].href if hasattr(item[0], 'href') else '',
                    'level': level,
                    'children': []
                }
                # Parse children
                for child in item[1]:
                    child_item = parse_toc_item(child, level + 1)
                    if child_item:
                        section['children'].append(child_item)
                return section
            return None
        
        # Parse TOC
        for item in self.book.toc:
            toc_item = parse_toc_item(item)
            if toc_item:
                self._toc.append(toc_item)
        
        logger.debug(f"Extracted TOC with {len(self._toc)} top-level items")
    
    def _extract_cover(self):
        """Extract cover image from EPUB."""
        if self.book is None:
            return
        
        try:
            # Try to get cover image
            cover_item = None
            
            # Method 1: Look for cover metadata
            cover_meta = self.book.get_metadata('OPF', 'cover')
            if cover_meta:
                cover_id = cover_meta[0][1].get('content')
                cover_item = self.book.get_item_with_id(cover_id)
            
            # Method 2: Look for cover image by name
            if not cover_item:
                for item in self.book.get_items():
                    if 'cover' in item.get_name().lower() and item.get_type() == ebooklib.ITEM_IMAGE:
                        cover_item = item
                        break
            
            if cover_item:
                self._cover_image = cover_item.get_content()
                logger.debug("Extracted cover image")
        except Exception as e:
            logger.warning(f"Could not extract cover image: {e}")
    
    def _extract_images(self):
        """Extract all images from EPUB."""
        if self.book is None:
            return
        
        self._images = {}
        
        try:
            for item in self.book.get_items():
                if item.get_type() == ebooklib.ITEM_IMAGE:
                    filename = item.get_name()
                    self._images[filename] = item.get_content()
            
            logger.debug(f"Extracted {len(self._images)} images")
        except Exception as e:
            logger.warning(f"Could not extract images: {e}")
    
    def get_image(self, filename: str) -> Optional[bytes]:
        """
        Get image data by filename.
        
        Args:
            filename: Image filename (e.g., 'images/cover.jpg')
            
        Returns:
            Image data as bytes or None if not found
        """
        # Try exact match
        if filename in self._images:
            return self._images[filename]
        
        # Try matching just the basename
        from pathlib import Path
        basename = Path(filename).name
        for img_path, img_data in self._images.items():
            if Path(img_path).name == basename:
                return img_data
        
        return None
    
    @property
    def images(self) -> Dict[str, bytes]:
        """Get all images."""
        return self._images


def parse_epub(file_path: Path) -> Optional[EPUBBook]:
    """
    Parse EPUB file and return EPUBBook object.
    
    Args:
        file_path: Path to EPUB file
        
    Returns:
        EPUBBook object or None if parsing failed
    """
    book = EPUBBook()
    if book.load(file_path):
        return book
    return None


def validate_epub(book: EPUBBook) -> List[str]:
    """
    Validate EPUB structure and return list of issues.
    
    Args:
        book: EPUBBook to validate
        
    Returns:
        List of validation error messages (empty if valid)
    """
    issues = []
    
    if not book.chapters:
        issues.append("No chapters found in EPUB")
    
    if not book.title or book.title == 'Unknown Title':
        issues.append("Missing or invalid title")
    
    if not book.author or book.author == 'Unknown Author':
        issues.append("Missing or invalid author")
    
    # Check for broken internal links (basic check)
    # This could be expanded with more thorough validation
    
    return issues
