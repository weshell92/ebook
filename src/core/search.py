"""Full-text search functionality."""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from bs4 import BeautifulSoup

from utils.logger import get_logger
from utils.config import SEARCH_HIGHLIGHT_COLOR, MAX_SEARCH_RESULTS

logger = get_logger(__name__)


@dataclass
class SearchResult:
    """Represents a single search result."""
    chapter_index: int
    chapter_title: str
    text: str  # Context around the match
    position: int  # Character position in chapter
    match_start: int  # Start position of match in text
    match_end: int  # End position of match in text


class SearchEngine:
    """Handles full-text search across EPUB content."""
    
    def __init__(self):
        """Initialize search engine."""
        self._results: List[SearchResult] = []
        self._current_result_index = -1
        self._last_query = ""
    
    def search(self, chapters: list, query: str, 
              case_sensitive: bool = False,
              whole_word: bool = False) -> List[SearchResult]:
        """
        Search for query across all chapters.
        
        Args:
            chapters: List of EPUBChapter objects
            query: Search query string
            case_sensitive: Whether search is case-sensitive
            whole_word: Whether to match whole words only
            
        Returns:
            List of search results
        """
        if not query:
            self._results = []
            return self._results
        
        self._last_query = query
        self._results = []
        self._current_result_index = -1
        
        # Build regex pattern
        pattern = re.escape(query)
        if whole_word:
            pattern = r'\b' + pattern + r'\b'
        
        flags = 0 if case_sensitive else re.IGNORECASE
        
        try:
            regex = re.compile(pattern, flags)
        except re.error as e:
            logger.error(f"Invalid search pattern: {e}")
            return []
        
        logger.info(f"Searching for: {query} (case_sensitive={case_sensitive}, whole_word={whole_word})")
        
        # Search each chapter
        for chapter in chapters:
            chapter_results = self._search_chapter(
                chapter,
                regex,
                case_sensitive
            )
            self._results.extend(chapter_results)
            
            # Limit results
            if len(self._results) >= MAX_SEARCH_RESULTS:
                logger.warning(f"Reached maximum search results limit: {MAX_SEARCH_RESULTS}")
                break
        
        logger.info(f"Found {len(self._results)} results")
        return self._results
    
    def _search_chapter(self, chapter, regex: re.Pattern,
                       case_sensitive: bool) -> List[SearchResult]:
        """
        Search within a single chapter.
        
        Args:
            chapter: EPUBChapter object
            regex: Compiled regex pattern
            case_sensitive: Case sensitivity flag
            
        Returns:
            List of search results for this chapter
        """
        results = []
        
        # Get plain text from HTML
        soup = BeautifulSoup(chapter.content, 'html.parser')
        text = soup.get_text()
        
        # Find all matches
        for match in regex.finditer(text):
            start = match.start()
            end = match.end()
            
            # Get context around match
            context_start = max(0, start - 50)
            context_end = min(len(text), end + 50)
            context = text[context_start:context_end]
            
            # Adjust match positions relative to context
            match_start_in_context = start - context_start
            match_end_in_context = end - context_start
            
            result = SearchResult(
                chapter_index=chapter.order,
                chapter_title=chapter.title,
                text=context.strip(),
                position=start,
                match_start=match_start_in_context,
                match_end=match_end_in_context
            )
            results.append(result)
        
        return results
    
    def get_results(self) -> List[SearchResult]:
        """Get all search results."""
        return self._results
    
    def get_result_count(self) -> int:
        """Get number of search results."""
        return len(self._results)
    
    def get_current_result(self) -> Optional[SearchResult]:
        """Get current search result."""
        if 0 <= self._current_result_index < len(self._results):
            return self._results[self._current_result_index]
        return None
    
    def next_result(self) -> Optional[SearchResult]:
        """
        Navigate to next search result.
        
        Returns:
            Next search result or None if at end
        """
        if not self._results:
            return None
        
        self._current_result_index += 1
        if self._current_result_index >= len(self._results):
            self._current_result_index = 0  # Wrap around
        
        return self.get_current_result()
    
    def prev_result(self) -> Optional[SearchResult]:
        """
        Navigate to previous search result.
        
        Returns:
            Previous search result or None if at beginning
        """
        if not self._results:
            return None
        
        self._current_result_index -= 1
        if self._current_result_index < 0:
            self._current_result_index = len(self._results) - 1  # Wrap around
        
        return self.get_current_result()
    
    def goto_result(self, index: int) -> Optional[SearchResult]:
        """
        Navigate to specific search result.
        
        Args:
            index: Result index (0-based)
            
        Returns:
            Search result at index or None if invalid
        """
        if 0 <= index < len(self._results):
            self._current_result_index = index
            return self.get_current_result()
        return None
    
    def clear_results(self):
        """Clear search results."""
        self._results = []
        self._current_result_index = -1
        self._last_query = ""
        logger.debug("Cleared search results")


def highlight_matches(content: str, query: str, 
                     case_sensitive: bool = False) -> str:
    """
    Highlight search matches in HTML content.
    
    Args:
        content: HTML content
        query: Search query
        case_sensitive: Case sensitivity
        
    Returns:
        HTML with highlighted matches
    """
    if not query:
        return content
    
    # Build regex pattern
    pattern = re.escape(query)
    flags = 0 if case_sensitive else re.IGNORECASE
    
    try:
        regex = re.compile(pattern, flags)
    except re.error:
        return content
    
    # Parse HTML
    soup = BeautifulSoup(content, 'html.parser')
    
    # Find and highlight text nodes
    def highlight_text_node(text):
        """Replace matches in text with highlighted version."""
        def replace_match(match):
            return f'<mark style="background-color: {SEARCH_HIGHLIGHT_COLOR};">{match.group(0)}</mark>'
        return regex.sub(replace_match, text)
    
    # Walk through all text nodes
    for element in soup.find_all(text=True):
        if element.parent.name not in ['script', 'style', 'mark']:
            # Replace text with highlighted version
            highlighted = highlight_text_node(str(element))
            if highlighted != str(element):
                # Create new soup from highlighted text
                new_soup = BeautifulSoup(highlighted, 'html.parser')
                element.replace_with(new_soup)
    
    return str(soup)


def search_all_chapters(book, query: str, case_sensitive: bool = False,
                       whole_word: bool = False) -> List[SearchResult]:
    """
    Convenience function to search all chapters in a book.
    
    Args:
        book: EPUBBook object
        query: Search query
        case_sensitive: Case sensitivity
        whole_word: Match whole words only
        
    Returns:
        List of search results
    """
    engine = SearchEngine()
    return engine.search(book.chapters, query, case_sensitive, whole_word)
