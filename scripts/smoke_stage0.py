"""Этап 0: проверка окружения FaceMask. Сеть не используется, кадры не сохраняются.

Запуск:  python scripts/smoke_stage0.py [--camera] [--virtualcam]
  --camera      кратко открыть камеру №0 (индикатор камеры может мигнуть) и сразу закрыть
  --virtualcam  попробовать открыть виртуальную камеру (OBS на Windows / v4l2loopback на Linux)
"""

from __future__ import annotations

import argparse
import importlib.metadata as md
import os
import platform
import sys
from pathlib import Path

os.environ.setdefault(
    "QT_QPA_PLATFORM", "offscreen"
)  # окно не показываем, нужен только импорт


def home_masked(path: str) -> str:
    """Убираем имя пользователя из пути, чтобы отчёт можно было безопасно показать."""
    return path.replace(str(Path.home()), "~")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", action="store_true")
    ap.add_argument("--virtualcam", action="store_true")
    args = ap.parse_args()
    problems: list[str] = []

    print(
        f"python {sys.version.split()[0]} | {platform.system()} {platform.release()} | {platform.machine()}"
    )
    if sys.version_info < (3, 12):
        problems.append("нужен Python 3.12 или новее (numpy 2.5.5 требует >=3.12)")

    import cv2
    import numpy as np

    # --- проверка набора пакетов ---
    names = {
        d.metadata["Name"].lower().replace("_", "-"): d.version
        for d in md.distributions()
    }
    opencv_pkgs = sorted(n for n in names if n.startswith("opencv"))
    print("пакеты OpenCV:", opencv_pkgs)
    if len(opencv_pkgs) != 1 or opencv_pkgs[0] != "opencv-python-headless":
        problems.append(
            "должен стоять только opencv-python-headless, найдено: "
            + ", ".join(opencv_pkgs)
        )
    pyside, shiboken = names.get("pyside6-essentials"), names.get("shiboken6")
    print(f"PySide6-Essentials {pyside} | shiboken6 {shiboken}")
    if pyside is None or pyside != shiboken:
        problems.append("PySide6-Essentials и shiboken6 должны быть одной версии")
    extra = [
        n for n in ("pyside6", "pyside6-addons", "pyside6-webengine") if n in names
    ]
    if extra:
        print("ВНИМАНИЕ: лишние пакеты Qt (не нужны FaceMask):", extra)

    print(f"numpy {np.__version__} | opencv {cv2.__version__}")
    for name in ("FaceDetectorYN", "calcOpticalFlowPyrLK"):
        ok = hasattr(cv2, name)
        print(f"cv2.{name}: {'есть' if ok else 'НЕТ'}")
        if not ok:
            problems.append(f"в OpenCV нет cv2.{name}")
    print(
        "DNN-цели (стандартный backend):",
        cv2.dnn.getAvailableTargets(cv2.dnn.DNN_BACKEND_OPENCV),
    )
    cuda = cv2.cuda.getCudaEnabledDeviceCount() if hasattr(cv2, "cuda") else 0
    print(
        "CUDA-устройств в этой сборке OpenCV:",
        cuda,
        "(GPU не используем без успешного пробного inference)",
    )

    import platformdirs

    print("папка настроек:", home_masked(platformdirs.user_config_dir("FaceMask")))

    from PySide6 import QtCore, QtGui, QtWidgets  # именно эти три модуля нам нужны

    app = QtWidgets.QApplication([])
    frame = np.zeros((480, 640, 3), np.uint8)
    img = QtGui.QImage(frame.data, 640, 480, 3 * 640, QtGui.QImage.Format.Format_BGR888)
    print(
        f"PySide6 {QtCore.__version__} | Qt {QtCore.qVersion()} | QImage из numpy: {'ok' if not img.isNull() else 'ОШИБКА'}"
    )
    if img.isNull():
        problems.append("QImage из numpy не создался")
    del app

    import pyvirtualcam

    print("pyvirtualcam импортируется:", pyvirtualcam.__file__ is not None)

    if args.camera:
        cap = cv2.VideoCapture(0)
        opened = cap.isOpened()
        got = False
        if opened:
            got, _ = cap.read()  # кадр сразу выбрасываем, никуда не сохраняем
        cap.release()
        print(f"камера 0: открыта={opened}, кадр получен={got}")
    else:
        print("камера: пропущено (запусти с --camera)")

    if args.virtualcam:
        try:
            with pyvirtualcam.Camera(width=640, height=480, fps=30) as cam:
                print(
                    f"виртуальная камера открыта: {cam.device} (backend {cam.backend})"
                )
                cam.send(np.zeros((480, 640, 3), np.uint8))  # чёрный кадр
        except Exception as exc:  # noqa: BLE001 - важно показать любую причину
            print(
                f"виртуальная камера недоступна: {type(exc).__name__}: {str(exc)[:200]}"
            )
    else:
        print("виртуальная камера: пропущено (запусти с --virtualcam)")

    print(
        "\nИТОГ:",
        "всё нужное импортируется"
        if not problems
        else "ПРОБЛЕМЫ: " + "; ".join(problems),
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
