"""Tests for CLI functionality."""

import pytest
import subprocess
import sys
from pathlib import Path


class TestCLI:
    """Test CLI functionality."""
    
    def test_cli_help(self):
        """Test that CLI help works."""
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "--help"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent
        )
        
        assert result.returncode == 0
        assert "NinjaZipPy" in result.stdout
        assert "pack" in result.stdout
        assert "unpack" in result.stdout
    
    def test_cli_version(self):
        """Test that CLI version works."""
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "--version"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent
        )
        
        assert result.returncode == 0
        assert "0.1.0" in result.stdout
    
    def test_cli_pack_help(self):
        """Test pack command help."""
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "pack", "--help"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent
        )
        
        assert result.returncode == 0
        assert "Pack files" in result.stdout
        assert "--output" in result.stdout
    
    def test_cli_unpack_help(self):
        """Test unpack command help."""
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "unpack", "--help"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent
        )
        
        assert result.returncode == 0
        assert "Unpack" in result.stdout
        assert "--destination" in result.stdout
    
    def test_cli_pack_basic(self, sample_files: Path, temp_dir: Path):
        """Test basic pack operation via CLI."""
        archive_path = temp_dir / "cli_test.7z"
        test_file = sample_files / "test1.txt"
        
        result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "pack",
            str(test_file),
            "-o", str(archive_path),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        # Should succeed
        assert result.returncode == 0
        assert archive_path.exists()
    
    def test_cli_unpack_basic(self, sample_files: Path, temp_dir: Path):
        """Test basic unpack operation via CLI."""
        # First create an archive
        archive_path = temp_dir / "cli_test.7z"
        extract_dir = temp_dir / "extract"
        extract_dir.mkdir()
        
        test_file = sample_files / "test1.txt"
        
        # Create archive via CLI
        pack_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "pack",
            str(test_file),
            "-o", str(archive_path),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert pack_result.returncode == 0
        
        # Extract via CLI
        unpack_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "unpack",
            str(archive_path),
            "-d", str(extract_dir),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert unpack_result.returncode == 0
        assert (extract_dir / "test1.txt").exists()
    
    def test_cli_list_basic(self, sample_files: Path, temp_dir: Path):
        """Test list operation via CLI."""
        # First create an archive
        archive_path = temp_dir / "cli_test.7z"
        test_file = sample_files / "test1.txt"
        
        # Create archive via CLI
        pack_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "pack",
            str(test_file),
            "-o", str(archive_path),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert pack_result.returncode == 0
        
        # List via CLI
        list_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "list",
            str(archive_path)
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert list_result.returncode == 0
        assert "test1.txt" in list_result.stdout
    
    def test_cli_test_basic(self, sample_files: Path, temp_dir: Path):
        """Test test operation via CLI."""
        # First create an archive
        archive_path = temp_dir / "cli_test.7z"
        test_file = sample_files / "test1.txt"
        
        # Create archive via CLI
        pack_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "pack",
            str(test_file),
            "-o", str(archive_path),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert pack_result.returncode == 0
        
        # Test via CLI
        test_result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "test",
            str(archive_path),
            "--no-progress"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert test_result.returncode == 0
    
    def test_cli_missing_arguments(self):
        """Test CLI with missing arguments."""
        # Pack without required output
        result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "pack",
            "somefile.txt"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert result.returncode != 0  # Should fail
    
    def test_cli_invalid_command(self):
        """Test CLI with invalid command."""
        result = subprocess.run([
            sys.executable, "-m", "ninjazippy", "invalid_command"
        ], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        
        assert result.returncode != 0  # Should fail