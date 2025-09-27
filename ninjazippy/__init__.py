"""NinjaZipPy - Fast and simple 7z archive management.

A Python package for creating and extracting 7z archives with a focus on
simplicity and performance. This is a minimal Python port of the bit7z C++ library.
"""

__version__ = "0.1.0"
__author__ = "Vishal Arkalwar"
__email__ = "vishalarkalwar2@gmail.com"
__license__ = "MIT"
__url__ = "https://github.com/yourusername/ninjazippy"

# Main API exports
from .compress import pack
from .extract import unpack, unpack_files, list_archive_contents, test_archive
from .utils import (
    NinjaZipPyError,
    ArchiveError,
    PathError,
    format_file_size
)

__all__ = [
    # Version info
    "__version__",
    "__author__",
    "__email__",
    "__license__",
    "__url__",
    
    # Main functions
    "pack",
    "unpack",
    "unpack_files",
    "list_archive_contents",
    "test_archive",
    
    # Exceptions
    "NinjaZipPyError",
    "ArchiveError",
    "PathError",
    
    # Utilities
    "format_file_size",
]


def create_archive(
    files: list,
    archive_path: str,
    password: str = None,
    compression_level: int = 5
) -> None:
    """Convenience function to create a 7z archive.
    
    Args:
        files: List of files/directories to compress
        archive_path: Output archive path
        password: Optional password for encryption
        compression_level: Compression level (0-9)
    """
    pack(
        inputs=files,
        output=archive_path,
        password=password,
        compression_level=compression_level,
        show_progress=False
    )


def extract_archive(
    archive_path: str,
    destination: str = ".",
    password: str = None
) -> None:
    """Convenience function to extract a 7z archive.
    
    Args:
        archive_path: Path to the archive
        destination: Destination directory
        password: Optional password for encrypted archives
    """
    unpack(
        archive_path=archive_path,
        destination=destination,
        password=password,
        show_progress=False
    )


def get_version() -> str:
    """Get the current version of NinjaZipPy.
    
    Returns:
        Version string
    """
    return __version__
