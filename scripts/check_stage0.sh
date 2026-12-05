#!/usr/bin/env bash
# Linux: проверка окружения FaceMask (Этап 0).
#   ./scripts/check_stage0.sh            - безопасная проверка (без камеры)
#   ./scripts/check_stage0.sh camera     - + кратко открыть камеру и виртуальную камеру
#   ./scripts/check_stage0.sh model      - + скачать и проверить модель YuNet (нужен интернет, один раз)
set -u
cd "$(dirname "$0")/.."
PY=python3
command -v python3.12 >/dev/null 2>&1 && PY=python3.12
$PY -c 'import sys; sys.exit(0 if sys.version_info >= (3,12) else 1)' || { echo "Нужен Python 3.12 или новее."; exit 1; }
[ -d .venv-stage0 ] || $PY -m venv .venv-stage0 || exit 1
. .venv-stage0/bin/activate
pip install -q -r requirements-lock.txt || { echo "Не удалось установить пакеты."; exit 1; }
EXTRA=""; [ "${1:-}" = "camera" ] && EXTRA="--camera --virtualcam"
{
  python scripts/smoke_stage0.py $EXTRA
  if [ "${1:-}" = "model" ]; then python scripts/verify_model.py --download; fi
} 2>&1 | tee stage0_report.txt
echo; echo "Отчёт сохранён в stage0_report.txt - можно прислать его Claude (кадров и личных данных там нет)."
