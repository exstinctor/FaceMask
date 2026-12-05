"""Настройки приложения: простая неизменяемая структура без зависимости от Qt."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

SCHEMA_VERSION = 1
MIN_WIDTH, MAX_WIDTH, DEFAULT_WIDTH = 640, 7680, 900
MIN_HEIGHT, MAX_HEIGHT, DEFAULT_HEIGHT = 400, 4320, 600


def _int_in_range(value: Any, low: int, high: int, default: int) -> int:
    """Целое число в границах; строки, дроби и bool заменяются значением по умолчанию."""
    if isinstance(value, bool) or not isinstance(value, int):
        return default
    return min(max(value, low), high)


@dataclass(frozen=True)
class AppSettings:
    """Только безопасные данные (размер окна). Кадров, лиц и координат здесь быть не должно."""

    schema_version: int = SCHEMA_VERSION
    window_width: int = DEFAULT_WIDTH
    window_height: int = DEFAULT_HEIGHT

    @classmethod
    def from_dict(cls, data: Any) -> AppSettings:
        """Читает настройки из словаря; лишние ключи игнорируются, неверные значения заменяются."""
        if not isinstance(data, dict):
            return cls()
        return cls(
            window_width=_int_in_range(
                data.get("window_width"), MIN_WIDTH, MAX_WIDTH, DEFAULT_WIDTH
            ),
            window_height=_int_in_range(
                data.get("window_height"), MIN_HEIGHT, MAX_HEIGHT, DEFAULT_HEIGHT
            ),
        )

    def to_dict(self) -> dict[str, int]:
        return asdict(self)
