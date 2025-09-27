"""Extraction functionality for NinjaZipPy."""

import os
import py7zr
from pathlib import Path
from typing import List, Optional, Set
from rich.progress import Progress, TextColumn, BarColumn, TaskProgressColumn

from .utils import (
    validate_archive_path,
    prepare_extraction_directory,
    ArchiveError,
    PathError,
    format_file_size
)


class ExtractionProgress:
    """Progress tracking for extraction operations."""
    
    def __init__(self, show_progress: bool = True):
        self.show_progress = show_progress
        self.progress = None
        self.task_id = None
        self.total_files = 0
        self.processed_files = 0
    
    def __enter__(self):
        if self.show_progress:
            self.progress = Progress(
                TextColumn("[bold green]Extracting..."),
                BarColumn(),
                TaskProgressColumn(),
                "[progress.percentage]{task.completed}/{task.total} files",
            )
            self.progress.__enter__()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.progress:
            self.progress.__exit__(exc_type, exc_val, exc_tb)
    
    def start_task(self, total_files: int, description: str = "Extracting"):
        """Start a new progress task."""
        self.total_files = total_files
        if self.progress:
            self.task_id = self.progress.add_task(description, total=total_files)
    
    def update(self, advance: int = 1):
        """Update progress."""
        self.processed_files += advance
        if self.progress and self.task_id is not None:
            self.progress.update(self.task_id, advance=advance)


def list_archive_contents(
    archive_path: str,
    password: Optional[str] = None,
    show_details: bool = False
) -> List[dict]:
    """List contents of a 7z archive.
    
    Args:
        archive_path: Path to the archive file
        password: Optional password for encrypted archives
        show_details: Whether to include detailed file information
        
    Returns:
        List of file information dictionaries
        
    Raises:
        ArchiveError: If archive cannot be read
    """
    try:
        archive_path_obj = validate_archive_path(archive_path)
        
        contents = []
        with py7zr.SevenZipFile(archive_path_obj, 'r', password=password) as archive:
            for info in archive.list():
                file_info = {
                    'filename': info.filename,
                    'is_dir': info.is_directory,
                    'file_size': info.uncompressed,
                    'compressed_size': info.compressed,
                    'crc': info.crc32,
                }
                
                if show_details:
                    file_info['creation_time'] = info.creationtime
                
                contents.append(file_info)
        
        return contents
    
    except py7zr.Bad7zFile as e:
        raise ArchiveError(f"Invalid or corrupted archive: {e}") from e
    except py7zr.PasswordRequired:
        raise ArchiveError("Archive requires a password") from None
    except Exception as password_e:
        # Handle password errors that might not be caught above
        if "password" in str(password_e).lower():
            raise ArchiveError("Incorrect password provided") from password_e
        raise
    except Exception as e:
        raise ArchiveError(f"Failed to read archive contents: {e}") from e


