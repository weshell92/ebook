"""Search dialog for finding text in EPUB."""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QCheckBox, QListWidget, QLabel, QListWidgetItem
)
from PyQt6.QtCore import pyqtSignal, Qt

from utils.logger import get_logger

logger = get_logger(__name__)


class SearchDialog(QDialog):
    """Dialog for searching text in EPUB content."""
    
    # Signal emitted when user wants to jump to a search result
    result_selected = pyqtSignal(int, int, int)  # chapter_index, position, length
    
    def __init__(self, parent=None):
        """Initialize search dialog."""
        super().__init__(parent)
        
        self.setWindowTitle("搜索 (Search)")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        self.search_results = []
        
        self._setup_ui()
        logger.debug("Search dialog initialized")
    
    def _setup_ui(self):
        """Setup user interface."""
        layout = QVBoxLayout(self)
        
        # Search input row
        search_row = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入搜索关键词... (Enter search text)")
        self.search_input.returnPressed.connect(self.perform_search)
        search_row.addWidget(self.search_input)
        
        self.search_btn = QPushButton("搜索 (Search)")
        self.search_btn.clicked.connect(self.perform_search)
        search_row.addWidget(self.search_btn)
        
        layout.addLayout(search_row)
        
        # Search options
        options_row = QHBoxLayout()
        
        self.case_sensitive_cb = QCheckBox("区分大小写 (Case sensitive)")
        options_row.addWidget(self.case_sensitive_cb)
        
        self.whole_word_cb = QCheckBox("全字匹配 (Whole word)")
        options_row.addWidget(self.whole_word_cb)
        
        options_row.addStretch()
        
        layout.addLayout(options_row)
        
        # Results label
        self.results_label = QLabel("搜索结果将在此显示 (Search results will appear here)")
        layout.addWidget(self.results_label)
        
        # Results list
        self.results_list = QListWidget()
        self.results_list.itemDoubleClicked.connect(self._on_result_double_clicked)
        layout.addWidget(self.results_list)
        
        # Button row
        button_row = QHBoxLayout()
        button_row.addStretch()
        
        self.close_btn = QPushButton("关闭 (Close)")
        self.close_btn.clicked.connect(self.close)
        button_row.addWidget(self.close_btn)
        
        layout.addLayout(button_row)
    
    def set_search_engine(self, search_engine, book):
        """
        Set search engine and book for searching.
        
        Args:
            search_engine: SearchEngine instance
            book: EPUBBook instance
        """
        self.search_engine = search_engine
        self.book = book
    
    def perform_search(self):
        """Perform search and display results."""
        query = self.search_input.text().strip()
        
        if not query:
            self.results_label.setText("请输入搜索关键词 (Please enter search text)")
            return
        
        if not hasattr(self, 'search_engine') or not hasattr(self, 'book'):
            self.results_label.setText("搜索引擎未初始化 (Search engine not initialized)")
            return
        
        # Clear previous results
        self.results_list.clear()
        self.search_results = []
        
        # Perform search
        case_sensitive = self.case_sensitive_cb.isChecked()
        whole_word = self.whole_word_cb.isChecked()
        
        logger.info(f"Searching for: '{query}' (case_sensitive={case_sensitive}, whole_word={whole_word})")
        
        results = self.search_engine.search(
            self.book.chapters,  # Pass chapters list, not book object
            query,
            case_sensitive=case_sensitive,
            whole_word=whole_word
        )
        
        self.search_results = results
        
        # Display results
        if results:
            self.results_label.setText(f"找到 {len(results)} 个结果 (Found {len(results)} results)")
            
            for i, result in enumerate(results):
                # Format: Chapter name - Context
                chapter = self.book.get_chapter(result.chapter_index)
                chapter_title = chapter.title if chapter else f"Chapter {result.chapter_index + 1}"
                
                # Truncate context if too long
                context = result.text
                if len(context) > 100:
                    context = context[:100] + "..."
                
                item_text = f"[{chapter_title}] {context}"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, i)  # Store result index
                self.results_list.addItem(item)
        else:
            self.results_label.setText(f"未找到 '{query}' (No results found for '{query}')")
        
        logger.info(f"Search complete: {len(results)} results")
    
    def _on_result_double_clicked(self, item: QListWidgetItem):
        """
        Handle result item double click.
        
        Args:
            item: Clicked list item
        """
        result_index = item.data(Qt.ItemDataRole.UserRole)
        if result_index is not None and 0 <= result_index < len(self.search_results):
            result = self.search_results[result_index]
            match_length = result.match_end - result.match_start
            self.result_selected.emit(result.chapter_index, result.position, match_length)
            logger.debug(f"Selected search result: chapter={result.chapter_index}, pos={result.position}")
