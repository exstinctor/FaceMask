"""Главное окно (каркас). Камера, маски и предпросмотр появятся на следующих этапах."""

from __future__ import annotations

import dataclasses
import logging

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent, QResizeEvent
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from facemask.core.config import MIN_HEIGHT, MIN_WIDTH, AppSettings
from facemask.services.settings_service import SettingsService

log = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, settings: AppSettings, settings_service: SettingsService) -> None:
        super().__init__()
        self._settings = settings
        self._service = settings_service

        self.setWindowTitle("FaceMask")
        self.setMinimumSize(MIN_WIDTH, MIN_HEIGHT)
        self.resize(settings.window_width, settings.window_height)

        # Размер сохраняется вскоре после изменения, а не только при закрытии окна:
        # так он не теряется, если программу закрыли аварийно или через консоль.
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(500)
        self._save_timer.timeout.connect(self._save_geometry)

        title = QLabel("FaceMask")
        title_font = title.font()
        title_font.setPointSize(title_font.pointSize() + 8)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        info = QLabel(
            "Каркас приложения готов.\n"
            "Камера, обнаружение лиц и маски появятся на следующих этапах."
        )
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.reset_button = QPushButton("Сбросить настройки")
        self.reset_button.clicked.connect(self._on_reset_clicked)

        layout = QVBoxLayout()
        layout.addStretch(1)
        layout.addWidget(title)
        layout.addWidget(info)
        layout.addSpacing(16)
        layout.addWidget(self.reset_button, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        # Индикаторы состояния (раздел 4.7 ТЗ). Пока камера и виртуальная камера не используются.
        self.camera_status = QLabel("Камера: не активна")
        self.virtual_camera_status = QLabel("Виртуальная камера: не активна")
        self.network_status = QLabel("Сеть: не используется")
        for label in (self.camera_status, self.virtual_camera_status, self.network_status):
            self.statusBar().addPermanentWidget(label)

    def reset_settings(self) -> AppSettings:
        """Удаляет сохранённые настройки и возвращает окно к размеру по умолчанию."""
        self._settings = self._service.reset()
        self.resize(self._settings.window_width, self._settings.window_height)
        log.info("Настройки сброшены")
        return self._settings

    def _on_reset_clicked(self) -> None:
        answer = QMessageBox.question(
            self,
            "Сбросить настройки",
            "Вернуть все настройки к значениям по умолчанию?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.reset_settings()

    def _current_size(self) -> tuple[int, int]:
        geometry = (
            self.normalGeometry() if self.isMaximized() or self.isFullScreen() else self.geometry()
        )
        return geometry.width(), geometry.height()

    def _save_geometry(self, force: bool = False) -> None:
        """Сохраняет размер окна, если он изменился (или всегда при force=True)."""
        width, height = self._current_size()
        if not force and (width, height) == (
            self._settings.window_width,
            self._settings.window_height,
        ):
            return
        self._settings = dataclasses.replace(
            self._settings, window_width=width, window_height=height
        )
        if self._service.save(self._settings):
            log.info("Размер окна сохранён: %dx%d", width, height)

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802 (имя задано Qt)
        super().resizeEvent(event)
        self._save_timer.start()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 (имя задано Qt)
        self._save_timer.stop()
        self._save_geometry(force=True)
        super().closeEvent(event)
