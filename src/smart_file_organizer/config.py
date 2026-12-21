
import json
import os
import tempfile
from copy import deepcopy
from pathlib import Path

from smart_file_organizer.categorizer import FileCategorizer


class ConfigManager:
    """Loads, validates, manages, and saves application configuration."""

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
            category: sorted(extensions)
            for category, extensions
            in FileCategorizer.DEFAULT_CATEGORIES.items()
        }
    }

    def __init__(self, config_path):
        self.config_path = Path(config_path)
        self.config = deepcopy(self.DEFAULT_CONFIG)
        self.load()

    def load(self):
        """Load and validate configuration from JSON."""

        if not self.config_path.exists():
            self.save()
            return self.config

        try:
            with self.config_path.open("r", encoding="utf-8") as file:
                loaded_config = json.load(file)

            if not isinstance(loaded_config, dict):
                raise ValueError("Configuration must be a JSON object.")

            merged = self._merge_defaults(loaded_config)

            categorizer = FileCategorizer(merged["categories"])

            merged["categories"] = {
                category: sorted(extensions)
                for category, extensions
                in categorizer.get_categories().items()
            }

            self.config = merged

        except (json.JSONDecodeError, ValueError, TypeError):
            self.config = deepcopy(self.DEFAULT_CONFIG)
            self.save()

        return self.config

    def _merge_defaults(self, loaded):
        """Preserve default settings missing from the loaded config."""

        merged = deepcopy(self.DEFAULT_CONFIG)

        for section, values in loaded.items():
            if section == "categories":
                merged[section] = values

            elif isinstance(values, dict) and isinstance(
                merged.get(section), dict
            ):
                merged[section].update(values)

            else:
                merged[section] = values

        return merged

    def save(self):
        """Atomically save configuration to JSON."""

        self.config_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.config_path.parent,
                prefix=f".{self.config_path.name}.",
                suffix=".tmp",
                delete=False
            ) as file:
                temporary_path = Path(file.name)

                json.dump(
                    self.config,
                    file,
                    indent=4
                )

                file.flush()
                os.fsync(file.fileno())

            os.replace(
                temporary_path,
                self.config_path
            )

            temporary_path = None

        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def get(self, section, key, default=None):
        """Retrieve a configuration value."""

        return self.config.get(section, {}).get(key, default)

    def set(self, section, key, value):
        """Update a configuration value."""

        if section == "categories":
            if key != "categories":
                raise ValueError(
                    "Use set_categories() to update categories."
                )

            self.set_categories(value)
            return

        if section not in self.config:
            self.config[section] = {}

        if not isinstance(self.config[section], dict):
            raise ValueError(
                f"Configuration section '{section}' must be an object."
            )

        self.config[section][key] = value

    def get_categories(self):
        """Return a copy of the configured categories."""

        categorizer = FileCategorizer(
            self.config.get("categories", {})
        )

        return {
            category: sorted(extensions)
            for category, extensions
            in categorizer.get_categories().items()
        }

    def set_categories(self, categories):
        """Validate and replace all configured categories."""

        categorizer = FileCategorizer(categories)

        self.config["categories"] = {
            category: sorted(extensions)
            for category, extensions
            in categorizer.get_categories().items()
        }

    def add_category(self, name):
        """Create a new category and save the configuration."""

        categorizer = FileCategorizer(
            self.config["categories"]
        )

        categorizer.add_category(name)
        self.set_categories(categorizer.get_categories())
        self.save()

    def remove_category(self, name):
        """Remove a category and save the configuration."""

        categorizer = FileCategorizer(
            self.config["categories"]
        )

        categorizer.remove_category(name)
        self.set_categories(categorizer.get_categories())
        self.save()

    def add_extension(self, category, extension):
        """Add an extension to a category and save."""

        categorizer = FileCategorizer(
            self.config["categories"]
        )

        categorizer.add_extension(category, extension)
        self.set_categories(categorizer.get_categories())
        self.save()

    def remove_extension(self, category, extension):
        """Remove an extension from a category and save."""

        categorizer = FileCategorizer(
            self.config["categories"]
        )

        categorizer.remove_extension(category, extension)
        self.set_categories(categorizer.get_categories())
        self.save()

    def reset(self):
        """Restore default configuration."""

        self.config = deepcopy(self.DEFAULT_CONFIG)
        self.save()
