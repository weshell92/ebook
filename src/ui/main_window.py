"""Main application window."""

from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QFileDialog, QMessageBox, QToolBar,
    QMenuBar, QStatusBar, QLabel, QPushButton
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QKeySequence

from core.epub_manager import EPUBBook, parse_epub
from core.renderer import ContentRenderer
from core.navigation import NavigationManager
from core.editor import TextEditor, AnnotationManager, MetadataEditor
from core.settings import SettingsManager, ReadingHistory
from core.search import SearchEngine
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
        
        # TOC panel (left side) - placeholder
        self.toc_widget = QLabel("TOC Panel\n(To be implemented)")
        self.toc_widget.setMinimumWidth(200)
        self.toc_widget.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.toc_widget.setStyleSheet("background-color: #f0f0f0; padding: 10px;")
        
        # Content viewer (right side) - placeholder
        self.content_viewer = QLabel("Content Viewer\n(To be implemented)")
        self.content_viewer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_viewer.setStyleSheet("background-color: white; padding: 20px;")
        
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
        
        # Theme selector - placeholder
        toolbar.addWidget(QLabel("Theme: "))
        theme_btn = QPushButton("Day")
        toolbar.addWidget(theme_btn)
        
        toolbar.addSeparator()
        
        # Font selector - placeholder
        toolbar.addWidget(QLabel("Font: "))
        font_btn = QPushButton("Auto")
        toolbar.addWidget(font_btn)
        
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
        if self.book and self.current_file_path:
            if self.book.save(self.current_file_path):
                QMessageBox.information(self, "Success", "File saved successfully")
            else:
                QMessageBox.critical(self, "Error", "Failed to save file")
    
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
        
        if file_path:
            if self.book.save(Path(file_path)):
                self.current_file_path = Path(file_path)
                QMessageBox.information(self, "Success", "File saved successfully")
            else:
                QMessageBox.critical(self, "Error", "Failed to save file")
    
    def set_mode(self, edit_mode: bool):
        """
        Switch between read and edit modes.
        
        Args:
            edit_mode: True for edit mode, False for read mode
        """
        self.is_edit_mode = edit_mode
        self.read_mode_btn.setChecked(not edit_mode)
        self.edit_mode_btn.setChecked(edit_mode)
        
        # Update UI based on mode
        self.undo_action.setEnabled(edit_mode and self.text_editor.can_undo())
        self.redo_action.setEnabled(edit_mode and self.text_editor.can_redo())
        
        logger.info(f"Mode switched to: {'Edit' if edit_mode else 'Read'}")
    
    def update_content_view(self):
        """Update content viewer with current chapter."""
        if self.book:
            chapter = self.book.get_chapter(self.navigator.current_chapter)
            if chapter:
                # Placeholder - would render actual content here
                self.content_viewer.setText(
                    f"Chapter {self.navigator.current_chapter + 1}\n"
                    f"{chapter.title}\n\n"
                    f"(Content rendering to be implemented)"
                )
    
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
    
    # Dialog methods
    def show_find_dialog(self):
        """Show find/search dialog."""
        QMessageBox.information(self, "Search", "Search dialog to be implemented")
    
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
