"""Utility functions for NinjaZipPy."""

import os
import sys
from pathlib import Path
from typing import List, Optional
from getpass import getpass


class NinjaZipPyError(Exception):
    """Base exception class for NinjaZipPy errors."""
    pass


class ArchiveError(NinjaZipPyError):
    """Exception raised for archive-related errors."""
    pass


class PathError(NinjaZipPyError):
    """Exception raised for path-related errors."""
    pass


def validate_input_paths(inputs: List[str]) -> List[Path]:
    """Validate and convert input paths to Path objects.
    
    Args:
        inputs: List of input path strings
        
    Returns:
        List of validated Path objects
        
    Raises:
        PathError: If any path doesn't exist
    """
    paths = []
    for inp in inputs:
        path = Path(inp)
        if not path.exists():
            raise PathError(f"Path does not exist: {inp}")
        paths.append(path)
    return paths


def validate_output_path(output: str, overwrite: bool = False) -> Path:
    """Validate output path.
    
    Args:
        output: Output path string
        overwrite: Whether to allow overwriting existing files
        
    Returns:
        Validated Path object
        
    Raises:
        PathError: If path exists and overwrite is False
    """
    path = Path(output)
    if path.exists() and not overwrite:
        raise PathError(f"Output path already exists: {output}")
    return path


def validate_archive_path(archive_path: str) -> Path:
    """Validate archive path for extraction.
    
    Args:
        archive_path: Path to archive file
        
    Returns:
        Validated Path object
        
    Raises:
        ArchiveError: If archive doesn't exist or isn't readable
    """
    path = Path(archive_path).resolve()
    
    if not path.exists():
        raise ArchiveError(f"Archive file does not exist: {path}")
    
    if not path.is_file():
        raise ArchiveError(f"Archive path is not a file: {path}")
    
    if not path.suffix.lower() in ['.7z', '.zip']:
        raise ArchiveError(f"Unsupported archive format: {path.suffix}")
    
    return path


def prepare_extraction_directory(dest_path: str) -> Path:
    """Prepare and validate extraction destination directory.
    
    Args:
        dest_path: Destination directory path
        
    Returns:
        Validated Path object
        
    Raises:
        PathError: If directory cannot be created or accessed
    """
    path = Path(dest_path).resolve()
    
    try:
        path.mkdir(parents=True, exist_ok=True)
    except (OSError, PermissionError) as e:
        raise PathError(f"Cannot create destination directory: {path}") from e
    
    if not os.access(path, os.W_OK):
        raise PathError(f"No write permission for destination: {path}")
    
    return path


def get_password(prompt: str = "Enter password: ") -> Optional[str]:
    """Securely get password from user input.
    
    Args:
        prompt: Password prompt message
        
    Returns:
        Password string or None if cancelled
    """
    try:
        password = getpass(prompt)
        return password if password else None
    except (KeyboardInterrupt, EOFError):
        print("\nPassword input cancelled.")
        return None


def is_interactive() -> bool:
    """Check if running in an interactive terminal.
    
    Returns:
        True if interactive, False otherwise
    """
    return hasattr(sys, 'ps1') or sys.stdin.isatty()


def format_file_size(size: int) -> str:
    """Format file size in human-readable format.
    
    Args:
        size: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size == 0:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
