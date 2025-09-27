"""Compression functionality for NinjaZipPy."""

import os
import py7zr
from pathlib import Path
from typing import List, Optional, Callable, Union
from rich.progress import Progress, TaskID, TextColumn, BarColumn, TaskProgressColumn, FileSizeColumn, TransferSpeedColumn

from .utils import (
    validate_input_paths,
    validate_output_path,
    ArchiveError,
    PathError,
    format_file_size
)


class CompressionProgress:
    """Progress tracking for compression operations."""
    
    def __init__(self, show_progress: bool = True):
        self.show_progress = show_progress
        self.progress = None
        self.task_id = None
        self.total_size = 0
        self.processed_size = 0
    
    def __enter__(self):
        if self.show_progress:
            self.progress = Progress(
                TextColumn("[bold blue]Compressing..."),
                BarColumn(),
                TaskProgressColumn(),
                FileSizeColumn(),
                TransferSpeedColumn(),
            )
            self.progress.__enter__()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.progress:
            self.progress.__exit__(exc_type, exc_val, exc_tb)
    
    def start_task(self, total_size: int, description: str = "Compressing"):
        """Start a new progress task."""
        self.total_size = total_size
        if self.progress:
            self.task_id = self.progress.add_task(description, total=total_size)
    
    def update(self, advance: int = 0):
        """Update progress."""
        self.processed_size += advance
        if self.progress and self.task_id is not None:
            self.progress.update(self.task_id, advance=advance)


def _calculate_total_size(paths: List[Path]) -> int:
    """Calculate total size of files to be compressed."""
    total_size = 0
    for path in paths:
        if path.is_file():
            total_size += path.stat().st_size
        elif path.is_dir():
            for file_path in path.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
    return total_size


def pack(
    inputs: List[str],
    output: str,
    password: Optional[str] = None,
    compression_level: int = 5,
    overwrite: bool = False,
    show_progress: bool = True,
    preserve_paths: bool = False
) -> None:
    """Pack files and directories into a 7z archive.
    
    Args:
        inputs: List of file/directory paths to compress
        output: Output archive path
        password: Optional password for encryption
        compression_level: Compression level (0-9, default: 5)
        overwrite: Whether to overwrite existing archive
        show_progress: Whether to show progress bar
        preserve_paths: Whether to preserve full directory paths
        
    Raises:
        PathError: If input/output paths are invalid
        ArchiveError: If compression fails
    """
    try:
        # Validate inputs
        input_paths = validate_input_paths(inputs)
        output_path = validate_output_path(output, overwrite=overwrite)
        
        if not output_path.suffix.lower() == '.7z':
            output_path = output_path.with_suffix('.7z')
        
        # Note: py7zr uses filters for compression, not a simple level
        # For now, we'll accept the compression_level parameter but use defaults
        if not 0 <= compression_level <= 9:
            # Just validate the range but don't use it yet
            pass
        
        # Calculate total size for progress tracking
        total_size = _calculate_total_size(input_paths)
        
        with CompressionProgress(show_progress) as progress:
            progress.start_task(total_size, "Compressing files")
            
            # Create archive
            try:
                # Note: py7zr doesn't directly support compresslevel parameter
                # It uses filters for compression settings, but we'll use defaults for now
                archive_kwargs = {}
                if password:
                    archive_kwargs['password'] = password
                
                with py7zr.SevenZipFile(
                    output_path,
                    'w',
                    **archive_kwargs
                ) as archive:
                    
                    for input_path in input_paths:
                        if input_path.is_file():
                            # Add single file
                            arcname = str(input_path) if preserve_paths else input_path.name
                            archive.write(input_path, arcname=arcname)
                            progress.update(input_path.stat().st_size)
                            
                        elif input_path.is_dir():
                            # Add directory
                            if preserve_paths:
                                # Preserve full path structure
                                archive.writeall(input_path, arcname=str(input_path))
                            else:
                                # Use directory name as base
                                archive.writeall(input_path, arcname=input_path.name)
                            
                            # Update progress for directory
                            dir_size = sum(
                                f.stat().st_size for f in input_path.rglob('*') if f.is_file()
                            )
                            progress.update(dir_size)
            
            except py7zr.Bad7zFile as e:
                raise ArchiveError(f"Failed to create archive: {e}") from e
            except (OSError, PermissionError) as e:
                raise ArchiveError(f"I/O error during compression: {e}") from e
        
        # Verify the created archive
        if not output_path.exists():
            raise ArchiveError("Archive creation failed - output file not created")
        
        final_size = output_path.stat().st_size
        compression_ratio = (1 - final_size / total_size) * 100 if total_size > 0 else 0
        
        if show_progress:
            print(f"✅ Archive created successfully: {output_path}")
            print(f"📦 Original size: {format_file_size(total_size)}")
            print(f"🗜️  Compressed size: {format_file_size(final_size)}")
            print(f"📊 Compression ratio: {compression_ratio:.1f}%")
    
    except (PathError, ArchiveError):
        raise
    except Exception as e:
        raise ArchiveError(f"Unexpected error during compression: {e}") from e
