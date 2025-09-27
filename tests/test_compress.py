"""Tests for compression functionality."""

import pytest
from pathlib import Path
import py7zr

from ninjazippy.compress import pack, pack_files_only
from ninjazippy.utils import ArchiveError, PathError


class TestCompress:
    """Test compression functionality."""
    
    def test_basic_pack(self, sample_files: Path, sample_archive_path: Path):
        """Test basic archive creation."""
        # Get list of files to pack
        files_to_pack = [str(sample_files / "test1.txt"), str(sample_files / "test2.txt")]
        
        # Create archive
        pack(
            inputs=files_to_pack,
            output=str(sample_archive_path),
            show_progress=False
        )
        
        # Verify archive was created
        assert sample_archive_path.exists()
        assert sample_archive_path.stat().st_size > 0
        
        # Verify archive contents
        with py7zr.SevenZipFile(sample_archive_path, 'r') as archive:
            file_list = [info.filename for info in archive.list()]
            assert "test1.txt" in file_list
            assert "test2.txt" in file_list
    
    def test_pack_directory(self, sample_files: Path, sample_archive_path: Path):
        """Test packing an entire directory."""
        pack(
            inputs=[str(sample_files)],
            output=str(sample_archive_path),
            show_progress=False
        )
        
        # Verify archive was created
        assert sample_archive_path.exists()
        
        # Verify archive contents include subdirectory
        with py7zr.SevenZipFile(sample_archive_path, 'r') as archive:
            file_list = [info.filename for info in archive.list()]
            # Should contain files from the directory
            assert any("test1.txt" in name for name in file_list)
            assert any("test2.txt" in name for name in file_list)
            assert any("nested.txt" in name for name in file_list)
    
    def test_pack_with_password(self, sample_files: Path, sample_archive_path: Path):
        """Test creating password-protected archive."""
        password = "test_password_123"
        files_to_pack = [str(sample_files / "test1.txt")]
        
        pack(
            inputs=files_to_pack,
            output=str(sample_archive_path),
            password=password,
            show_progress=False
        )
        
        # Verify archive was created
        assert sample_archive_path.exists()
        
        # Verify password is required to open
        with pytest.raises(Exception):  # Should fail without password
            with py7zr.SevenZipFile(sample_archive_path, 'r') as archive:
                archive.list()
        
        # Should work with correct password
        with py7zr.SevenZipFile(sample_archive_path, 'r', password=password) as archive:
            file_list = [info.filename for info in archive.list()]
            assert len(file_list) > 0
    
    def test_pack_compression_levels(self, sample_files: Path, temp_dir: Path):
        """Test different compression levels."""
        test_file = str(sample_files / "test1.txt")
        
        # Create archives with different compression levels
        sizes = {}
        for level in [0, 5, 9]:  # Store, Normal, Ultra
            archive_path = temp_dir / f"test_level_{level}.7z"
            pack(
                inputs=[test_file],
                output=str(archive_path),
                compression_level=level,
                show_progress=False
            )
            sizes[level] = archive_path.stat().st_size
        
        # Level 0 (store) should be largest, level 9 (ultra) should be smallest
        # Note: For very small files, compression might not show significant difference
        assert sizes[0] >= sizes[5]  # Store >= Normal
    
    def test_pack_overwrite(self, sample_files: Path, sample_archive_path: Path):
        """Test overwrite functionality."""
        test_file = str(sample_files / "test1.txt")
        
        # Create initial archive
        pack(
            inputs=[test_file],
            output=str(sample_archive_path),
            show_progress=False
        )
        original_size = sample_archive_path.stat().st_size
        
        # Try to create again without overwrite (should fail)
        with pytest.raises(ArchiveError):
            pack(
                inputs=[test_file],
                output=str(sample_archive_path),
                overwrite=False,
                show_progress=False
            )
        
        # Create again with overwrite (should succeed)
        pack(
            inputs=[test_file],
            output=str(sample_archive_path),
            overwrite=True,
            show_progress=False
        )
        assert sample_archive_path.exists()
    
    def test_pack_nonexistent_files(self, temp_dir: Path):
        """Test packing nonexistent files."""
        nonexistent_file = str(temp_dir / "does_not_exist.txt")
        archive_path = temp_dir / "test.7z"
        
        with pytest.raises(PathError):
            pack(
                inputs=[nonexistent_file],
                output=str(archive_path),
                show_progress=False
            )
    
    def test_pack_empty_inputs(self, temp_dir: Path):
        """Test packing empty input list."""
        archive_path = temp_dir / "test.7z"
        
        with pytest.raises(PathError):
            pack(
                inputs=[],
                output=str(archive_path),
                show_progress=False
            )
    
    def test_pack_files_only(self, sample_files: Path, sample_archive_path: Path):
        """Test packing files only (no directories)."""
        # This should pack all files recursively but flatten structure
        pack_files_only(
            inputs=[str(sample_files)],
            output=str(sample_archive_path),
            show_progress=False
        )
        
        assert sample_archive_path.exists()
        
        # Verify all files are included
        with py7zr.SevenZipFile(sample_archive_path, 'r') as archive:
            file_list = [info.filename for info in archive.list()]
            # Should contain all files from directory and subdirectory
            assert len([f for f in file_list if not f.endswith('/')]) >= 4  # At least 4 files
    
    def test_invalid_compression_level(self, sample_files: Path, sample_archive_path: Path):
        """Test invalid compression level."""
        test_file = str(sample_files / "test1.txt")
        
        with pytest.raises(ArchiveError):
            pack(
                inputs=[test_file],
                output=str(sample_archive_path),
                compression_level=15,  # Invalid level
                show_progress=False
            )