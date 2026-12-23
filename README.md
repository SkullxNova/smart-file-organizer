# Smart File Organizer Pro

**Clean up messy folders safely: preview every move, and undo it if you change your mind.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![PySide6](https://img.shields.io/badge/GUI-PySide6-41CD52)
![Platform](https://img.shields.io/badge/Platform-Windows%2011-0078D4)

![Dashboard](docs/screenshots/dashboard.png)

## Features
- **Preview first:** see where each file will go before anything moves
- **Undo:** restore selected moves or all of them
- **Duplicate finder:** compares file contents using SHA-256
- **Visual dashboard:** see your files by category
- **Custom rules:** add your own categories and extensions

| Organizer | History |
|---|---|
| ![Organizer](docs/screenshots/organizer.png) | ![History](docs/screenshots/history.png) |

## Getting started
In PowerShell:

    git clone https://github.com/SkullxNova/smart-file-organizer.git
    cd smart-file-organizer
    pip install -r requirements.txt
    $env:PYTHONPATH = "src"
    python -m smart_file_organizer.main

## Run the tests
    pip install pytest
    python -m pytest

## Roadmap
- [ ] Activity graph
- [ ] Redesigned pages
- [ ] Windows executable
