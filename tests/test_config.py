
import json

import pytest

from smart_file_organizer.config import ConfigManager


def test_loads_existing_configuration(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text(
        '{"application": {"name": "Test App"}}',
        encoding="utf-8"
    )

    config = ConfigManager(config_file)

    assert config.get("application", "name") == "Test App"


def test_creates_missing_configuration(tmp_path):
    config_file = tmp_path / "settings.json"

    config = ConfigManager(config_file)

    assert config_file.exists()
    assert config.get("application", "name") == "Smart File Organizer Pro"


def test_returns_default_for_missing_key(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")

    assert config.get("application", "unknown", "fallback") == "fallback"


def test_updates_configuration(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")

    config.set("application", "name", "New Name")

    assert config.get("application", "name") == "New Name"


def test_saves_configuration(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.set("application", "name", "Saved Name")
    config.save()

    loaded_config = ConfigManager(config_file)

    assert loaded_config.get("application", "name") == "Saved Name"


def test_handles_invalid_json(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text("{invalid json", encoding="utf-8")

    config = ConfigManager(config_file)

    assert config.get("application", "name") == "Smart File Organizer Pro"


def test_reset_restores_defaults(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")

    config.set("application", "name", "Changed Name")
    config.reset()

    assert config.get("application", "name") == "Smart File Organizer Pro"


def test_preserves_missing_default_settings(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text(
        '{"application": {"name": "Custom App"}}',
        encoding="utf-8"
    )

    config = ConfigManager(config_file)

    assert config.get("application", "name") == "Custom App"
    assert config.get("organization", "avoid_overwriting") is True


def test_saves_and_reloads_custom_categories(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.set_categories({
        "Programming": [".py", ".java"]
    })
    config.save()

    loaded_config = ConfigManager(config_file)

    assert loaded_config.get_categories() == {
        "Programming": [".java", ".py"]
    }


def test_rejects_duplicate_extensions_in_categories(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")

    with pytest.raises(ValueError):
        config.set_categories({
            "Programming": [".py"],
            "Scripts": [".PY"]
        })


def test_rejects_reserved_others_category(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")

    with pytest.raises(ValueError):
        config.set_categories({
            "Others": [".unknown"]
        })


def test_rejects_invalid_category_configuration(tmp_path):
    config_file = tmp_path / "settings.json"

    config_file.write_text(
        json.dumps({
            "categories": {
                "Programming": "not-a-list"
            }
        }),
        encoding="utf-8"
    )

    config = ConfigManager(config_file)

    assert config.get_categories() == {
        category: sorted(extensions)
        for category, extensions
        in ConfigManager.DEFAULT_CONFIG["categories"].items()
    }


def test_add_category_persists(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.add_category("Programming")

    loaded_config = ConfigManager(config_file)

    assert "Programming" in loaded_config.get_categories()


def test_remove_category_persists(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.add_category("Programming")
    config.remove_category("Programming")

    loaded_config = ConfigManager(config_file)

    assert "Programming" not in loaded_config.get_categories()


def test_add_extension_persists(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.add_category("Programming")
    config.add_extension("Programming", ".py")

    loaded_config = ConfigManager(config_file)

    assert ".py" in loaded_config.get_categories()["Programming"]


def test_remove_extension_persists(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.add_category("Programming")
    config.add_extension("Programming", ".py")
    config.remove_extension("Programming", ".py")

    loaded_config = ConfigManager(config_file)

    assert ".py" not in loaded_config.get_categories()["Programming"]


def test_failed_category_update_preserves_existing_categories(tmp_path):
    config = ConfigManager(tmp_path / "settings.json")
    original = config.get_categories()

    with pytest.raises(ValueError):
        config.set_categories({
            "Programming": [".py"],
            "Scripts": [".py"]
        })

    assert config.get_categories() == original


def test_set_categories_does_not_save_automatically(tmp_path):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.set_categories({
        "Programming": [".py"]
    })

    loaded_config = ConfigManager(config_file)

    assert "Programming" not in loaded_config.get_categories()


# New reliability tests

def test_corrupted_json_is_replaced_with_valid_defaults(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text("{invalid json", encoding="utf-8")

    ConfigManager(config_file)

    recovered = json.loads(config_file.read_text(encoding="utf-8"))

    assert recovered["application"]["name"] == "Smart File Organizer Pro"
    assert recovered["organization"]["avoid_overwriting"] is True


def test_failed_atomic_save_preserves_original_file(tmp_path, monkeypatch):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    original_content = config_file.read_text(encoding="utf-8")
    config.set("application", "name", "Changed Name")

    def fail_replace(source, destination):
        raise OSError("Simulated replacement failure")

    monkeypatch.setattr(
        "smart_file_organizer.config.os.replace",
        fail_replace
    )

    with pytest.raises(OSError):
        config.save()

    assert config_file.read_text(encoding="utf-8") == original_content


def test_failed_atomic_save_cleans_up_temporary_file(tmp_path, monkeypatch):
    config_file = tmp_path / "settings.json"
    config = ConfigManager(config_file)

    config.set("application", "name", "Changed Name")

    def fail_replace(source, destination):
        raise OSError("Simulated replacement failure")

    monkeypatch.setattr(
        "smart_file_organizer.config.os.replace",
        fail_replace
    )

    with pytest.raises(OSError):
        config.save()

    temporary_files = list(
        tmp_path.glob(".settings.json.*.tmp")
    )

    assert temporary_files == []
