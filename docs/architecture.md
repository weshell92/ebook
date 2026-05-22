# EPUB Reader Architecture

## Overview

The EPUB Reader application follows a Model-View-Controller (MVC) architecture pattern adapted for PyQt6. This document describes the system architecture, component relationships, and design decisions.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────┐
│                   Presentation Layer                 │
│  ┌────────────┐  ┌──────────────┐  ┌────────────┐  │
│  │ MainWindow │  │   Dialogs    │  │  Widgets   │  │
│  └────────────┘  └──────────────┘  └────────────┘  │
└───────────────────────┬─────────────────────────────┘
                        │
        ┌───────────────┴───────────────┐
        │      Application Layer        │
        │  ┌────────────────────────┐   │
        │  │   Event Handlers       │   │
        │  │   Business Logic       │   │
        │  └────────────────────────┘   │
        └───────────────┬───────────────┘
                        │
    ┌───────────────────┼───────────────────┐
    │                   │                   │
┌───▼────────┐    ┌────▼──────┐    ┌──────▼────┐
│   Core     │    │ Settings  │    │  Search   │
│  Modules   │    │  Manager  │    │  Engine   │
└────────────┘    └───────────┘    └───────────┘
     │
     ├─── EPUB Manager (parsing, loading, saving)
     ├─── Renderer (theming, content styling)
     ├─── Navigation (page/chapter tracking)
     └─── Editor (text editing, annotations)
```

## Component Details

### Core Layer

#### EPUB Manager
- **Purpose**: Parse, load, and save EPUB files
- **Key Classes**: `EPUBBook`, `EPUBChapter`
- **Dependencies**: ebooklib, BeautifulSoup
- **Responsibilities**:
  - Read EPUB structure (spine, TOC, metadata)
  - Extract chapters and resources
  - Save modified EPUB files
  - Validate EPUB integrity

#### Content Renderer
- **Purpose**: Render HTML content with theming
- **Key Classes**: `ContentRenderer`, `ThemeManager`
- **Dependencies**: None (pure CSS/HTML generation)
- **Responsibilities**:
  - Apply visual themes (5 themes supported)
  - Inject custom CSS for fonts and zoom
  - Generate styled HTML for display

#### Navigation Manager
- **Purpose**: Track and control reading position
- **Key Classes**: `NavigationManager`, `TOCItem`
- **Responsibilities**:
  - Maintain current chapter/page position
  - Calculate reading progress
  - Handle page navigation (next, prev, goto)
  - Manage table of contents structure

#### Editor
- **Purpose**: Enable content editing and annotations
- **Key Classes**: `TextEditor`, `AnnotationManager`, `MetadataEditor`
- **Responsibilities**:
  - Track editing history (undo/redo)
  - Manage annotations and highlights
  - Edit EPUB metadata
  - Sanitize user-edited HTML

#### Settings Manager
- **Purpose**: Persist user preferences
- **Key Classes**: `SettingsManager`, `ReadingHistory`
- **Storage**: SQLite database
- **Responsibilities**:
  - Save/load application settings
  - Track reading history and positions
  - Manage bookmarks and annotations
  - Store recent files list

#### Search Engine
- **Purpose**: Full-text search functionality
- **Key Classes**: `SearchEngine`, `SearchResult`
- **Responsibilities**:
  - Search across all chapters
  - Support case-sensitive and whole-word search
  - Navigate through search results
  - Highlight matches in content

### UI Layer

#### MainWindow
- **Purpose**: Primary application window
- **Components**:
  - Menu bar (File, Edit, View, Tools, Help)
  - Toolbar (mode switcher, theme, font, zoom, search)
  - Splitter (TOC panel + content viewer)
  - Status bar (page navigation, progress)
- **Responsibilities**:
  - Coordinate between UI and core modules
  - Handle user interactions
  - Manage application state

#### TOC Widget
- **Purpose**: Display table of contents
- **Type**: QTreeView
- **Features**: Hierarchical navigation, bookmark indicators

#### Content Viewer
- **Purpose**: Display EPUB content
- **Type**: QWebEngineView (Chromium-based)
- **Features**: HTML rendering, JavaScript support for editing

### Utility Layer

- **Config**: Application constants and settings
- **Logger**: Centralized logging system
- **File Utils**: File operations and validation
- **Validators**: Input validation and sanitization

## Data Flow

### Opening an EPUB File

1. User selects file through File > Open
2. MainWindow calls EPUBManager.parse_epub()
3. EPUBManager extracts structure, chapters, TOC
4. NavigationManager initialized with chapter count
5. ReadingHistory checks for saved position
6. MainWindow updates UI with book info
7. ContentRenderer generates styled HTML for first chapter
8. ContentViewer displays rendered content

### Navigating Pages

1. User clicks "Next Page" button
2. MainWindow.next_page() called
3. NavigationManager.next_page() updates position
4. MainWindow.update_content_view() called
5. Current chapter retrieved from EPUBBook
6. ContentRenderer applies theme/font/zoom
7. Styled HTML loaded into ContentViewer
8. Status bar updated with new position

### Editing Content

1. User switches to Edit mode
2. MainWindow.set_mode(True) called
3. JavaScript injected to enable contenteditable
4. User modifies content in ContentViewer
5. On save, edited HTML extracted via JavaScript
6. HTML sanitized and validated
7. EPUBBook.update_chapter() called
8. Edit recorded in TextEditor undo stack
9. EPUBManager.save() writes modified EPUB

## Design Decisions

### Why PyQt6?
- Cross-platform support (Windows, macOS, Linux)
- QWebEngineView provides full HTML/CSS/JS rendering
- Mature, well-documented framework
- Professional-looking widgets

### Why QWebEngineView?
- Chromium-based renderer supports modern HTML/CSS
- JavaScript injection enables edit mode without custom text editor
- Handles complex EPUB styling correctly
- Good performance for large documents

### Why SQLite?
- Embedded database, no server required
- Structured storage for settings and annotations
- Supports querying and indexing
- Cross-platform compatibility

### Why Lazy Loading?
- Large EPUBs (1000+ pages) would consume too much memory
- Load current chapter + adjacent chapters only
- Cache rendered pages for performance
- Smooth user experience even with large files

## Extension Points

### Adding New Themes
1. Add theme CSS in `ThemeManager.THEME_CSS`
2. Update `THEMES` dict in config
3. Theme automatically available in UI selector

### Adding New Fonts
1. Update `FONTS` and `FONT_MAPPINGS` in config
2. Font automatically available in UI selector
3. Cross-platform fallbacks handled automatically

### Adding New Export Formats
1. Create new exporter module in `core/`
2. Implement export logic using existing EPUBBook data
3. Add menu item in MainWindow
4. Wire up to exporter

## Performance Considerations

- **Lazy Loading**: Only load visible + adjacent chapters
- **Content Caching**: Cache rendered HTML to avoid re-rendering
- **Async Operations**: Use Qt signals/slots for non-blocking UI
- **Database Indexing**: Index reading_history and bookmarks tables
- **Image Optimization**: Resize large images before display

## Security Considerations

- **HTML Sanitization**: Strip script tags and event handlers from user edits
- **File Validation**: Check EPUB integrity before loading
- **Path Validation**: Prevent directory traversal attacks
- **Input Validation**: Validate all user inputs
- **SQL Injection**: Use parameterized queries for database

## Future Enhancements

- PDF/MOBI support via additional parsers
- Cloud synchronization for reading positions
- Text-to-speech integration
- Dictionary/translation features
- Online library integration
- Collaborative annotations
- Export to other formats (PDF, TXT, HTML)
