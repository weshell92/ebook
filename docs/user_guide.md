# EPUB Reader User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Opening Books](#opening-books)
3. [Reading Features](#reading-features)
4. [Editing Features](#editing-features)
5. [Navigation](#navigation)
6. [Customization](#customization)
7. [Search](#search)
8. [Keyboard Shortcuts](#keyboard-shortcuts)
9. [Troubleshooting](#troubleshooting)

## Getting Started

### Installation

1. Ensure you have Python 3.10 or higher installed
2. Clone or download the repository
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### First Launch

Run the application:
```bash
python src/main.py
```

Or open an EPUB file directly:
```bash
python src/main.py path/to/book.epub
```

## Opening Books

### From File Menu
1. Click **File > Open** (or press `Ctrl+O`)
2. Browse to your EPUB file
3. Select the file and click **Open**

### From Command Line
Pass the EPUB file path as an argument:
```bash
python src/main.py "C:\Books\MyBook.epub"
```

### Recent Files
- Access recently opened books from **File > Recent Files**
- The application remembers your last reading position

## Reading Features

### Reading Modes

The application supports three reading modes:

1. **Adaptive Mode** (Default)
   - Content reflows to fit window size
   - Best for continuous reading
   - Automatically adjusts to window resizing

2. **Single Page Mode**
   - Displays one page at a time
   - Fixed page boundaries
   - Similar to traditional book reading

3. **Double Page Mode**
   - Displays two pages side-by-side
   - Mimics an open book
   - Best for larger screens

Change mode from the toolbar: **Reading Mode** dropdown

### Visual Themes

Choose from 5 visual themes:

| Theme | Description | Best For |
|-------|-------------|----------|
| **Default** | Original EPUB styling | Preserving author's intent |
| **Day** | White background, black text | Daytime reading |
| **Night** | Dark background, light text | Reading in low light |
| **Eye Protection** | Green-tinted background | Reducing eye strain |
| **Parchment** | Sepia-toned background | Comfortable long reading |

Change theme from the toolbar: **Theme** dropdown

### Font Selection

Available fonts:
- **Auto**: Uses the book's original font
- **SimHei (黑体)**: Chinese sans-serif font
- **SimSun (宋体)**: Chinese serif font
- **YouYuan (幼圆)**: Rounded Chinese font
- **KaiTi (楷体)**: Chinese calligraphic font
- **Microsoft YaHei (微软雅黑)**: Modern Chinese font

Change font from the toolbar: **Font** dropdown

### Zoom Controls

- **Zoom In**: Click `A+` button or press `Ctrl++`
- **Zoom Out**: Click `A-` button or press `Ctrl+-`
- **Zoom Range**: 50% to 200%
- Zoom level is saved automatically

## Editing Features

### Switching to Edit Mode

1. Click the **编辑 (Edit)** button in the toolbar
2. The content becomes editable
3. A dashed border appears around editable content

### Editing Text

In Edit mode:
- Click anywhere in the text to place cursor
- Type to insert text
- Select and delete to remove text
- All standard text editing operations work

### Undo/Redo

- **Undo**: Press `Ctrl+Z` or click **Edit > Undo**
- **Redo**: Press `Ctrl+Y` or click **Edit > Redo**
- Edit history is maintained for the session

### Annotations and Highlights

**To add an annotation:**
1. Enter Edit mode
2. Select the text you want to annotate
3. Right-click and choose **Add Annotation**
4. Enter your note and click **Save**

**To view annotations:**
- Click **Tools > View Annotations**
- Annotations are listed with the highlighted text

**To delete an annotation:**
- Right-click the annotation and choose **Delete**

### Editing Metadata

1. Click **Tools > Edit Metadata**
2. Modify fields:
   - Title
   - Author
   - Publisher
   - Language
   - Description
3. Click **OK** to save changes

### Saving Changes

- **Save**: Press `Ctrl+S` or click **File > Save**
  - Overwrites the original file
- **Save As**: Press `Ctrl+Shift+S` or click **File > Save As**
  - Creates a new EPUB file with your changes

## Navigation

### Page Navigation

**Using Buttons:**
- **|◄** First page
- **◄** Previous page
- **►** Next page
- **►|** Last page

**Using Keyboard:**
- `Page Up` or `Arrow Up`: Previous page
- `Page Down` or `Arrow Down`: Next page
- `Home`: First page
- `End`: Last page

### Progress Bar

The progress bar at the bottom shows your reading position:
- **Click** anywhere on the bar to jump to that position
- **Drag** the slider to seek through the book
- Percentage is displayed next to the bar

### Table of Contents

The left panel shows the book's table of contents:
- Click any chapter to jump to it
- Bookmarked chapters show a bookmark icon
- Current chapter is highlighted

### Bookmarks

**To add a bookmark:**
1. Navigate to the page you want to bookmark
2. Right-click in the TOC panel
3. Select **Add Bookmark**

**To use bookmarks:**
- Bookmarked chapters appear in the TOC with an icon
- Click a bookmark to jump to that location

## Customization

### Window Layout

- Drag the splitter between TOC and content to resize panels
- Window size and position are saved automatically
- Maximize window for full-screen reading

### Preferences

Access preferences from **Edit > Preferences**:

**General Tab:**
- Default theme
- Default font
- Default zoom level
- Recent files limit

**Reading Tab:**
- Default reading mode
- Auto-save reading position
- Show page numbers
- Progress bar style

**Advanced Tab:**
- Cache size
- Lazy loading settings
- Log level

## Search

### Basic Search

1. Click the **🔍 Search** button or press `Ctrl+F`
2. Enter your search query
3. Click **Find** to search

### Search Options

- **Case Sensitive**: Match exact letter case
- **Whole Word**: Match complete words only

### Navigating Results

- **Next**: Jump to next match (`F3`)
- **Previous**: Jump to previous match (`Shift+F3`)
- **Result count** displayed in the search dialog
- Matches are highlighted in yellow

### Cross-Chapter Search

Search spans all chapters automatically:
- Results show chapter name
- Click a result to jump to that location
- Context is displayed around each match

## Keyboard Shortcuts

### File Operations
- `Ctrl+O`: Open file
- `Ctrl+S`: Save file
- `Ctrl+Shift+S`: Save As
- `Ctrl+Q`: Quit application

### Editing
- `Ctrl+Z`: Undo
- `Ctrl+Y`: Redo
- `Ctrl+F`: Find/Search
- `F3`: Find Next
- `Shift+F3`: Find Previous

### Navigation
- `Page Up` / `Arrow Up`: Previous page
- `Page Down` / `Arrow Down`: Next page
- `Home`: First page
- `End`: Last page

### View
- `Ctrl++`: Zoom in
- `Ctrl+-`: Zoom out
- `Ctrl+0`: Reset zoom

## Troubleshooting

### Application Won't Start

**Problem**: Error messages on startup

**Solutions**:
1. Check Python version: `python --version` (must be 3.10+)
2. Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`
3. Check logs in `~/.epub_reader/logs/epub_reader.log`

### EPUB File Won't Open

**Problem**: "Failed to load EPUB file" error

**Solutions**:
1. Verify the file is a valid EPUB (not corrupted)
2. Check file size (must be under 100MB by default)
3. Try opening the EPUB in another reader to confirm validity
4. Check file permissions (must have read access)

### Content Not Displaying

**Problem**: Blank content area

**Solutions**:
1. Check if the chapter has content
2. Try a different theme
3. Reset zoom level to 100%
4. Check console for JavaScript errors

### Fonts Not Showing Correctly

**Problem**: Text displays in wrong font or boxes appear

**Solutions**:
1. Select a different font from the toolbar
2. Install missing system fonts
3. Use "Auto" font to use the book's original font

### Edits Not Saving

**Problem**: Changes lost after reopening

**Solutions**:
1. Ensure you saved the file (Ctrl+S)
2. Check you have write permission to the file
3. Switch to Edit mode before making changes
4. Check file wasn't opened as read-only

### Search Not Finding Results

**Problem**: Search returns no matches

**Solutions**:
1. Check spelling of search query
2. Try disabling "Case Sensitive" option
3. Try disabling "Whole Word" option
4. Ensure you're searching in the correct book

### Performance Issues

**Problem**: Application is slow or freezing

**Solutions**:
1. Close and reopen the application
2. Reduce cache size in preferences
3. Disable lazy loading for smaller books
4. Check available system memory
5. Try a smaller EPUB file to isolate the issue

## Tips and Tricks

1. **Quick Theme Switch**: Use toolbar dropdown to quickly change themes based on lighting conditions

2. **Keyboard Navigation**: Learn keyboard shortcuts for faster navigation

3. **Bookmark Important Pages**: Use bookmarks to mark pages you want to return to

4. **Reading Position**: Your reading position is automatically saved when you close a book

5. **Multiple Books**: The application remembers settings for each book individually

6. **Custom Zoom**: Find your comfortable zoom level and it will be remembered

7. **Search History**: Recent searches are saved in the search dialog

8. **Export Notes**: Save annotations separately before editing the EPUB

## Support

For issues not covered in this guide:
- Check the GitHub issues page
- Review the logs in `~/.epub_reader/logs/`
- Report bugs with detailed steps to reproduce

## License

[License information to be added]
