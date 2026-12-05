#!/usr/bin/env bash
# Запуск FaceMask на Linux.
#   ./scripts/facemask.sh         - запустить приложение
#   ./scripts/facemask.sh test    - запустить автоматические тесты
set -u
cd "$(dirname "$0")/.."
PY=python3
command -v python3.12 >/dev/null 2>&1 && PY=python3.12
CHECK='import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else 1)'
$PY -c "$CHECK" || { echo "Нужен Python 3.12."; exit 1; }
FRESH=0
if [ ! -x .venv/bin/python ] || ! .venv/bin/python -c "$CHECK"; then
  echo "Создаю окружение .venv ..."
  rm -rf .venv
  $PY -m venv .venv || exit 1
  FRESH=1
fi
if [ "$FRESH" = 1 ]; then
  echo "Первая установка пакетов: это может занять несколько минут."
  .venv/bin/python -m pip install --disable-pip-version-check -r requirements-lock.txt || exit 1
else
  .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements-lock.txt || exit 1
fi
export PYTHONPATH="$PWD/src"
if [ "${1:-}" = "test" ]; then
  exec .venv/bin/python -m pytest -q
fi
exec .venv/bin/python -m facemask
