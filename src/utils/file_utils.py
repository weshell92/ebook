"""File operation utilities."""

import os
import shutil
import hashlib
from pathlib import Path
from typing import Optional, List
from slugify import slugify

from .logger import get_logger

logger = get_logger(__name__)


def ensure_dir(directory: Path) -> bool:
    """
    Ensure a directory exists, create it if it doesn't.
    
    Args:
        directory: Path to the directory
        
    Returns:
        True if directory exists or was created successfully
    """
    try:
        directory.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Failed to create directory {directory}: {e}")
        return False


def safe_filename(filename: str, max_length: int = 255) -> str:
    """
    Convert a string to a safe filename.
    
    Args:
        filename: Original filename
        max_length: Maximum filename length
        
    Returns:
        Safe filename string
    """
    # Use slugify to create a safe filename
    safe_name = slugify(filename, max_length=max_length)
    
    # If slugify returns empty string, use a default
    if not safe_name:
        safe_name = "unnamed"
    
    return safe_name


def get_file_hash(file_path: Path, algorithm: str = 'md5') -> Optional[str]:
    """
    Calculate hash of a file.
    
    Args:
        file_path: Path to the file
        algorithm: Hash algorithm (md5, sha1, sha256)
        
    Returns:
        Hex digest of the hash, or None if failed
    """
    try:
        hash_obj = hashlib.new(algorithm)
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    except Exception as e:
        logger.error(f"Failed to calculate hash for {file_path}: {e}")
        return None


def get_file_size_mb(file_path: Path) -> float:
    """
    Get file size in megabytes.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File size in MB
    """
    try:
        size_bytes = file_path.stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception as e:
        logger.error(f"Failed to get file size for {file_path}: {e}")
        return 0.0


def copy_file(source: Path, destination: Path, overwrite: bool = False) -> bool:
    """
    Copy a file from source to destination.
    
    Args:
        source: Source file path
        destination: Destination file path
        overwrite: Whether to overwrite existing file
        
    Returns:
        True if copy was successful
    """
    try:
        if destination.exists() and not overwrite:
            logger.warning(f"Destination file exists and overwrite=False: {destination}")
            return False
        
        # Ensure destination directory exists
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(source, destination)
        logger.debug(f"Copied file: {source} -> {destination}")
        return True
    except Exception as e:
        logger.error(f"Failed to copy file {source} to {destination}: {e}")
        return False


def list_files_recursive(directory: Path, extensions: Optional[List[str]] = None) -> List[Path]:
    """
    List all files in a directory recursively.
    
    Args:
        directory: Directory to search
        extensions: List of file extensions to filter (e.g., ['.epub', '.pdf'])
        
    Returns:
        List of file paths
    """
    files = []
    try:
        for item in directory.rglob('*'):
            if item.is_file():
                if extensions is None or item.suffix.lower() in extensions:
                    files.append(item)
    except Exception as e:
        logger.error(f"Failed to list files in {directory}: {e}")
    
    return files


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: File size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"
