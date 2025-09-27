"""Tests for extraction functionality."""

import pytest
from pathlib import Path
import py7zr

from ninjazippy.extract import unpack, unpack_files, list_archive_contents, test_archive
from ninjazippy.compress import pack
from ninjazippy.utils import ArchiveError, PathError


class TestExtract:
    """Test extraction functionality."""
    
    @pytest.fixture
    def sample_archive(self, sample_files: Path, sample_archive_path: Path) -> Path:
        """Create a sample archive for testing."""
        pack(
            inputs=[str(sample_files / "test1.txt"), str(sample_files / "test2.txt"), str(sample_files / "subdir")],
            output=str(sample_archive_path),
            show_progress=False
        )
        return sample_archive_path
    
    @pytest.fixture
    def password_archive(self, sample_files: Path, temp_dir: Path) -> tuple[Path, str]:
        """Create a password-protected archive for testing."""
        password = "test_password_123"
        archive_path = temp_dir / "password_protected.7z"
        pack(
            inputs=[str(sample_files / "test1.txt")],
            output=str(archive_path),
            password=password,
            show_progress=False
        )
        return archive_path, password
    
    def test_basic_unpack(self, sample_archive: Path, extract_dir: Path):
        """Test basic archive extraction."""
        unpack(
            archive_path=str(sample_archive),
            destination=str(extract_dir),
            show_progress=False
        )
        
        # Verify files were extracted
        assert (extract_dir / "test1.txt").exists()
        assert (extract_dir / "test2.txt").exists()
        
        # Verify content is correct
        assert (extract_dir / "test1.txt").read_text() == "Hello, World!"
        assert (extract_dir / "test2.txt").read_text() == "This is a test file."
    
    def test_unpack_with_password(self, password_archive: tuple[Path, str], extract_dir: Path):
        \"\"\"Test extracting password-protected archive.\"\"\"
        archive_path, password = password_archive
        
        # Should fail without password
        with pytest.raises(ArchiveError):
            unpack(
                archive_path=str(archive_path),
                destination=str(extract_dir),
                show_progress=False
            )
        
        # Should succeed with correct password
        unpack(
            archive_path=str(archive_path),
            destination=str(extract_dir),
            password=password,
            show_progress=False
        )
        
        assert (extract_dir / \"test1.txt\").exists()
        assert (extract_dir / \"test1.txt\").read_text() == \"Hello, World!\"
    
    def test_unpack_nonexistent_archive(self, temp_dir: Path, extract_dir: Path):
        \"\"\"Test extracting nonexistent archive.\"\"\"
        nonexistent_archive = temp_dir / \"does_not_exist.7z\"
        
        with pytest.raises(ArchiveError):
            unpack(
                archive_path=str(nonexistent_archive),
                destination=str(extract_dir),
                show_progress=False
            )
    
    def test_unpack_to_nonexistent_dir(self, sample_archive: Path, temp_dir: Path):
        \"\"\"Test extracting to nonexistent directory (should create it).\"\"\"
        extract_path = temp_dir / \"new_extract_dir\"
        
        unpack(
            archive_path=str(sample_archive),
            destination=str(extract_path),
            show_progress=False
        )
        
        # Directory should be created and files extracted
        assert extract_path.exists()
        assert (extract_path / \"test1.txt\").exists()
    
    def test_list_archive_contents(self, sample_archive: Path):
        \"\"\"Test listing archive contents.\"\"\"
        contents = list_archive_contents(
            archive_path=str(sample_archive),
            show_details=False
        )
        
        assert len(contents) > 0
        filenames = [item['filename'] for item in contents]
        
        # Should contain our test files
        assert any(\"test1.txt\" in name for name in filenames)
        assert any(\"test2.txt\" in name for name in filenames)
    
    def test_list_archive_with_details(self, sample_archive: Path):
        \"\"\"Test listing archive contents with details.\"\"\"
        contents = list_archive_contents(
            archive_path=str(sample_archive),
            show_details=True
        )
        
        assert len(contents) > 0
        
        # Check that details are included
        for item in contents:
            assert 'filename' in item
            assert 'is_dir' in item
            assert 'file_size' in item
    
    def test_list_password_protected_archive(self, password_archive: tuple[Path, str]):
        \"\"\"Test listing password-protected archive contents.\"\"\"
        archive_path, password = password_archive
        
        # Should fail without password
        with pytest.raises(ArchiveError):
            list_archive_contents(
                archive_path=str(archive_path),
                show_details=False
            )
        
        # Should succeed with password
        contents = list_archive_contents(
            archive_path=str(archive_path),
            password=password,
            show_details=False
        )
        
        assert len(contents) > 0
        filenames = [item['filename'] for item in contents]
        assert any(\"test1.txt\" in name for name in filenames)
    
    def test_unpack_specific_files(self, sample_archive: Path, extract_dir: Path):
        \"\"\"Test extracting specific files from archive.\"\"\"
        # First, get the list of files in the archive
        contents = list_archive_contents(str(sample_archive))
        test1_filename = None
        for item in contents:
            if \"test1.txt\" in item['filename']:
                test1_filename = item['filename']
                break
        
        assert test1_filename is not None
        
        # Extract only test1.txt
        unpack_files(
            archive_path=str(sample_archive),
            filenames=[test1_filename],
            destination=str(extract_dir),
            show_progress=False
        )
        
        # Should have test1.txt but not test2.txt
        extracted_files = list(extract_dir.rglob(\"*\"))
        extracted_names = [f.name for f in extracted_files if f.is_file()]
        
        assert \"test1.txt\" in extracted_names
        # test2.txt should not be extracted
        assert not any(\"test2.txt\" in name for name in extracted_names)
    
    def test_test_archive_valid(self, sample_archive: Path):
        \"\"\"Test testing a valid archive.\"\"\"
        result = test_archive(
            archive_path=str(sample_archive),
            show_progress=False
        )
        
        assert result is True
    
    def test_test_archive_invalid(self, temp_dir: Path):
        \"\"\"Test testing an invalid archive.\"\"\"
        # Create a fake archive file
        fake_archive = temp_dir / \"fake.7z\"
        fake_archive.write_text(\"This is not a real 7z file\")
        
        with pytest.raises(ArchiveError):
            test_archive(
                archive_path=str(fake_archive),
                show_progress=False
            )
    
    def test_test_password_protected_archive(self, password_archive: tuple[Path, str]):
        \"\"\"Test testing password-protected archive.\"\"\"
        archive_path, password = password_archive
        
        # Should fail without password
        with pytest.raises(ArchiveError):
            test_archive(
                archive_path=str(archive_path),
                show_progress=False
            )
        
        # Should succeed with password
        result = test_archive(
            archive_path=str(archive_path),
            password=password,
            show_progress=False
        )
        
        assert result is True
    
    def test_unpack_overwrite(self, sample_archive: Path, extract_dir: Path):
        \"\"\"Test overwrite functionality during extraction.\"\"\"
        # First extraction
        unpack(
            archive_path=str(sample_archive),
            destination=str(extract_dir),
            show_progress=False
        )
        
        # Modify extracted file
        modified_content = \"Modified content\"
        (extract_dir / \"test1.txt\").write_text(modified_content)
        
        # Extract again with overwrite=False (should not overwrite)
        unpack(
            archive_path=str(sample_archive),
            destination=str(extract_dir),
            overwrite=False,
            show_progress=False
        )
        
        # File should still have modified content
        assert (extract_dir / \"test1.txt\").read_text() == modified_content
        
        # Extract again with overwrite=True (should overwrite)
        unpack(
            archive_path=str(sample_archive),
            destination=str(extract_dir),
            overwrite=True,
            show_progress=False
        )
        
        # File should have original content
        assert (extract_dir / \"test1.txt\").read_text() == \"Hello, World!\"
    
    def test_unsupported_archive_format(self, temp_dir: Path, extract_dir: Path):
        \"\"\"Test handling unsupported archive formats.\"\"\"
        # Create a file with unsupported extension
        unsupported_archive = temp_dir / \"test.rar\"
        unsupported_archive.write_bytes(b\"fake rar content\")
        
        with pytest.raises(ArchiveError):
            unpack(
                archive_path=str(unsupported_archive),
                destination=str(extract_dir),
                show_progress=False
            )