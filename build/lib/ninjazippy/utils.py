"""Utility functions for NinjaZipPy."""

import os
from pathlib import Path
from typing import List


class ArchiveError(Exception):
    """Exception raised for archive-related errors."""
    pass


class PathError(Exception):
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
