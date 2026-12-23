# Smart File Organizer Pro

**Clean up messy folders safely: preview every move, and undo it if you change your mind.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![PySide6](https://img.shields.io/badge/GUI-PySide6-41CD52)
![Platform](https://img.shields.io/badge/Platform-Windows%2011-0078D4)

<img width="1350" height="693" alt="dashboard png" src="https://github.com/user-attachments/assets/c604096f-e4be-4559-834d-9d5a92dad002" />


## Features
- **Preview first:** see where each file will go before anything moves
- **Undo:** restore selected moves or all of them
- **Duplicate finder:** compares file contents using SHA-256
- **Visual dashboard:** see your files by category
- **Custom rules:** add your own categories and extensions

| Organizer | History |
|---|---|
| <img width="1365" height="690" alt="history png" src="https://github.com/user-attachments/assets/16d8172e-849c-42f0-b3e1-1d65219b9ea8" />
| <img width="1357" height="695" alt="settings png" src="https://github.com/user-attachments/assets/340b5b8d-4746-4767-bdff-eeb4c103dc21" />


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