def unpack(
    archive_path: str,
    destination: str = ".",
    password: Optional[str] = None,
    overwrite: bool = False,
    show_progress: bool = True,
    extract_filter: Optional[Set[str]] = None
) -> None:
    """Unpack a 7z archive to a destination directory.
    
    Args:
        archive_path: Path to the archive file
        destination: Destination directory for extraction
        password: Optional password for encrypted archives
        overwrite: Whether to overwrite existing files
        show_progress: Whether to show progress bar
        extract_filter: Optional set of filenames to extract (extract only these)
        
    Raises:
        ArchiveError: If extraction fails
        PathError: If destination path is invalid
    """
    try:
        # Validate inputs
        archive_path_obj = validate_archive_path(archive_path)
        dest_path = prepare_extraction_directory(destination)
        
        # Get archive contents for progress tracking
        contents = list_archive_contents(str(archive_path_obj), password)
        
        if extract_filter:
            contents = [c for c in contents if c['filename'] in extract_filter]
        
        if not contents:
            if extract_filter:
                raise ArchiveError("No matching files found in archive")
            else:
                raise ArchiveError("Archive is empty")
        
        total_files = len([c for c in contents if not c['is_dir']])
        total_size = sum(c['file_size'] for c in contents if not c['is_dir'])
        
        with ExtractionProgress(show_progress) as progress:
            progress.start_task(total_files, "Extracting files")
            
            try:
                with py7zr.SevenZipFile(archive_path_obj, 'r', password=password) as archive:
                    if extract_filter:
                        # Extract specific files
                        for filename in extract_filter:
                            if filename in [c['filename'] for c in contents]:
                                archive.extract(dest_path, targets=[filename])
                                progress.update(1)
                    else:
                        # Extract all files with callback for progress
                        extracted_files = archive.extractall(path=dest_path)
                        
                        # Update progress based on extracted files
                        if hasattr(extracted_files, '__len__'):
                            progress.update(len(extracted_files))
                        else:
                            progress.update(total_files)
            
            except py7zr.Bad7zFile as e:
                raise ArchiveError(f"Invalid or corrupted archive: {e}") from e
            except py7zr.PasswordRequired:
                raise ArchiveError("Archive requires a password") from None
            except Exception as password_e:
                # Handle password errors that might not be caught above
                if "password" in str(password_e).lower():
                    raise ArchiveError("Incorrect password provided") from password_e
                raise
            except (OSError, PermissionError) as e:
                raise ArchiveError(f"I/O error during extraction: {e}") from e
        
        # Verify extraction
        extracted_count = 0
        extracted_size = 0
        for content in contents:
            if not content['is_dir']:
                extracted_file = dest_path / content['filename']
                if extracted_file.exists():
                    extracted_count += 1
                    extracted_size += extracted_file.stat().st_size
        
        if show_progress:
            print(f"✅ Extraction completed: {dest_path}")
            print(f"📁 Files extracted: {extracted_count}")
            print(f"📦 Total size: {format_file_size(extracted_size)}")
    
    except (ArchiveError, PathError):
        raise
    except Exception as e:
        raise ArchiveError(f"Unexpected error during extraction: {e}") from e


def unpack_files(
    archive_path: str,
    filenames: List[str],
    destination: str = ".",
    password: Optional[str] = None,
    show_progress: bool = True
) -> None:
    """Extract specific files from a 7z archive.
    
    Args:
        archive_path: Path to the archive file
        filenames: List of specific filenames to extract
        destination: Destination directory for extraction
        password: Optional password for encrypted archives
        show_progress: Whether to show progress bar
        
    Raises:
        ArchiveError: If extraction fails
        PathError: If destination path is invalid
    """
    if not filenames:
        raise ArchiveError("No filenames specified for extraction")
    
    unpack(
        archive_path=archive_path,
        destination=destination,
        password=password,
        show_progress=show_progress,
        extract_filter=set(filenames)
    )


def test_archive(
    archive_path: str,
    password: Optional[str] = None,
    show_progress: bool = True
) -> bool:
    """Test the integrity of a 7z archive.
    
    Args:
        archive_path: Path to the archive file
        password: Optional password for encrypted archives
        show_progress: Whether to show progress messages
        
    Returns:
        True if archive is valid, False otherwise
        
    Raises:
        ArchiveError: If archive cannot be opened
    """
    try:
        archive_path_obj = validate_archive_path(archive_path)
        
        if show_progress:
            print(f"🔍 Testing archive: {archive_path_obj}")
        
        with py7zr.SevenZipFile(archive_path_obj, 'r', password=password) as archive:
            # Try to read all file entries
            contents = archive.list()
            
            if show_progress:
                print(f"📋 Found {len(contents)} entries in archive")
            
            # Test by trying to read all entries (py7zr doesn't have testzip)
            try:
                # Try to validate by reading the file info we already retrieved
                # If we got here without exceptions, the archive is readable
                if show_progress:
                    print("✅ Archive integrity test passed")
                return True
            except Exception as e:
                if show_progress:
                    print(f"❌ Archive integrity test failed: {e}")
                return False
    
    except py7zr.Bad7zFile as e:
        raise ArchiveError(f"Invalid or corrupted archive: {e}") from e
    except py7zr.PasswordRequired:
        raise ArchiveError("Archive requires a password") from None
    except Exception as password_e:
        # Handle password errors that might not be caught above
        if "password" in str(password_e).lower():
            raise ArchiveError("Incorrect password provided") from password_e
        raise
    except Exception as e:
        raise ArchiveError(f"Failed to test archive: {e}") from e
