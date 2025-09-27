"""Tests for the main API functionality."""

import pytest
from pathlib import Path

import ninjazippy
from ninjazippy import create_archive, extract_archive, get_version
from ninjazippy.utils import ArchiveError, PathError


class TestAPI:
    """Test the main API functionality."""
    
    def test_version(self):
        """Test version information."""
        version = get_version()
        assert version == "0.1.0"
        assert ninjazippy.__version__ == "0.1.0"
    
    def test_create_archive_simple(self, sample_files: Path, temp_dir: Path):
        """Test simple archive creation via convenience function."""
        archive_path = temp_dir / "api_test.7z"
        files_to_pack = [str(sample_files / "test1.txt"), str(sample_files / "test2.txt")]
        
        create_archive(
            files=files_to_pack,
            archive_path=str(archive_path)
        )
        
        assert archive_path.exists()
        assert archive_path.stat().st_size > 0
    
    def test_extract_archive_simple(self, sample_files: Path, temp_dir: Path):
        """Test simple archive extraction via convenience function."""
        # First create an archive
        archive_path = temp_dir / "api_test.7z"
        extract_dir = temp_dir / "extract"
        files_to_pack = [str(sample_files / "test1.txt")]
        
        create_archive(
            files=files_to_pack,
            archive_path=str(archive_path)
        )
        
        # Then extract it
        extract_archive(
            archive_path=str(archive_path),
            destination=str(extract_dir)
        )
        
        assert extract_dir.exists()
        assert (extract_dir / "test1.txt").exists()
        assert (extract_dir / "test1.txt").read_text() == "Hello, World!"
    
    def test_create_archive_with_password(self, sample_files: Path, temp_dir: Path):
        """Test creating password-protected archive via convenience function."""
        archive_path = temp_dir / "api_test_password.7z"
        password = "test_password"
        files_to_pack = [str(sample_files / "test1.txt")]
        
        create_archive(
            files=files_to_pack,
            archive_path=str(archive_path),
            password=password,
            compression_level=9
        )
        
        assert archive_path.exists()
        
        # Extract with password
        extract_dir = temp_dir / "extract_password"
        extract_archive(
            archive_path=str(archive_path),
            destination=str(extract_dir),
            password=password
        )
        
        assert (extract_dir / "test1.txt").exists()
    
    def test_module_exports(self):
        """Test that all expected functions are exported."""
        # Test main functions
        assert hasattr(ninjazippy, 'pack')
        assert hasattr(ninjazippy, 'unpack')
        assert hasattr(ninjazippy, 'create_archive')
        assert hasattr(ninjazippy, 'extract_archive')
        assert hasattr(ninjazippy, 'get_version')
        
        # Test exceptions
        assert hasattr(ninjazippy, 'ArchiveError')
        assert hasattr(ninjazippy, 'PathError')
        assert hasattr(ninjazippy, 'NinjaZipPyError')
        
        # Test utilities
        assert hasattr(ninjazippy, 'format_file_size')
    
    def test_format_file_size(self):
        """Test file size formatting utility."""
        from ninjazippy.utils import format_file_size
        
        assert format_file_size(0) == "0 B"
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(1048576) == "1.0 MB"
        assert format_file_size(1073741824) == "1.0 GB"
    
    def test_exceptions_inheritance(self):
        """Test exception class inheritance."""
        from ninjazippy.utils import NinjaZipPyError, ArchiveError, PathError
        
        # Test inheritance
        assert issubclass(ArchiveError, NinjaZipPyError)
        assert issubclass(PathError, NinjaZipPyError)
        assert issubclass(NinjaZipPyError, Exception)
        
        # Test instantiation
        base_error = NinjaZipPyError("Base error")
        archive_error = ArchiveError("Archive error")
        path_error = PathError("Path error")
        
        assert str(base_error) == "Base error"
        assert str(archive_error) == "Archive error"
        assert str(path_error) == "Path error"
    
    def test_invalid_inputs(self, temp_dir: Path):
        """Test API with invalid inputs."""
        # Test with nonexistent files
        with pytest.raises(PathError):
            create_archive(
                files=["nonexistent_file.txt"],
                archive_path=str(temp_dir / "test.7z")
            )
        
        # Test with empty file list
        with pytest.raises(PathError):
            create_archive(
                files=[],
                archive_path=str(temp_dir / "test.7z")
            )
        
        # Test extracting nonexistent archive
        with pytest.raises(ArchiveError):
            extract_archive(
                archive_path=str(temp_dir / "nonexistent.7z"),
                destination=str(temp_dir / "extract")
            )