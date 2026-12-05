"""Локальный журнал. Кадры, изображения и их содержимое в журнал не попадают."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

import numpy as np

LOG_FILE_NAME = "facemask.log"
MAX_MESSAGE_LENGTH = 500
_HANDLER_MARK = "_facemask_file_handler"
_QT_IMAGE_TYPES = {"QImage", "QPixmap", "QByteArray"}


def _is_sensitive(value: Any) -> bool:
    """Массивы, байты и Qt-изображения могут содержать кадры: их содержимое в журнал не пишем."""
    if isinstance(value, bytes | bytearray | memoryview | np.ndarray):
        return True
    kind = type(value)
    return kind.__module__.startswith("PySide6") and kind.__name__ in _QT_IMAGE_TYPES


def _redact(value: Any) -> Any:
    return f"<скрыто: {type(value).__name__}>" if _is_sensitive(value) else value


def sanitize_record(record: logging.LogRecord) -> logging.LogRecord:
    """Заменяет опасные аргументы заглушкой и обрезает слишком длинные сообщения."""
    args = record.args
    if isinstance(args, tuple):
        record.args = tuple(_redact(a) for a in args)
    elif isinstance(args, dict):
        record.args = {k: _redact(v) for k, v in args.items()}
    record.msg = _redact(record.msg)
    try:
        message = record.getMessage()
    except (TypeError, ValueError):
        message = "<сообщение не удалось сформировать>"
    if len(message) > MAX_MESSAGE_LENGTH:
        message = message[:MAX_MESSAGE_LENGTH] + "…"
    record.msg, record.args = message, None
    return record


def _install_record_factory() -> None:
    """Очистка применяется при создании записи, поэтому её видят все обработчики журнала."""
    current = logging.getLogRecordFactory()
    if getattr(current, "_facemask_privacy", False):
        return

    def factory(*args: Any, **kwargs: Any) -> logging.LogRecord:
        return sanitize_record(current(*args, **kwargs))

    factory._facemask_privacy = True  # type: ignore[attr-defined]
    logging.setLogRecordFactory(factory)


def setup_logging(log_dir: Path, level: int = logging.INFO) -> Path | None:
    """Включает запись в файл с ротацией. Возвращает путь к журналу или None, если нельзя."""
    _install_record_factory()
    logger = logging.getLogger("facemask")
    for handler in list(logger.handlers):
        if getattr(handler, _HANDLER_MARK, False):
            logger.removeHandler(handler)
            handler.close()
    try:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)
        path = log_dir / LOG_FILE_NAME
        handler = RotatingFileHandler(path, maxBytes=512 * 1024, backupCount=3, encoding="utf-8")
    except OSError:
        return None
    setattr(handler, _HANDLER_MARK, True)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return path


def install_excepthook() -> None:
    """Необработанные ошибки пишутся в журнал и (как обычно) в консоль. Ничего не отправляется."""

    def hook(exc_type: type[BaseException], exc: BaseException, tb: Any) -> None:
        logging.getLogger("facemask").critical(
            "Необработанная ошибка: %s", exc_type.__name__, exc_info=(exc_type, exc, tb)
        )
        sys.__excepthook__(exc_type, exc, tb)

    sys.excepthook = hook
