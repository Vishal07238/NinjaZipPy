#!/usr/bin/env python3
"""Simple test runner for NinjaZipPy.

This script provides a quick way to validate the basic functionality
of NinjaZipPy without needing pytest installed.
"""

import tempfile
import shutil
from pathlib import Path
import sys
import traceback

# Add the package to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_basic_functionality():
    """Test basic compress and extract functionality."""
    print("Testing basic functionality...")
    
    try:
        import ninjazippy
        
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir_str:
            temp_dir = Path(temp_dir_str)
            
            # Create test files
            test_file1 = temp_dir / "test1.txt"
            test_file2 = temp_dir / "test2.txt"
            test_dir = temp_dir / "subdir"
            
            test_file1.write_text("Hello, World!")
            test_file2.write_text("This is a test file.")
            test_dir.mkdir()
            (test_dir / "nested.txt").write_text("Nested content")
            
            # Test archive creation
            print("  Creating archive...")
            archive_path = temp_dir / "test.7z"
            ninjazippy.create_archive(
                files=[str(test_file1), str(test_file2), str(test_dir)],
                archive_path=str(archive_path)
            )
            
            assert archive_path.exists(), "Archive was not created"
            assert archive_path.stat().st_size > 0, "Archive is empty"
            print("  ✓ Archive created successfully")
            
            # Test archive extraction
            print("  Extracting archive...")
            extract_dir = temp_dir / "extracted"
            ninjazippy.extract_archive(
                archive_path=str(archive_path),
                destination=str(extract_dir)
            )
            
            # Verify extracted files
            assert (extract_dir / "test1.txt").exists(), "test1.txt not extracted"
            assert (extract_dir / "test2.txt").exists(), "test2.txt not extracted"
            assert (extract_dir / "test1.txt").read_text() == "Hello, World!", "Content mismatch"
            print("  ✓ Archive extracted successfully")
            
            # Test password protection
            print("  Testing password protection...")
            password = "test_password_123"
            secure_archive = temp_dir / "secure.7z"
            ninjazippy.pack(
                inputs=[str(test_file1)],
                output=str(secure_archive),
                password=password,
                show_progress=False
            )
            
            extract_secure_dir = temp_dir / "extracted_secure"
            ninjazippy.unpack(
                archive_path=str(secure_archive),
                destination=str(extract_secure_dir),
                password=password,
                show_progress=False
            )
            
            assert (extract_secure_dir / "test1.txt").exists(), "Secure archive extraction failed"
            print("  ✓ Password protection works")
            
            # Test listing archive contents
            print("  Testing archive listing...")
            contents = ninjazippy.list_archive_contents(str(archive_path))
            assert len(contents) > 0, "Archive listing returned no contents"
            filenames = [item['filename'] for item in contents]
            assert any("test1.txt" in name for name in filenames), "test1.txt not found in listing"
            print("  ✓ Archive listing works")
            
            # Test archive testing
            print("  Testing archive integrity...")
            is_valid = ninjazippy.test_archive(
                archive_path=str(archive_path),
                show_progress=False
            )
            assert is_valid, "Archive integrity test failed"
            print("  ✓ Archive integrity test passed")
            
        print("✅ All basic functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        traceback.print_exc()
        return False


def test_cli_functionality():
    """Test CLI functionality."""
    print("\\nTesting CLI functionality...")
    
    try:
        import subprocess
        import sys
        
        # Test help command
        print("  Testing CLI help...")
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "--help"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        assert result.returncode == 0, f"CLI help failed: {result.stderr}"
        assert "NinjaZipPy" in result.stdout, "Help output doesn't contain expected content"
        print("  ✓ CLI help works")
        
        # Test version command
        print("  Testing CLI version...")
        result = subprocess.run(
            [sys.executable, "-m", "ninjazippy", "--version"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        assert result.returncode == 0, f"CLI version failed: {result.stderr}"
        assert "0.1.0" in result.stdout, "Version output doesn't contain expected version"
        print("  ✓ CLI version works")
        
        print("✅ CLI functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ CLI test failed: {e}")
        traceback.print_exc()
        return False


def test_error_handling():
    """Test error handling."""
    print("\\nTesting error handling...")
    
    try:
        import ninjazippy
        from ninjazippy.utils import ArchiveError, PathError
        
        # Test with nonexistent file
        print("  Testing nonexistent file error...")
        try:
            ninjazippy.create_archive(
                files=["nonexistent_file.txt"],
                archive_path="/tmp/test.7z"
            )
            assert False, "Should have raised PathError"
        except PathError:
            print("  ✓ PathError raised correctly for nonexistent file")
        
        # Test with empty file list
        print("  Testing empty file list error...")
        try:
            ninjazippy.create_archive(
                files=[],
                archive_path="/tmp/test.7z"
            )
            assert False, "Should have raised PathError"
        except PathError:
            print("  ✓ PathError raised correctly for empty file list")
        
        print("✅ Error handling tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        traceback.print_exc()
        return False


def test_utilities():
    """Test utility functions."""
    print("\\nTesting utilities...")
    
    try:
        from ninjazippy.utils import format_file_size
        import ninjazippy
        
        # Test file size formatting
        print("  Testing file size formatting...")
        assert format_file_size(0) == "0 B"
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(1048576) == "1.0 MB"
        print("  ✓ File size formatting works")
        
        # Test version info
        print("  Testing version info...")
        version = ninjazippy.get_version()
        assert version == "0.1.0"
        assert ninjazippy.__version__ == "0.1.0"
        print("  ✓ Version info works")
        
        print("✅ Utility tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Utility test failed: {e}")
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("🚀 Running NinjaZipPy validation tests...")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 4
    
    if test_basic_functionality():
        tests_passed += 1
    
    if test_cli_functionality():
        tests_passed += 1
    
    if test_error_handling():
        tests_passed += 1
    
    if test_utilities():
        tests_passed += 1
    
    print("\\n" + "=" * 50)
    print(f"🎯 Results: {tests_passed}/{total_tests} test suites passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! NinjaZipPy is working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the output above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)