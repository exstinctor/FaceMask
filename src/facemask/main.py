"""Точка входа: `python -m facemask` или команда `facemask`."""

from __future__ import annotations

import logging
import platform
import sys
from pathlib import Path

from platformdirs import user_config_dir, user_log_dir

from facemask import APP_NAME, __version__
from facemask.services.diagnostics import install_excepthook, setup_logging

log = logging.getLogger(__name__)


def default_dirs() -> tuple[Path, Path]:
    """Папки настроек и журнала. appauthor=False убирает лишнюю вложенную папку на Windows."""
    return (
        Path(user_config_dir(APP_NAME, appauthor=False)),
        Path(user_log_dir(APP_NAME, appauthor=False)),
    )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--version" in args:
        print(f"{APP_NAME} {__version__}")
        return 0

    config_dir, log_dir = default_dirs()
    setup_logging(log_dir)
    install_excepthook()
    log.info(
        "Запуск %s %s, Python %s, %s",
        APP_NAME,
        __version__,
        platform.python_version(),
        platform.system(),
    )

    from PySide6.QtWidgets import QApplication

    from facemask.services.settings_service import SettingsService
    from facemask.ui.main_window import MainWindow

    app = QApplication([sys.argv[0], *args])
    app.setApplicationName(APP_NAME)
    service = SettingsService(config_dir / "settings.json")
    window = MainWindow(service.load(), service)
    window.show()
    code = app.exec()
    log.info("Завершение, код %d", code)
    return code
