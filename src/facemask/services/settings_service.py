"""Хранение настроек в JSON-файле в пользовательской папке. Не бросает исключений наружу."""

from __future__ import annotations

import json
import logging
import os
import tempfile
from pathlib import Path

from facemask.core.config import AppSettings

log = logging.getLogger(__name__)


class SettingsService:
    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> AppSettings:
        """Возвращает сохранённые настройки или значения по умолчанию."""
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return AppSettings()
        except (OSError, ValueError) as exc:
            log.warning("Не удалось прочитать настройки: %s", type(exc).__name__)
            return AppSettings()
        try:
            data = json.loads(text)
        except ValueError:
            log.warning("Файл настроек повреждён, используются значения по умолчанию")
            return AppSettings()
        return AppSettings.from_dict(data)

    def save(self, settings: AppSettings) -> bool:
        """Записывает настройки атомарно (временный файл, затем замена). True при успехе."""
        tmp_name: str | None = None
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_name = tempfile.mkstemp(
                dir=self._path.parent, prefix="settings.", suffix=".tmp"
            )
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(settings.to_dict(), f, indent=2)
                f.write("\n")
            os.replace(tmp_name, self._path)
            return True
        except OSError as exc:
            log.warning("Не удалось сохранить настройки: %s", type(exc).__name__)
            if tmp_name is not None:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
            return False

    def reset(self) -> AppSettings:
        """Удаляет файл настроек и возвращает значения по умолчанию."""
        try:
            self._path.unlink(missing_ok=True)
        except OSError as exc:
            log.warning("Не удалось удалить файл настроек: %s", type(exc).__name__)
        return AppSettings()
