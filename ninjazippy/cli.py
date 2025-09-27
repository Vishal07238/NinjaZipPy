"""Command-line interface for NinjaZipPy."""

import argparse
import sys
from typing import Optional
from rich.console import Console
from rich.traceback import install as install_rich_traceback

from .compress import pack
from .extract import unpack, unpack_files, list_archive_contents, test_archive
from .utils import (
    NinjaZipPyError,
    ArchiveError,
    PathError,
    get_password,
    is_interactive
)

# Install rich traceback handling
install_rich_traceback(show_locals=True)

console = Console()


def handle_errors(func):
    """Decorator to handle common errors gracefully."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (ArchiveError, PathError) as e:
            console.print(f"[bold red]Error:[/bold red] {e}")
            sys.exit(1)
        except KeyboardInterrupt:
            console.print("\n[yellow]Operation cancelled by user.[/yellow]")
            sys.exit(130)
        except Exception as e:
            console.print(f"[bold red]Unexpected error:[/bold red] {e}")
            if console.is_terminal:
                console.print("\n[dim]Run with --debug for detailed traceback.[/dim]")
            sys.exit(1)
    return wrapper


def add_common_args(parser: argparse.ArgumentParser) -> None:
    """Add common arguments to a parser."""
    parser.add_argument(
        "-p", "--password",
        action="store_true",
        help="Prompt for password (for encrypted archives)"
    )
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable progress indicators"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode with detailed error messages"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )


def get_password_if_needed(args) -> Optional[str]:
    """Get password from user if requested."""
    if args.password:
        if is_interactive():
            return get_password("Archive password: ")
        else:
            console.print("[bold red]Error:[/bold red] Cannot prompt for password in non-interactive mode")
            sys.exit(1)
    return None


@handle_errors
def cmd_pack(args) -> None:
    """Handle pack command."""
    password = get_password_if_needed(args)
    
    pack(
        inputs=args.inputs,
        output=args.output,
        password=password,
        compression_level=args.compression_level,
        overwrite=args.overwrite,
        show_progress=not args.no_progress,
        preserve_paths=args.preserve_paths
    )


@handle_errors
def cmd_unpack(args) -> None:
    """Handle unpack command."""
    password = get_password_if_needed(args)
    
    unpack(
        archive_path=args.archive,
        destination=args.destination,
        password=password,
        overwrite=args.overwrite,
        show_progress=not args.no_progress
    )


@handle_errors
def cmd_list(args) -> None:
    """Handle list command."""
    password = get_password_if_needed(args)
    
    try:
        contents = list_archive_contents(
            archive_path=args.archive,
            password=password,
            show_details=args.details
        )
        
        if not contents:
            console.print("[yellow]Archive is empty[/yellow]")
            return
        
        # Display contents
        console.print(f"[bold]Archive contents:[/bold] {args.archive}")
        console.print(f"[dim]Total entries: {len(contents)}[/dim]\n")
        
        for item in contents:
            if item['is_dir']:
                console.print(f"📁 {item['filename']}/")
            else:
                from .utils import format_file_size
                size_str = format_file_size(item['file_size'])
                console.print(f"📄 {item['filename']} ({size_str})")
                
                if args.details and 'date_time' in item:
                    console.print(f"   [dim]Modified: {item['date_time']}[/dim]")
                if args.details and item['compressed_size']:
                    compressed_str = format_file_size(item['compressed_size'])
                    console.print(f"   [dim]Compressed: {compressed_str}[/dim]")
    
    except Exception as e:
        raise ArchiveError(f"Failed to list archive contents: {e}")


@handle_errors
def cmd_verify(args) -> None:
    """Handle verify command."""
    password = get_password_if_needed(args)

    is_valid = test_archive(
        archive_path=args.archive,
        password=password,
        show_progress=not args.no_progress
    )

    if not is_valid:
        sys.exit(1)


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="NinjaZipPy - Fast and simple 7z archive management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ninjazippy pack file1.txt folder/ -o archive.7z
  ninjazippy pack *.py -o code.7z --password --overwrite
  ninjazippy unpack archive.7z -d output/ --verbose
  ninjazippy list archive.7z --details
  ninjazippy verify archive.7z --password

For more information, visit: https://github.com/yourusername/ninjazippy
        """
    )
    
    # Global arguments
    parser.add_argument(
        "--version",
        action="version",
        version="NinjaZipPy 0.1.0"
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch graphical user interface"
    )
    
    subparsers = parser.add_subparsers(
        dest='command',
        help='Available commands',
        metavar='COMMAND'
    )
    
    # Pack command
    pack_parser = subparsers.add_parser(
        'pack',
        help='Pack files and directories into a 7z archive',
        description='Create a new 7z archive from files and directories'
    )
    pack_parser.add_argument(
        'inputs',
        nargs='+',
        help='Files or directories to pack'
    )
    pack_parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output archive path (.7z extension will be added if missing)'
    )
    pack_parser.add_argument(
        '-c', '--compression-level',
        type=int,
        default=5,
        choices=range(0, 10),
        metavar='0-9',
        help='Compression level (0=store, 9=ultra, default: 5)'
    )
    pack_parser.add_argument(
        '--overwrite',
        action='store_true',
        help='Overwrite existing archive'
    )
    pack_parser.add_argument(
        '--preserve-paths',
        action='store_true',
        help='Preserve full directory paths in archive'
    )
    add_common_args(pack_parser)
    pack_parser.set_defaults(func=cmd_pack)
    
    # Unpack command
    unpack_parser = subparsers.add_parser(
        'unpack',
        help='Unpack a 7z archive',
        description='Extract files from a 7z archive'
    )
    unpack_parser.add_argument(
        'archive',
        help='Archive file to unpack'
    )
    unpack_parser.add_argument(
        '-d', '--destination',
        default='.',
        help='Destination directory (default: current directory)'
    )
    unpack_parser.add_argument(
        '--overwrite',
        action='store_true',
        help='Overwrite existing files'
    )
    add_common_args(unpack_parser)
    unpack_parser.set_defaults(func=cmd_unpack)
    
    # List command
    list_parser = subparsers.add_parser(
        'list',
        help='List contents of a 7z archive',
        description='Display the contents of a 7z archive'
    )
    list_parser.add_argument(
        'archive',
        help='Archive file to list'
    )
    list_parser.add_argument(
        '--details',
        action='store_true',
        help='Show detailed file information'
    )
    add_common_args(list_parser)
    list_parser.set_defaults(func=cmd_list)
    
    # Verify command
    verify_parser = subparsers.add_parser(
        'verify',
        help='Verify integrity of a 7z archive',
        description='Verify the integrity of a 7z archive'
    )
    verify_parser.add_argument(
        'archive',
        help='Archive file to verify'
    )
    add_common_args(verify_parser)
    verify_parser.set_defaults(func=cmd_verify)
    
    # Parse arguments
    args = parser.parse_args()
    
    # Handle GUI mode
    if args.gui:
        from .gui import run_gui
        run_gui()
        return
    
    # Handle no command
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Set debug mode
    if hasattr(args, 'debug') and args.debug:
        import logging
        logging.basicConfig(level=logging.DEBUG)
    
    # Execute command
    args.func(args)


if __name__ == '__main__':
    main()
