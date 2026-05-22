"""Page and chapter navigation management."""

from typing import Optional, List, Dict, Any
from dataclasses import dataclass

from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class TOCItem:
    """Table of contents item."""
    title: str
    href: str
    level: int
    children: List['TOCItem']
    chapter_index: Optional[int] = None  # Index in chapters list


class NavigationManager:
    """Manages navigation through EPUB content."""
    
    def __init__(self):
        """Initialize navigation manager."""
        self.current_chapter: int = 0
        self.current_page: int = 1
        self.total_chapters: int = 0
        self.pages_per_chapter: List[int] = []  # Estimated pages for each chapter
        self._toc_items: List[TOCItem] = []
    
    @property
    def total_pages(self) -> int:
        """Get total number of pages (estimated)."""
        return sum(self.pages_per_chapter) if self.pages_per_chapter else 0
    
    @property
    def progress_percentage(self) -> float:
        """Get reading progress as percentage."""
        if self.total_pages == 0:
            return 0.0
        
        # Calculate current page in book
        pages_before = sum(self.pages_per_chapter[:self.current_chapter])
        current_absolute_page = pages_before + self.current_page
        
        return (current_absolute_page / self.total_pages) * 100
    
    def set_book(self, total_chapters: int, toc: List[Dict[str, Any]]):
        """
        Set book information.
        
        Args:
            total_chapters: Number of chapters in book
            toc: Table of contents structure
        """
        self.total_chapters = total_chapters
        self.current_chapter = 0
        self.current_page = 1
        
        # Initialize pages per chapter (will be updated as chapters are rendered)
        self.pages_per_chapter = [1] * total_chapters
        
        # Build TOC items
        self._toc_items = self._build_toc_items(toc)
        
        logger.debug(f"Set book: {total_chapters} chapters")
    
    def _build_toc_items(self, toc: List[Dict[str, Any]], 
                        parent_level: int = 0) -> List[TOCItem]:
        """
        Build TOC items from dictionary structure.
        
        Args:
            toc: TOC dictionary structure
            parent_level: Parent nesting level
            
        Returns:
            List of TOCItem objects
        """
        items = []
        
        for item_dict in toc:
            children = self._build_toc_items(
                item_dict.get('children', []),
                parent_level + 1
            )
            
            item = TOCItem(
                title=item_dict.get('title', 'Untitled'),
                href=item_dict.get('href', ''),
                level=parent_level,
                children=children
            )
            items.append(item)
        
        return items
    
    def get_toc_items(self) -> List[TOCItem]:
        """Get table of contents items."""
        return self._toc_items
    
    def next_page(self) -> bool:
        """
        Navigate to next page.
        
        Returns:
            True if navigation successful, False if at end
        """
        if self.current_chapter >= self.total_chapters:
            return False
        
        pages_in_current = self.pages_per_chapter[self.current_chapter]
        
        if self.current_page < pages_in_current:
            self.current_page += 1
            logger.debug(f"Next page: {self.current_page}/{pages_in_current}")
            return True
        elif self.current_chapter < self.total_chapters - 1:
            # Move to next chapter
            self.current_chapter += 1
            self.current_page = 1
            logger.debug(f"Next chapter: {self.current_chapter + 1}")
            return True
        
        return False
    
    def prev_page(self) -> bool:
        """
        Navigate to previous page.
        
        Returns:
            True if navigation successful, False if at beginning
        """
        if self.current_page > 1:
            self.current_page -= 1
            logger.debug(f"Prev page: {self.current_page}")
            return True
        elif self.current_chapter > 0:
            # Move to previous chapter
            self.current_chapter -= 1
            self.current_page = self.pages_per_chapter[self.current_chapter]
            logger.debug(f"Prev chapter: {self.current_chapter + 1}")
            return True
        
        return False
    
    def goto_chapter(self, chapter_index: int, page: int = 1) -> bool:
        """
        Navigate to specific chapter and page.
        
        Args:
            chapter_index: Chapter index (0-based)
            page: Page within chapter (1-based)
            
        Returns:
            True if navigation successful
        """
        if 0 <= chapter_index < self.total_chapters:
            self.current_chapter = chapter_index
            
            pages_in_chapter = self.pages_per_chapter[chapter_index]
            self.current_page = max(1, min(page, pages_in_chapter))
            
            logger.debug(
                f"Goto chapter {chapter_index + 1}, "
                f"page {self.current_page}/{pages_in_chapter}"
            )
            return True
        
        return False
    
    def goto_progress(self, percentage: float) -> bool:
        """
        Navigate to position based on progress percentage.
        
        Args:
            percentage: Progress percentage (0-100)
            
        Returns:
            True if navigation successful
        """
        if not 0 <= percentage <= 100:
            return False
        
        if self.total_pages == 0:
            return False
        
        # Calculate target absolute page
        target_page = int((percentage / 100) * self.total_pages)
        target_page = max(1, min(target_page, self.total_pages))
        
        # Find chapter and page for this absolute page
        pages_count = 0
        for chapter_idx, pages in enumerate(self.pages_per_chapter):
            if pages_count + pages >= target_page:
                # Found the chapter
                page_in_chapter = target_page - pages_count
                return self.goto_chapter(chapter_idx, page_in_chapter)
            pages_count += pages
        
        return False
    
    def first_page(self) -> bool:
        """
        Navigate to first page of book.
        
        Returns:
            True if navigation successful
        """
        return self.goto_chapter(0, 1)
    
    def last_page(self) -> bool:
        """
        Navigate to last page of book.
        
        Returns:
            True if navigation successful
        """
        if self.total_chapters > 0:
            last_chapter = self.total_chapters - 1
            last_page = self.pages_per_chapter[last_chapter]
            return self.goto_chapter(last_chapter, last_page)
        return False
    
    def update_chapter_pages(self, chapter_index: int, page_count: int):
        """
        Update estimated page count for a chapter.
        
        Args:
            chapter_index: Chapter index (0-based)
            page_count: Estimated number of pages
        """
        if 0 <= chapter_index < self.total_chapters:
            self.pages_per_chapter[chapter_index] = max(1, page_count)
            logger.debug(f"Chapter {chapter_index + 1}: {page_count} pages")
    
    def get_current_position(self) -> Dict[str, Any]:
        """
        Get current reading position.
        
        Returns:
            Dictionary with position information
        """
        pages_before = sum(self.pages_per_chapter[:self.current_chapter])
        absolute_page = pages_before + self.current_page
        
        return {
            'chapter_index': self.current_chapter,
            'page_in_chapter': self.current_page,
            'absolute_page': absolute_page,
            'total_pages': self.total_pages,
            'progress_percentage': self.progress_percentage,
            'chapter_title': self._get_current_chapter_title()
        }
    
    def _get_current_chapter_title(self) -> str:
        """Get title of current chapter from TOC."""
        # This is a simplified implementation
        # In practice, would need to map chapter index to TOC
        return f"Chapter {self.current_chapter + 1}"
    
    def restore_position(self, chapter_index: int, page: int):
        """
        Restore saved reading position.
        
        Args:
            chapter_index: Saved chapter index
            page: Saved page number
        """
        self.goto_chapter(chapter_index, page)
        logger.info(f"Restored position: Chapter {chapter_index + 1}, Page {page}")


def calculate_page_count(content: str, viewport_width: int, 
                        viewport_height: int, font_size: int) -> int:
    """
    Estimate number of pages for content.
    
    This is a rough estimation based on character count and viewport size.
    
    Args:
        content: HTML content
        viewport_width: Viewport width in pixels
        viewport_height: Viewport height in pixels
        font_size: Font size in pixels
        
    Returns:
        Estimated page count
    """
    # Strip HTML tags for character count
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(content, 'html.parser')
    text = soup.get_text()
    
    # Rough estimation
    chars_per_line = max(1, (viewport_width - 40) // (font_size * 0.6))
    lines_per_page = max(1, (viewport_height - 40) // (font_size * 1.6))
    chars_per_page = chars_per_line * lines_per_page
    
    total_chars = len(text)
    estimated_pages = max(1, (total_chars + chars_per_page - 1) // chars_per_page)
    
    return estimated_pages
