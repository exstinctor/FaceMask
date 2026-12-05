"""Этап 0: проверка модели YuNet (face_detection_yunet_2023mar.onnx).

Скрипт ничего не делает сам по себе. Модель скачивается ТОЛЬКО если ты явно указал --download.
Само приложение FaceMask модель из сети не скачивает никогда.

  python scripts/verify_model.py --file путь\\к\\face_detection_yunet_2023mar.onnx
  python scripts/verify_model.py --download     (скачает в assets/models/ из официального OpenCV Zoo)
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

MODEL_NAME = "face_detection_yunet_2023mar.onnx"
# Данные взяты 2026-12-05 из официального репозитория opencv/opencv_zoo (Git LFS pointer).
ZOO_COMMIT = "48b10fa505aeb51fbd127fc60a5c660040e823b7"
EXPECTED_SHA256 = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"
EXPECTED_SIZE = 232589
URL = (
    "https://media.githubusercontent.com/media/opencv/opencv_zoo/"
    f"{ZOO_COMMIT}/models/face_detection_yunet/{MODEL_NAME}"
)
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "assets" / "models" / MODEL_NAME


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path, help="путь к уже скачанному файлу модели")
    ap.add_argument(
        "--download",
        action="store_true",
        help="явно разрешить скачивание из OpenCV Zoo",
    )
    args = ap.parse_args()
    if not args.file and not args.download:
        ap.print_help()
        return 2

    path = args.file or DEFAULT_PATH
    if args.download:
        path.parent.mkdir(parents=True, exist_ok=True)
        print("скачиваю:", URL)
        urllib.request.urlretrieve(URL, path)

    if not path.is_file():
        print("файл не найден:", path)
        return 1
    size, digest = path.stat().st_size, sha256_of(path)
    print(f"размер: {size} (ожидалось {EXPECTED_SIZE})")
    print(f"SHA-256: {digest}\nожидалось: {EXPECTED_SHA256}")
    if size != EXPECTED_SIZE or digest != EXPECTED_SHA256:
        print("ОШИБКА: файл не совпадает с официальным. Не используй его.")
        return 1
    print("хеш совпал.")

    import cv2
    import numpy as np

    print("OpenCV", cv2.__version__)
    for w, h in ((320, 320), (640, 480)):
        det = cv2.FaceDetectorYN.create(str(path), "", (w, h), 0.7, 0.3, 5000)
        blank = np.zeros((h, w, 3), np.uint8)
        det.detect(blank)  # прогрев
        t0 = time.perf_counter()
        for _ in range(20):
            _, faces = det.detect(blank)
        ms = (time.perf_counter() - t0) / 20 * 1000
        print(
            f"вход {w}x{h}: загрузилась, пустой кадр -> лиц: {0 if faces is None else len(faces)}, ~{ms:.1f} мс/кадр"
        )
    print("ГОТОВО: модель загружается через cv2.FaceDetectorYN.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
