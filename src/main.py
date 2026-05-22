"""Main entry point for EPUB Reader application."""

import sys
from pathlib import Path

# Add src directory to Python path to enable imports
src_dir = Path(__file__).parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from utils.logger import Logger
from utils.config import APP_NAME, APP_VERSION, ORGANIZATION_NAME, ORGANIZATION_DOMAIN
from ui.main_window import MainWindow


def main():
    """Main application entry point."""
    # Setup logging
    Logger.setup_logging()
    logger = Logger.get_logger(__name__)
    
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setOrganizationDomain(ORGANIZATION_DOMAIN)
    
    # Create main window
    main_window = MainWindow()
    
    # Check if a file was passed as command line argument
    if len(sys.argv) > 1:
        file_path = Path(sys.argv[1])
        if file_path.exists() and file_path.suffix.lower() == '.epub':
            logger.info(f"Opening file from command line: {file_path}")
            main_window.open_file(file_path)
    
    # Show window
    main_window.show()
    
    # Run application event loop
    exit_code = app.exec()
    
    logger.info(f"{APP_NAME} exited with code {exit_code}")
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
