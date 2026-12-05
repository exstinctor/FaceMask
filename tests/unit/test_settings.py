import json

from facemask.core.config import (
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    MAX_WIDTH,
    MIN_HEIGHT,
    AppSettings,
)
from facemask.services.settings_service import SettingsService


def make_service(tmp_path):
    return SettingsService(tmp_path / "config" / "settings.json")


def test_defaults_when_file_missing(tmp_path):
    assert make_service(tmp_path).load() == AppSettings()


def test_save_and_load_roundtrip(tmp_path):
    service = make_service(tmp_path)
    assert service.save(AppSettings(window_width=1000, window_height=700)) is True
    loaded = service.load()
    assert (loaded.window_width, loaded.window_height) == (1000, 700)


def test_save_creates_missing_folder_and_leaves_no_temp_files(tmp_path):
    service = make_service(tmp_path)
    service.save(AppSettings())
    assert [p.name for p in service.path.parent.iterdir()] == ["settings.json"]


def test_corrupt_file_gives_defaults_and_is_not_overwritten(tmp_path):
    service = make_service(tmp_path)
    service.path.parent.mkdir(parents=True)
    service.path.write_text("{это не json", encoding="utf-8")
    assert service.load() == AppSettings()
    assert service.path.read_text(encoding="utf-8") == "{это не json"


def test_binary_garbage_gives_defaults(tmp_path):
    service = make_service(tmp_path)
    service.path.parent.mkdir(parents=True)
    service.path.write_bytes(b"\xff\xfe\x00\x80")
    assert service.load() == AppSettings()


def test_wrong_types_fall_back_per_field(tmp_path):
    settings = AppSettings.from_dict(
        {"window_width": "большой", "window_height": True, "extra": [1, 2]}
    )
    assert (settings.window_width, settings.window_height) == (DEFAULT_WIDTH, DEFAULT_HEIGHT)


def test_non_dict_json_gives_defaults():
    assert AppSettings.from_dict([1, 2, 3]) == AppSettings()
    assert AppSettings.from_dict(None) == AppSettings()


def test_values_are_clamped():
    settings = AppSettings.from_dict({"window_width": 10**9, "window_height": 1})
    assert settings.window_width == MAX_WIDTH
    assert settings.window_height == MIN_HEIGHT


def test_saved_file_contains_only_known_keys(tmp_path):
    service = make_service(tmp_path)
    service.save(AppSettings())
    data = json.loads(service.path.read_text(encoding="utf-8"))
    assert set(data) == {"schema_version", "window_width", "window_height"}


def test_reset_removes_file_and_returns_defaults(tmp_path):
    service = make_service(tmp_path)
    service.save(AppSettings(window_width=1200, window_height=800))
    assert service.reset() == AppSettings()
    assert not service.path.exists()
    assert service.reset() == AppSettings()  # повторный сброс безопасен
