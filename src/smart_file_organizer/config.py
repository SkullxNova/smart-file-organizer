import json
from pathlib import Path
from copy import deepcopy


class ConfigManager:
    """Loads, manages, and saves application configuration."""

    DEFAULT_CONFIG = {
        "application": {
            "name": "Smart File Organizer Pro",
            "version": "0.1.0"
        },
        "organization": {
            "preview_before_move": True,
            "avoid_overwriting": True,
            "detect_duplicates": True
        },
        "categories": {
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
            "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx"],
            "Videos": [".mp4", ".mkv", ".avi", ".mov"],
            "Audio": [".mp3", ".wav", ".flac"],
            "Archives": [".zip", ".rar", ".7z"]
        }
    }

    def __init__(self, config_path):
        self.config_path = Path(config_path)
        self.config = deepcopy(self.DEFAULT_CONFIG)

        self.load()

    def load(self):
        """Load configuration from JSON."""

        if not self.config_path.exists():
            self.save()
            return self.config

        try:
            with self.config_path.open("r", encoding="utf-8") as file:
                loaded_config = json.load(file)

            if not isinstance(loaded_config, dict):
                raise ValueError("Configuration must be a JSON object.")

            self.config = self._merge_defaults(loaded_config)

        except (json.JSONDecodeError, OSError, ValueError):
            self.config = deepcopy(self.DEFAULT_CONFIG)

        return self.config

    def _merge_defaults(self, loaded):
        """Preserve default values missing from the loaded config."""

        merged = deepcopy(self.DEFAULT_CONFIG)

        for section, values in loaded.items():
            if isinstance(values, dict) and isinstance(
                merged.get(section), dict
            ):
                merged[section].update(values)
            else:
                merged[section] = values

        return merged

    def save(self):
        """Save current configuration to JSON."""

        self.config_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.config_path.open("w", encoding="utf-8") as file:
            json.dump(
                self.config,
                file,
                indent=4
            )

    def get(self, section, key, default=None):
        """Retrieve a configuration value."""

        return self.config.get(section, {}).get(key, default)

    def set(self, section, key, value):
        """Update a configuration value."""

        if section not in self.config:
            self.config[section] = {}

        self.config[section][key] = value

    def reset(self):
        """Restore default configuration."""

        self.config = deepcopy(self.DEFAULT_CONFIG)
        self.save()