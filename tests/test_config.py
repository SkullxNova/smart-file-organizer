from smart_file_organizer.config import ConfigManager


def test_loads_existing_configuration(tmp_path):
    config_file = tmp_path / "settings.json"
    config_file.write_text(
        '{"application": {"name": "Test App"}}'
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
    config_file.write_text("{invalid json")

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
        '{"application": {"name": "Custom App"}}'
    )

    config = ConfigManager(config_file)

    assert config.get("application", "name") == "Custom App"
    assert config.get("organization", "avoid_overwriting") is True