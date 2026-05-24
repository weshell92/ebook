"""Main application window."""

from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QFileDialog, QMessageBox, QToolBar,
    QMenuBar, QStatusBar, QLabel, QPushButton, QColorDialog
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QKeySequence

from core.epub_manager import EPUBBook, parse_epub
from core.renderer import ContentRenderer
from core.navigation import NavigationManager
from core.editor import TextEditor, AnnotationManager, MetadataEditor
from core.settings import SettingsManager, ReadingHistory
from core.search import SearchEngine
from ui.toc_widget import TOCWidget
from ui.content_viewer import ContentViewer
from ui.toolbar import ThemeSelector, FontSelector
from ui.search_dialog import SearchDialog
from utils.logger import get_logger
from utils.config import APP_NAME, SUPPORTED_EPUB_EXTENSIONS

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        
        # Initialize managers
        self.book: Optional[EPUBBook] = None
        self.renderer = ContentRenderer()
        self.navigator = NavigationManager()
        self.text_editor = TextEditor()
        self.annotation_manager = AnnotationManager()
        self.settings_manager = SettingsManager()
        self.reading_history = ReadingHistory()
        self.search_engine = SearchEngine()
        
        # UI state
        self.is_edit_mode = False
        self.current_file_path: Optional[Path] = None
        
        # Setup UI
        self._setup_ui()
        self._create_menu_bar()
        self._create_toolbar()
        self._create_edit_toolbar()
        self._create_status_bar()
        self._restore_settings()
        
        logger.info("Main window initialized")
    
    def _setup_ui(self):
        """Setup user interface."""
        self.setWindowTitle(APP_NAME)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Splitter for TOC and content
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # TOC panel (left side)
        self.toc_widget = TOCWidget()
        self.toc_widget.setMinimumWidth(200)
        self.toc_widget.chapter_selected.connect(self.on_chapter_selected)
        
        # Content viewer (right side)
        self.content_viewer = ContentViewer()
        self.content_viewer.setMinimumWidth(400)
        
        # Add widgets to splitter
        self.splitter.addWidget(self.toc_widget)
        self.splitter.addWidget(self.content_viewer)
        self.splitter.setStretchFactor(0, 1)  # TOC
        self.splitter.setStretchFactor(1, 4)  # Content
        
        main_layout.addWidget(self.splitter)
    
    def _create_menu_bar(self):
        """Create menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        open_action = QAction("&Open...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file_dialog)
        file_menu.addAction(open_action)
        
        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_file)
        save_action.setEnabled(False)
        self.save_action = save_action
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self.save_file_as)
        save_as_action.setEnabled(False)
        self.save_as_action = save_as_action
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        
        undo_action = QAction("&Undo", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        undo_action.triggered.connect(self.undo)
        undo_action.setEnabled(False)
        self.undo_action = undo_action
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("&Redo", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        redo_action.triggered.connect(self.redo)
        redo_action.setEnabled(False)
        self.redo_action = redo_action
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        find_action = QAction("&Find...", self)
        find_action.setShortcut(QKeySequence.StandardKey.Find)
        find_action.triggered.connect(self.show_find_dialog)
        find_action.setEnabled(False)
        self.find_action = find_action
        edit_menu.addAction(find_action)
        
        # View menu
        view_menu = menubar.addMenu("&View")
        
        zoom_in_action = QAction("Zoom &In", self)
        zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in_action.triggered.connect(self.zoom_in)
        view_menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("Zoom &Out", self)
        zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out_action.triggered.connect(self.zoom_out)
        view_menu.addAction(zoom_out_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("&Tools")
        
        metadata_action = QAction("Edit &Metadata...", self)
        metadata_action.triggered.connect(self.edit_metadata)
        metadata_action.setEnabled(False)
        self.metadata_action = metadata_action
        tools_menu.addAction(metadata_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def _create_toolbar(self):
        """Create toolbar."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # Mode switcher
        mode_label = QLabel("Mode: ")
        toolbar.addWidget(mode_label)
        
        self.read_mode_btn = QPushButton("阅读")
        self.read_mode_btn.setCheckable(True)
        self.read_mode_btn.setChecked(True)
        self.read_mode_btn.clicked.connect(lambda: self.set_mode(False))
        toolbar.addWidget(self.read_mode_btn)
        
        self.edit_mode_btn = QPushButton("编辑")
        self.edit_mode_btn.setCheckable(True)
        self.edit_mode_btn.clicked.connect(lambda: self.set_mode(True))
        toolbar.addWidget(self.edit_mode_btn)
        
        toolbar.addSeparator()
        
        # Theme selector
        toolbar.addWidget(QLabel("Theme: "))
        self.theme_selector = ThemeSelector()
        self.theme_selector.theme_changed.connect(self.on_theme_changed)
        toolbar.addWidget(self.theme_selector)
        
        toolbar.addSeparator()
        
        # Font selector
        toolbar.addWidget(QLabel("Font: "))
        self.font_selector = FontSelector()
        self.font_selector.font_changed.connect(self.on_font_changed)
        toolbar.addWidget(self.font_selector)
        
        toolbar.addSeparator()
        
        # Zoom controls
        zoom_out_btn = QPushButton("A-")
        zoom_out_btn.clicked.connect(self.zoom_out)
        toolbar.addWidget(zoom_out_btn)
        
        zoom_in_btn = QPushButton("A+")
        zoom_in_btn.clicked.connect(self.zoom_in)
        toolbar.addWidget(zoom_in_btn)
        
        toolbar.addSeparator()
        
        # Search button
        search_btn = QPushButton("🔍 Search")
        search_btn.clicked.connect(self.show_find_dialog)
        toolbar.addWidget(search_btn)
    
    def _create_edit_toolbar(self):
        """Create editing toolbar with formatting buttons."""
        from PyQt6.QtWidgets import QColorDialog
        from PyQt6.QtGui import QColor
        
        edit_toolbar = QToolBar("Edit Toolbar")
        edit_toolbar.setMovable(False)
        self.addToolBar(edit_toolbar)
        
        # Bold
        bold_btn = QPushButton("B")
        bold_btn.setToolTip("粗体 (Bold)")
        bold_btn.setStyleSheet("font-weight: bold;")
        bold_btn.clicked.connect(lambda: self._format_text('bold'))
        edit_toolbar.addWidget(bold_btn)
        
        # Italic
        italic_btn = QPushButton("I")
        italic_btn.setToolTip("斜体 (Italic)")
        italic_btn.setStyleSheet("font-style: italic;")
        italic_btn.clicked.connect(lambda: self._format_text('italic'))
        edit_toolbar.addWidget(italic_btn)
        
        # Underline
        underline_btn = QPushButton("U")
        underline_btn.setToolTip("下划线 (Underline)")
        underline_btn.setStyleSheet("text-decoration: underline;")
        underline_btn.clicked.connect(lambda: self._format_text('underline'))
        edit_toolbar.addWidget(underline_btn)
        
        edit_toolbar.addSeparator()
        
        # Text color
        text_color_btn = QPushButton("A")
        text_color_btn.setToolTip("文字颜色 (Text Color)")
        text_color_btn.clicked.connect(self._choose_text_color)
        edit_toolbar.addWidget(text_color_btn)
        
        # Background color
        bg_color_btn = QPushButton("▓")
        bg_color_btn.setToolTip("背景颜色 (Background Color)")
        bg_color_btn.clicked.connect(self._choose_bg_color)
        edit_toolbar.addWidget(bg_color_btn)
        
        # Store toolbar reference
        self.edit_toolbar = edit_toolbar
        self.edit_toolbar.hide()  # Hidden by default
    
    def _format_text(self, command: str):
        """
        Apply text formatting command.
        
        Args:
            command: Formatting command (bold, italic, underline, etc.)
        """
        js_code = f"document.execCommand('{command}', false, null);"
        self.content_viewer.page().runJavaScript(js_code)
        logger.debug(f"Applied formatting: {command}")
    
    def _choose_text_color(self):
        """Show color picker for text color."""
        color = QColorDialog.getColor()
        if color.isValid():
            color_hex = color.name()
            js_code = f"document.execCommand('foreColor', false, '{color_hex}');"
            self.content_viewer.page().runJavaScript(js_code)
            logger.debug(f"Changed text color to: {color_hex}")
    
    def _choose_bg_color(self):
        """Show color picker for background color."""
        color = QColorDialog.getColor()
        if color.isValid():
            color_hex = color.name()
            js_code = f"document.execCommand('backColor', false, '{color_hex}');"
            self.content_viewer.page().runJavaScript(js_code)
            logger.debug(f"Changed background color to: {color_hex}")
    
    def _create_status_bar(self):
        """Create status bar."""
        statusbar = QStatusBar()
        self.setStatusBar(statusbar)
        
        # Page indicator
        self.page_label = QLabel("Page: 0/0")
        statusbar.addWidget(self.page_label)
        
        # Navigation buttons - placeholder
        first_btn = QPushButton("|◄")
        first_btn.clicked.connect(self.first_page)
        statusbar.addWidget(first_btn)
        
        prev_btn = QPushButton("◄")
        prev_btn.clicked.connect(self.prev_page)
        statusbar.addWidget(prev_btn)
        
        next_btn = QPushButton("►")
        next_btn.clicked.connect(self.next_page)
        statusbar.addWidget(next_btn)
        
        last_btn = QPushButton("►|")
        last_btn.clicked.connect(self.last_page)
        statusbar.addWidget(last_btn)
        
        # Progress indicator
        statusbar.addWidget(QLabel("  Progress: "))
        self.progress_label = QLabel("0.0%")
        statusbar.addWidget(self.progress_label)
    
    def _restore_settings(self):
        """Restore saved settings."""
        # Restore window geometry
        geometry = self.settings_manager.get_window_geometry()
        self.resize(geometry['width'], geometry['height'])
        if 'x' in geometry and 'y' in geometry:
            self.move(geometry['x'], geometry['y'])
        
        # Restore theme, font, zoom
        theme = self.settings_manager.get_theme()
        self.renderer.apply_theme(theme)
        
        font = self.settings_manager.get_font()
        self.renderer.set_font(font)
        
        zoom = self.settings_manager.get_zoom_level()
        self.renderer.set_zoom(zoom)
        
        logger.debug(f"Restored settings: theme={theme}, font={font}, zoom={zoom}")
    
    def _save_settings(self):
        """Save current settings."""
        # Save window geometry
        geometry = {
            'width': self.width(),
            'height': self.height(),
            'x': self.x(),
            'y': self.y()
        }
        self.settings_manager.set_window_geometry(geometry)
        
        # Save theme, font, zoom
        self.settings_manager.set_theme(self.renderer.theme)
        self.settings_manager.set_font(self.renderer.font)
        self.settings_manager.set_zoom_level(self.renderer.zoom)
    
    def open_file_dialog(self):
        """Open file dialog to select EPUB file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open EPUB File",
            "",
            "EPUB Files (*.epub);;All Files (*)"
        )
        
        if file_path:
            self.open_file(Path(file_path))
    
    def open_file(self, file_path: Path):
        """
        Open and load EPUB file.
        
        Args:
            file_path: Path to EPUB file
        """
        logger.info(f"Opening file: {file_path}")
        
        # Parse EPUB
        self.book = parse_epub(file_path)
        
        if self.book:
            self.current_file_path = file_path
            
            # Setup navigation
            self.navigator.set_book(len(self.book.chapters), self.book.toc)
            
            # Add to recent files
            self.reading_history.add_recent_file(
                str(file_path),
                self.book.title,
                self.book.author
            )
            
            # Restore reading position
            position = self.reading_history.load_position(str(file_path))
            if position:
                self.navigator.restore_position(
                    position['chapter_index'],
                    position['page']
                )
            
            # Update UI
            self.setWindowTitle(f"{self.book.title} - {APP_NAME}")
            
            # Load TOC
            self._load_toc()
            
            # Update content
            self.update_content_view()
            self.update_page_label()
            
            # Enable actions
            self.save_action.setEnabled(True)
            self.save_as_action.setEnabled(True)
            self.find_action.setEnabled(True)
            self.metadata_action.setEnabled(True)
            
            QMessageBox.information(
                self,
                "Success",
                f"Loaded: {self.book.title}\nby {self.book.author}\n"
                f"Chapters: {len(self.book.chapters)}"
            )
        else:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to load EPUB file:\n{file_path}"
            )
    
    def save_file(self):
        """Save current EPUB file."""
        if not self.book or not self.current_file_path:
            return
        
        def _do_save():
            """Actually save the file after content is updated."""
            if self.book.save(self.current_file_path):
                QMessageBox.information(self, "Success", "File saved successfully")
                logger.info(f"Saved EPUB to: {self.current_file_path}")
            else:
                QMessageBox.critical(self, "Error", "Failed to save file")
        
        # Save current edited content first, then save file
        if self.is_edit_mode:
            self._save_current_edited_content(_do_save)
        else:
            _do_save()
    
    def save_file_as(self):
        """Save EPUB file with new name."""
        if not self.book:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save EPUB File As",
            "",
            "EPUB Files (*.epub)"
        )
        
        if not file_path:
            return
        
        save_path = Path(file_path)
        
        def _do_save():
            """Actually save the file after content is updated."""
            if self.book.save(save_path):
                self.current_file_path = save_path
                QMessageBox.information(self, "Success", "File saved successfully")
                logger.info(f"Saved EPUB as: {save_path}")
            else:
                QMessageBox.critical(self, "Error", "Failed to save file")
        
        # Save current edited content first, then save file
        if self.is_edit_mode:
            self._save_current_edited_content(_do_save)
        else:
            _do_save()
    
    def set_mode(self, edit_mode: bool):
        """
        Switch between read and edit modes.
        
        Args:
            edit_mode: True for edit mode, False for read mode
        """
        # If switching from edit to read mode, save current content first
        if self.is_edit_mode and not edit_mode:
            def _switch_mode():
                """Actually switch mode after content is saved."""
                self.is_edit_mode = edit_mode
                self.read_mode_btn.setChecked(not edit_mode)
                self.edit_mode_btn.setChecked(edit_mode)
                
                # Update UI based on mode
                self.undo_action.setEnabled(edit_mode and self.text_editor.can_undo())
                self.redo_action.setEnabled(edit_mode and self.text_editor.can_redo())
                
                # Show/hide edit toolbar
                if edit_mode:
                    self.edit_toolbar.show()
                    self.content_viewer.enable_edit_mode()
                else:
                    self.edit_toolbar.hide()
                    self.content_viewer.disable_edit_mode()
                
                logger.info(f"Mode switched to: {'Edit' if edit_mode else 'Read'}")
            
            # Save content before switching
            self._save_current_edited_content(_switch_mode)
        else:
            # Direct switch (no save needed)
            self.is_edit_mode = edit_mode
            self.read_mode_btn.setChecked(not edit_mode)
            self.edit_mode_btn.setChecked(edit_mode)
            
            # Update UI based on mode
            self.undo_action.setEnabled(edit_mode and self.text_editor.can_undo())
            self.redo_action.setEnabled(edit_mode and self.text_editor.can_redo())
            
            # Show/hide edit toolbar
            if edit_mode:
                self.edit_toolbar.show()
                self.content_viewer.enable_edit_mode()
            else:
                self.edit_toolbar.hide()
                self.content_viewer.disable_edit_mode()
            
            logger.info(f"Mode switched to: {'Edit' if edit_mode else 'Read'}")
    
    def _save_current_edited_content(self, on_complete=None):
        """Save currently edited content to book object.
        
        Args:
            on_complete: Optional callback to call after save completes
        """
        if not self.book or not self.is_edit_mode:
            if on_complete:
                on_complete()
            return
        
        def _on_html_ready(html: str):
            """Callback when HTML content is retrieved."""
            if html and self.book:
                current_chapter = self.navigator.current_chapter
                
                # Extract body content from full HTML if needed
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                body = soup.find('body')
                if body:
                    # Get the inner HTML of body
                    content_html = ''.join(str(child) for child in body.children)
                else:
                    content_html = html
                
                logger.info(f"Extracted edited content: {len(content_html)} bytes")
                logger.debug(f"First 200 chars: {content_html[:200]}")
                
                if self.book.update_chapter(current_chapter, content_html):
                    logger.info(f"Saved edited content for chapter {current_chapter}")
                else:
                    logger.error(f"Failed to save edited content for chapter {current_chapter}")
            
            # Call completion callback
            if on_complete:
                on_complete()
        
        # Get edited content from viewer
        self.content_viewer.get_edited_content(_on_html_ready)
    
    def update_content_view(self):
        """Update content viewer with current chapter."""
        if self.book and self.book.chapters:
            chapter = self.book.get_chapter(self.navigator.current_chapter)
            if chapter:
                # Render chapter content with current theme and settings
                html_content = self.renderer.render_chapter(
                    chapter.content,
                    chapter.title,
                    self.book  # Pass book for image resolution
                )
                self.content_viewer.load_content(html_content)
                logger.debug(f"Rendered chapter {self.navigator.current_chapter}: {chapter.title}")
    
    def _load_toc(self):
        """Load table of contents into TOC widget."""
        if self.book and self.book.chapters:
            # Build TOC items list
            toc_items = []
            for i, chapter in enumerate(self.book.chapters):
                toc_items.append({
                    'title': chapter.title or f"Chapter {i + 1}",
                    'index': i,
                    'children': []
                })
            self.toc_widget.load_toc(toc_items)
            logger.info(f"Loaded TOC with {len(toc_items)} chapters")
    
    def on_chapter_selected(self, chapter_index: int):
        """
        Handle chapter selection from TOC.
        
        Args:
            chapter_index: Index of selected chapter
        """
        # Save current edited content before switching
        if self.is_edit_mode:
            self._save_current_edited_content()
        
        if self.book and 0 <= chapter_index < len(self.book.chapters):
            self.navigator.goto_chapter(chapter_index)
            self.update_content_view()
            self.update_page_label()
            logger.info(f"Navigated to chapter {chapter_index}")
    
    def update_page_label(self):
        """Update page label in status bar."""
        pos = self.navigator.get_current_position()
        self.page_label.setText(f"Page: {pos['absolute_page']}/{pos['total_pages']}")
        self.progress_label.setText(f"{pos['progress_percentage']:.1f}%")
    
    # Navigation methods
    def next_page(self):
        """Navigate to next page."""
        if self.navigator.next_page():
            self.update_content_view()
            self.update_page_label()
    
    def prev_page(self):
        """Navigate to previous page."""
        if self.navigator.prev_page():
            self.update_content_view()
            self.update_page_label()
    
    def first_page(self):
        """Navigate to first page."""
        if self.navigator.first_page():
            self.update_content_view()
            self.update_page_label()
    
    def last_page(self):
        """Navigate to last page."""
        if self.navigator.last_page():
            self.update_content_view()
            self.update_page_label()
    
    # Edit operations
    def undo(self):
        """Undo last edit."""
        if self.is_edit_mode:
            item = self.text_editor.undo()
            if item and self.book:
                self.book.update_chapter(item.chapter_index, item.old_content)
                self.update_content_view()
    
    def redo(self):
        """Redo last undone edit."""
        if self.is_edit_mode:
            item = self.text_editor.redo()
            if item and self.book:
                self.book.update_chapter(item.chapter_index, item.new_content)
                self.update_content_view()
    
    # Zoom operations
    def zoom_in(self):
        """Increase zoom level."""
        self.renderer.increase_zoom()
        self.settings_manager.set_zoom_level(self.renderer.zoom)
        self.update_content_view()
    
    def zoom_out(self):
        """Decrease zoom level."""
        self.renderer.decrease_zoom()
        self.settings_manager.set_zoom_level(self.renderer.zoom)
        self.update_content_view()
    
    def on_theme_changed(self, theme_key: str):
        """
        Handle theme change.
        
        Args:
            theme_key: Theme identifier (default/day/night/eye_protection/parchment)
        """
        self.renderer.apply_theme(theme_key)
        self.settings_manager.set_theme(theme_key)
        self.update_content_view()
        logger.info(f"Theme changed to: {theme_key}")
    
    def on_font_changed(self, font_key: str):
        """
        Handle font change.
        
        Args:
            font_key: Font identifier (auto/simhei/simsun/youyuan/kaiti/serif)
        """
        self.renderer.set_font(font_key)
        self.settings_manager.set_font(font_key)
        self.update_content_view()
        logger.info(f"Font changed to: {font_key}")
    
    # Dialog methods
    def show_find_dialog(self):
        """Show find/search dialog."""
        if not self.book:
            QMessageBox.warning(self, "搜索 (Search)", "请先打开一本书 (Please open a book first)")
            return
        
        # Create and setup search dialog
        dialog = SearchDialog(self)
        dialog.set_search_engine(self.search_engine, self.book)
        dialog.result_selected.connect(self.on_search_result_selected)
        dialog.exec()
    
    def on_search_result_selected(self, chapter_index: int, position: int, length: int):
        """Handle search result selection.
        
        Args:
            chapter_index: Chapter index
            position: Position in chapter
            length: Length of match
        """
        # Navigate to chapter
        if 0 <= chapter_index < len(self.book.chapters):
            self.navigator.goto_chapter(chapter_index)
            self.update_content_view()
            self.update_page_label()
            
            # Highlight and scroll to the search result after content is loaded
            # Use a small delay to ensure content is rendered
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(500, lambda: self._highlight_search_result(position, length))
            
            logger.info(f"Jumped to search result in chapter {chapter_index} at position {position}")
    
    def _highlight_search_result(self, position: int, length: int):
        """
        Highlight search result in the content viewer and scroll to it.
        
        Args:
            position: Character position in plain text
            length: Length of the match
        """
        # JavaScript to find and highlight text, then scroll to it
        js_code = f"""
        (function() {{
            // Get all text nodes
            function getTextNodes(node) {{
                var textNodes = [];
                if (node.nodeType === 3) {{
                    textNodes.push(node);
                }} else {{
                    for (var i = 0; i < node.childNodes.length; i++) {{
                        textNodes = textNodes.concat(getTextNodes(node.childNodes[i]));
                    }}
                }}
                return textNodes;
            }}
            
            // Find position in text nodes
            var textNodes = getTextNodes(document.body);
            var currentPos = 0;
            var targetNode = null;
            var targetOffset = 0;
            
            for (var i = 0; i < textNodes.length; i++) {{
                var nodeText = textNodes[i].textContent;
                if (currentPos + nodeText.length > {position}) {{
                    targetNode = textNodes[i];
                    targetOffset = {position} - currentPos;
                    break;
                }}
                currentPos += nodeText.length;
            }}
            
            if (targetNode) {{
                // Create range and mark element
                var range = document.createRange();
                range.setStart(targetNode, targetOffset);
                range.setEnd(targetNode, Math.min(targetOffset + {length}, targetNode.textContent.length));
                
                // Remove previous highlights
                var oldMarks = document.querySelectorAll('mark.search-highlight');
                oldMarks.forEach(function(mark) {{
                    var parent = mark.parentNode;
                    parent.replaceChild(document.createTextNode(mark.textContent), mark);
                }});
                
                // Highlight the match
                var mark = document.createElement('mark');
                mark.className = 'search-highlight';
                mark.style.backgroundColor = '#ffff00';
                mark.style.color = '#000000';
                mark.style.fontWeight = 'bold';
                
                try {{
                    range.surroundContents(mark);
                    // Scroll to the highlighted element
                    mark.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                }} catch(e) {{
                    console.log('Could not highlight: ' + e);
                }}
            }}
        }})();
        """
        
        self.content_viewer.page().runJavaScript(js_code)
        logger.debug(f"Highlighted search result at position {position}")
    
    def edit_metadata(self):
        """Show metadata editor dialog."""
        QMessageBox.information(self, "Metadata", "Metadata editor to be implemented")
    
    def show_about(self):
        """Show about dialog."""
        from utils.config import APP_VERSION
        QMessageBox.about(
            self,
            f"About {APP_NAME}",
            f"<h3>{APP_NAME}</h3>"
            f"<p>Version {APP_VERSION}</p>"
            f"<p>A feature-rich EPUB reader with editing capabilities.</p>"
            f"<p>Built with PyQt6 and Python.</p>"
        )
    
    def closeEvent(self, event):
        """Handle window close event."""
        # Save settings
        self._save_settings()
        
        # Save reading position
        if self.book and self.current_file_path:
            self.reading_history.save_position(
                str(self.current_file_path),
                self.navigator.current_chapter,
                self.navigator.current_page
            )
        
        logger.info("Application closing")
        event.accept()
