# CHANGELOG — FaceMask

## 2026-12-05 — зависимости приняты пользователем (Этап 0, ревизия 2)

- `PROJECT_SPEC.md` v2.2: `opencv-python-headless>=4.10,<5`, `PySide6-Essentials`, запрет `cv2.imshow`/GUI OpenCV, список файлов зависимостей.
- `ARCHITECTURE.md`: новый раздел 13 «Зависимости и границы библиотек».
- Вместо `requirements-stage0.txt`: `requirements.txt`, `requirements-dev.txt`, `requirements-lock.txt`.
- `scripts/smoke_stage0.py` проверяет, что установлен ровно один пакет OpenCV и версии PySide6-Essentials и shiboken6 совпадают.

## 2026-12-05 — Этап 0: проверка среды

- Добавлены `TECH_DECISIONS.md`, `requirements-stage0.txt` (позже заменён), `scripts/smoke_stage0.py`, `scripts/verify_model.py`, `scripts/check_stage0.sh|bat`.
- Сохранены лицензия YuNet (`licenses/`) и отчёт sandbox (`reports/`).
- Обновлены `IMPLEMENTATION_PLAN.md` и `SESSION_STATE.md`.

## 2026-12-05 — документация 2.1 / Claude Web Edition

- Адаптирован рабочий процесс под обычный claude.ai на бесплатном тарифе.
- Убраны предположения о Claude Code, CLI и локальном терминале.
- Добавлены инструкции для Claude Projects, GitHub Project Knowledge и ручной передачи ZIP.
- Разделены проверки в sandbox Claude и проверки на реальном Windows/Linux-компьютере.
- Добавлен SESSION_STATE.md для экономии контекста и лимита сообщений.
