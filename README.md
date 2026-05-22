# EPUB Reader with Editing Capabilities

A feature-rich, cross-platform EPUB reader built with Python and PyQt6 that supports reading, editing, and customizing your e-books.

## Features

### Reading Features
- 📚 Support for EPUB 2.0 and 3.0 formats
- 📑 Interactive table of contents with hierarchical navigation
- 🎨 5 reading themes (Default, Day, Night, Eye-protection, Parchment)
- 📖 3 reading modes (Adaptive, Single-page, Double-page)
- 🔤 Multiple font options (Auto, SimHei, SimSun, YouYuan, KaiTi)
- 🔍 Full-text search across entire book
- ➕➖ Zoom in/out functionality
- 📍 Bookmarks and reading progress tracking
- ⏮️⏭️ Page navigation with first/last/previous/next

### Editing Features
- ✏️ Edit text content directly
- 📝 Add annotations and highlights
- 📊 Edit book metadata (title, author, etc.)
- 💾 Save modified EPUB files
- ↩️ Undo/redo support

### User Experience
- 💾 Persistent preferences and reading positions
- ⌨️ Keyboard shortcuts for common actions
- 🖥️ Cross-platform support (Windows, macOS, Linux)
- 🎯 Progress bar with drag-to-seek

## Installation

### Prerequisites
- Python 3.10 or higher

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd ebook
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

### Development Setup

For development, install additional dependencies:
```bash
pip install -r requirements-dev.txt
```

## Usage

Run the application:
```bash
python src/main.py
```

Or with a specific EPUB file:
```bash
python src/main.py path/to/book.epub
```

## Project Structure

```
ebook/
├── src/
│   ├── main.py              # Application entry point
│   ├── core/                # Core business logic
│   ├── ui/                  # User interface components
│   ├── utils/               # Utility functions
│   └── resources/           # Icons, styles, themes
├── tests/                   # Unit tests
├── docs/                    # Documentation
└── requirements.txt         # Dependencies
```

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
isort src/
```

### Linting
```bash
flake8 src/
```

## Building

To create a standalone executable:
```bash
pyinstaller src/main.py --name EPUBReader --windowed
```

## License

[To be determined]

## Contributing

Contributions are welcome! Please read the contributing guidelines before submitting pull requests.

## Acknowledgments

- Built with [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- EPUB parsing powered by [ebooklib](https://github.com/aerkalov/ebooklib)
- HTML parsing with [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
