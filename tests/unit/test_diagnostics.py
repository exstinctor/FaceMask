import logging

import numpy as np

from facemask.services.diagnostics import (
    LOG_FILE_NAME,
    MAX_MESSAGE_LENGTH,
    setup_logging,
)


def read_log(tmp_path):
    for handler in logging.getLogger("facemask").handlers:
        handler.flush()
    return (tmp_path / LOG_FILE_NAME).read_text(encoding="utf-8")


def test_log_file_is_created_and_contains_message(tmp_path):
    path = setup_logging(tmp_path)
    logging.getLogger("facemask.test").info("Проверка журнала, FPS=%d", 30)
    assert path == tmp_path / LOG_FILE_NAME
    assert "Проверка журнала, FPS=30" in read_log(tmp_path)


def test_arrays_and_bytes_are_never_written(tmp_path):
    setup_logging(tmp_path)
    frame = np.full((8, 8, 3), 123, dtype=np.uint8)
    secret_bytes = b"SECRET-FRAME-BYTES"
    log = logging.getLogger("facemask.test")
    log.info("кадр: %s", frame)
    log.info("байты: %s", secret_bytes)
    log.info("словарь: %(frame)s", {"frame": frame})
    text = read_log(tmp_path)
    assert str(frame) not in text and "SECRET-FRAME-BYTES" not in text
    assert "<скрыто: ndarray>" in text and "<скрыто: bytes>" in text


def test_long_messages_are_truncated(tmp_path):
    setup_logging(tmp_path)
    logging.getLogger("facemask.test").info("x" * 5000)
    text = read_log(tmp_path)
    assert "x" * (MAX_MESSAGE_LENGTH + 1) not in text
    assert "x" * MAX_MESSAGE_LENGTH in text


def test_bad_format_arguments_do_not_crash(tmp_path):
    setup_logging(tmp_path)
    logging.getLogger("facemask.test").info("число: %d", "не число")
    assert "не удалось сформировать" in read_log(tmp_path)


def test_setup_twice_does_not_duplicate_lines(tmp_path):
    setup_logging(tmp_path)
    setup_logging(tmp_path)
    logging.getLogger("facemask.test").info("единственная строка")
    assert read_log(tmp_path).count("единственная строка") == 1


def test_unavailable_folder_returns_none(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("это файл, а не папка")
    assert setup_logging(blocker / "logs") is None
