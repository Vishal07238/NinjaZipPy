"""Test configuration and fixtures for NinjaZipPy."""

import pytest
import tempfile
import shutil
from pathlib import Path
from typing import Generator


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests."""
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_files(temp_dir: Path) -> Path:
    """Create sample files for testing."""
    # Create test files
    (temp_dir / "test1.txt").write_text("Hello, World!")
    (temp_dir / "test2.txt").write_text("This is a test file.")
    
    # Create a subdirectory with files
    sub_dir = temp_dir / "subdir"
    sub_dir.mkdir()
    (sub_dir / "nested.txt").write_text("Nested file content")
    (sub_dir / "data.json").write_text('{"key": "value"}')
    
    return temp_dir


@pytest.fixture
def sample_archive_path(temp_dir: Path) -> Path:
    """Get path for sample archive."""
    return temp_dir / "test_archive.7z"


@pytest.fixture
def extract_dir(temp_dir: Path) -> Path:
    """Create extraction directory."""
    extract_path = temp_dir / "extract"
    extract_path.mkdir()
    return extract_path