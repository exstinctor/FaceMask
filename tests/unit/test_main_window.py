import json

from facemask import __version__
from facemask.core.config import DEFAULT_HEIGHT, DEFAULT_WIDTH, AppSettings
from facemask.main import default_dirs, main
from facemask.services.settings_service import SettingsService
from facemask.ui.main_window import MainWindow


def make_window(tmp_path, settings=None):
    service = SettingsService(tmp_path / "settings.json")
    return MainWindow(settings or AppSettings(), service), service


def test_window_starts_with_saved_size(qapp, tmp_path):
    window, _ = make_window(tmp_path, AppSettings(window_width=1000, window_height=650))
    assert (window.width(), window.height()) == (1000, 650)
    window.close()


def test_status_indicators_and_title(qapp, tmp_path):
    window, _ = make_window(tmp_path)
    assert window.windowTitle() == "FaceMask"
    assert window.camera_status.text() == "Камера: не активна"
    assert window.virtual_camera_status.text() == "Виртуальная камера: не активна"
    assert window.network_status.text() == "Сеть: не используется"
    assert window.reset_button.text() == "Сбросить настройки"
    window.close()


def test_size_is_saved_on_close(qapp, tmp_path):
    window, service = make_window(tmp_path)
    window.resize(1100, 720)
    window.close()
    saved = service.load()
    assert (saved.window_width, saved.window_height) == (1100, 720)


def test_reset_settings_restores_defaults_and_removes_file(qapp, tmp_path):
    window, service = make_window(tmp_path, AppSettings(window_width=1200, window_height=800))
    service.save(AppSettings(window_width=1200, window_height=800))
    window.reset_settings()
    assert not service.path.exists()
    assert (window.width(), window.height()) == (DEFAULT_WIDTH, DEFAULT_HEIGHT)
    window.close()


def test_version_flag(capsys):
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == f"FaceMask {__version__}"


def test_default_dirs_have_no_duplicated_app_folder():
    config_dir, log_dir = default_dirs()
    assert config_dir.name == "FaceMask"
    assert config_dir.parent.name != "FaceMask"
    assert "FaceMask" in log_dir.parts


def test_saved_json_is_valid(qapp, tmp_path):
    window, service = make_window(tmp_path)
    window.close()
    assert set(json.loads(service.path.read_text(encoding="utf-8"))) == {
        "schema_version",
        "window_width",
        "window_height",
    }


def test_size_is_saved_shortly_after_resize_without_closing(qapp, tmp_path):
    window, service = make_window(tmp_path)
    window.show()
    qapp.processEvents()
    window._save_timer.stop()
    window.resize(1150, 730)
    qapp.processEvents()
    assert window._save_timer.isActive()  # сохранение запланировано
    window._save_timer.stop()
    window._save_geometry()  # то же, что делает таймер через полсекунды
    saved = service.load()
    assert (saved.window_width, saved.window_height) == (1150, 730)
    window.close()


def test_reset_is_not_undone_by_the_resize_timer(qapp, tmp_path):
    window, service = make_window(tmp_path, AppSettings(window_width=1200, window_height=800))
    service.save(AppSettings(window_width=1200, window_height=800))
    window.show()
    qapp.processEvents()
    window.reset_settings()
    qapp.processEvents()
    window._save_timer.stop()
    window._save_geometry()  # размер уже равен настройкам по умолчанию: файл не создаётся
    assert not service.path.exists()
    window._save_timer.stop()
    window.hide()
