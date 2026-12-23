# Smart File Organizer Pro

A Windows desktop app that sorts files into category folders, built with Python and PySide6.

## Features
- Preview before moving files
- Duplicate detection with SHA-256
- Move history with undo
- Custom categories and extensions

## Run
In PowerShell, from the project folder:

    pip install -r requirements.txt
    $env:PYTHONPATH = "src"
    python -m smart_file_organizer.main
