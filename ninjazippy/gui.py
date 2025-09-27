"""GUI interface for NinjaZipPy using Tkinter."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
from .compress import pack
from .extract import unpack


class NinjaZipPyGUI:
    """Main GUI class for NinjaZipPy."""

    def __init__(self, root):
        self.root = root
        self.root.title("NinjaZipPy - Archive Tool")
        self.root.geometry("600x400")

        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Create tabs
        self.create_pack_tab()
        self.create_unpack_tab()

    def create_pack_tab(self):
        """Create the Pack tab."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Pack Files")

        # Inputs section
        ttk.Label(tab, text="Files/Folders to Pack:").grid(row=0, column=0, sticky='w', pady=5)
        self.pack_inputs = tk.Listbox(tab, height=5, width=50)
        self.pack_inputs.grid(row=1, column=0, columnspan=3, sticky='ew', padx=5)

        # Buttons for inputs
        button_frame = ttk.Frame(tab)
        button_frame.grid(row=2, column=0, columnspan=3, pady=5)
        ttk.Button(button_frame, text="Add Files", command=self.add_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Add Folder", command=self.add_folder).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Remove Selected", command=self.remove_input).pack(side=tk.LEFT, padx=2)

        # Output section
        ttk.Label(tab, text="Output Archive:").grid(row=3, column=0, sticky='w', pady=5)
        self.pack_output = tk.Entry(tab, width=40)
        self.pack_output.grid(row=3, column=1, sticky='ew', padx=5)
        ttk.Button(tab, text="Browse", command=self.browse_output).grid(row=3, column=2, padx=5)

        # Password section
        ttk.Label(tab, text="Password (optional):").grid(row=4, column=0, sticky='w', pady=5)
        self.pack_password = tk.Entry(tab, show='*', width=40)
        self.pack_password.grid(row=4, column=1, sticky='ew', padx=5)

        # Options
        options_frame = ttk.Frame(tab)
        options_frame.grid(row=5, column=0, columnspan=3, pady=5)
        self.pack_overwrite = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="Overwrite existing archive", variable=self.pack_overwrite).pack(side=tk.LEFT, padx=10)
        self.pack_preserve = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="Preserve full paths", variable=self.pack_preserve).pack(side=tk.LEFT, padx=10)
        self.pack_progress = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Show progress", variable=self.pack_progress).pack(side=tk.LEFT, padx=10)

        # Pack button
        ttk.Button(tab, text="Pack Archive", command=self.do_pack).grid(row=6, column=0, columnspan=3, pady=10)

        # Status
        self.pack_status = tk.Label(tab, text="", foreground="blue")
        self.pack_status.grid(row=7, column=0, columnspan=3)

        # Configure grid weights
        tab.columnconfigure(1, weight=1)

    def create_unpack_tab(self):
        """Create the Unpack tab."""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Unpack Archive")

        # Archive section
        ttk.Label(tab, text="Archive File:").grid(row=0, column=0, sticky='w', pady=5)
        self.unpack_archive = tk.Entry(tab, width=40)
        self.unpack_archive.grid(row=0, column=1, sticky='ew', padx=5)
        ttk.Button(tab, text="Browse", command=self.browse_archive).grid(row=0, column=2, padx=5)

        # Destination section
        ttk.Label(tab, text="Destination Folder:").grid(row=1, column=0, sticky='w', pady=5)
        self.unpack_dest = tk.Entry(tab, width=40)
        self.unpack_dest.grid(row=1, column=1, sticky='ew', padx=5)
        ttk.Button(tab, text="Browse", command=self.browse_dest).grid(row=1, column=2, padx=5)

        # Password section
        ttk.Label(tab, text="Password (optional):").grid(row=2, column=0, sticky='w', pady=5)
        self.unpack_password = tk.Entry(tab, show='*', width=40)
        self.unpack_password.grid(row=2, column=1, sticky='ew', padx=5)

        # Options
        options_frame = ttk.Frame(tab)
        options_frame.grid(row=3, column=0, columnspan=3, pady=5)
        self.unpack_overwrite = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="Overwrite existing files", variable=self.unpack_overwrite).pack(side=tk.LEFT, padx=10)
        self.unpack_progress = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Show progress", variable=self.unpack_progress).pack(side=tk.LEFT, padx=10)

        # Unpack button
        ttk.Button(tab, text="Unpack Archive", command=self.do_unpack).grid(row=4, column=0, columnspan=3, pady=10)

        # Status
        self.unpack_status = tk.Label(tab, text="", foreground="blue")
        self.unpack_status.grid(row=5, column=0, columnspan=3)

        # Configure grid weights
        tab.columnconfigure(1, weight=1)

    def add_files(self):
        """Add selected files to pack inputs."""
        files = filedialog.askopenfilenames(title="Select files to pack")
        for file in files:
            self.pack_inputs.insert(tk.END, file)

    def add_folder(self):
        """Add selected folder to pack inputs."""
        folder = filedialog.askdirectory(title="Select folder to pack")
        if folder:
            self.pack_inputs.insert(tk.END, folder)

    def remove_input(self):
        """Remove selected items from pack inputs."""
        selected = self.pack_inputs.curselection()
        for index in reversed(selected):
            self.pack_inputs.delete(index)

    def browse_output(self):
        """Browse for output archive file."""
        file = filedialog.asksaveasfilename(
            title="Save archive as",
            defaultextension=".7z",
            filetypes=[("7z archives", "*.7z"), ("All files", "*.*")]
        )
        if file:
            self.pack_output.delete(0, tk.END)
            self.pack_output.insert(0, file)

    def browse_archive(self):
        """Browse for archive file to unpack."""
        file = filedialog.askopenfilename(
            title="Select archive to unpack",
            filetypes=[("7z archives", "*.7z"), ("All files", "*.*")]
        )
        if file:
            self.unpack_archive.delete(0, tk.END)
            self.unpack_archive.insert(0, file)

    def browse_dest(self):
        """Browse for destination folder."""
        folder = filedialog.askdirectory(title="Select destination folder")
        if folder:
            self.unpack_dest.delete(0, tk.END)
            self.unpack_dest.insert(0, folder)

    def do_pack(self):
        """Execute pack operation in a thread."""
        inputs = list(self.pack_inputs.get(0, tk.END))
        if not inputs:
            messagebox.showerror("Error", "Please select files or folders to pack.")
            return

        output = self.pack_output.get().strip()
        if not output:
            messagebox.showerror("Error", "Please specify an output archive file.")
            return

        password = self.pack_password.get().strip() or None
        overwrite = self.pack_overwrite.get()
        preserve_paths = self.pack_preserve.get()
        show_progress = self.pack_progress.get()

        self.pack_status.config(text="Packing... Please wait.", foreground="orange")
        self.root.update()

        # Run in thread to avoid freezing GUI
        thread = threading.Thread(
            target=self._pack_thread,
            args=(inputs, output, password, overwrite, preserve_paths, show_progress)
        )
        thread.start()

    def _pack_thread(self, inputs, output, password, overwrite, preserve_paths, show_progress):
        """Thread for pack operation."""
        try:
            pack(
                inputs=inputs,
                output=output,
                password=password,
                overwrite=overwrite,
                show_progress=show_progress,
                preserve_paths=preserve_paths
            )
            self.pack_status.config(text="Packing completed successfully!", foreground="green")
        except Exception as e:
            error_msg = f"Packing failed: {str(e)}"
            self.pack_status.config(text=error_msg, foreground="red")
            messagebox.showerror("Packing Error", error_msg)

    def do_unpack(self):
        """Execute unpack operation in a thread."""
        archive = self.unpack_archive.get().strip()
        if not archive:
            messagebox.showerror("Error", "Please select an archive file to unpack.")
            return

        dest = self.unpack_dest.get().strip() or "."
        password = self.unpack_password.get().strip() or None
        overwrite = self.unpack_overwrite.get()
        show_progress = self.unpack_progress.get()

        self.unpack_status.config(text="Unpacking... Please wait.", foreground="orange")
        self.root.update()

        # Run in thread to avoid freezing GUI
        thread = threading.Thread(
            target=self._unpack_thread,
            args=(archive, dest, password, overwrite, show_progress)
        )
        thread.start()

    def _unpack_thread(self, archive, dest, password, overwrite, show_progress):
        """Thread for unpack operation."""
        try:
            unpack(
                archive_path=archive,
                destination=dest,
                password=password,
                overwrite=overwrite,
                show_progress=show_progress
            )
            self.unpack_status.config(text="Unpacking completed successfully!", foreground="green")
        except Exception as e:
            error_msg = f"Unpacking failed: {str(e)}"
            self.unpack_status.config(text=error_msg, foreground="red")
            messagebox.showerror("Unpacking Error", error_msg)


def run_gui():
    """Launch the GUI application."""
    root = tk.Tk()
    app = NinjaZipPyGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()
