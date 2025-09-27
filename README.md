# NinjaZipPy

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Fast and simple 7z archive management for Python. A clean CLI tool and Python library for creating and extracting .7z archives with password protection.

## ✨ Features

- 🚀 **Fast** - Optimized with progress indicators
- 🔒 **Secure** - Password protection support
- 📦 **Simple** - Clean CLI and Python API
- 🐍 **Pythonic** - Well-documented code

## 🚀 Installation

```bash
pip install .
```

## 📋 Quick Commands

```bash
# Basic usage
python -m ninjazippy pack file.txt -o archive.7z
python -m ninjazippy unpack archive.7z -d output/
python -m ninjazippy list archive.7z
python -m ninjazippy verify archive.7z

# With options
python -m ninjazippy pack folder -o backup.7z -c 9 --password
python -m ninjazippy unpack secure.7z --password
```

## 🎬 Quick Demo

```bash
# Create demo files
echo "NinjaZipPy Demo!" > demo.txt
mkdir demo_folder
echo "Demo file 1" > demo_folder/file1.txt
echo "Demo file 2" > demo_folder/file2.txt

# Pack and show progress
python -m ninjazippy pack demo.txt demo_folder -o demo.7z

# List contents
python -m ninjazippy list demo.7z --details

# Verify integrity
python -m ninjazippy verify demo.7z

# Extract
mkdir extracted
python -m ninjazippy unpack demo.7z -d extracted

# Show results
tree extracted /F

# Cleanup
Remove-Item demo.txt, demo_folder, extracted, demo.7z -Recurse -Force
```

## 🐍 Python API

```python
import ninjazippy

# Simple usage
ninjazippy.create_archive(['file.txt', 'folder/'], 'archive.7z')
ninjazippy.extract_archive('archive.7z', 'output/')

# With password
from ninjazippy import pack, unpack
pack(['data/'], 'secure.7z', password='secret', compression_level=9)
unpack('secure.7z', 'output/', password='secret')
```

## 📖 Commands

| Command | Description | Example |
|---------|-------------|----------|
| `pack` | Create archive | `python -m ninjazippy pack files -o archive.7z` |
| `unpack` | Extract archive | `python -m ninjazippy unpack archive.7z -d output` |
| `list` | Show contents | `python -m ninjazippy list archive.7z --details` |
| `verify` | Test integrity | `python -m ninjazippy verify archive.7z` |

### Options
- `-c, --compression-level` - Compression level (0-9)
- `-p, --password` - Prompt for password
- `-f, --force` - Overwrite existing files
- `--no-progress` - Disable progress bars
- `--preserve-paths` - Keep full directory paths

## 🧪 Testing

```bash
# Run built-in tests
python run_tests.py

# Test API
python -c "import ninjazippy; print('Works!')"
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file.
