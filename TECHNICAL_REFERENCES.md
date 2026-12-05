# TECHNICAL_REFERENCES.md — источники и технические решения

Дата подготовки: 2026-12-05. Ссылки проверены при составлении комплекта; перед фиксацией конкретных версий Claude должен повторно проверить совместимость.

## 1. YuNet / OpenCV Zoo

- Официальная модель и инструкция: https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet
- README модели содержит сведения о производительности, диапазоне размеров лиц и различии static/dynamic ONNX моделей.
- MIT License модели: https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/LICENSE
- Python demo: https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/demo.py

Зафиксированное решение:
- YuNet — лёгкий детектор, подходит для CPU-first подхода.
- Он возвращает bounding box и пять ключевых точек, а не плотную 3D-сетку.
- В README OpenCV Zoo описана модель `face_detection_yunet_2023mar.onnx` со статической формой и динамическая `face_detection_yunet_2026may.onnx`, рассчитанная на определённый OpenCV 5.x ONNX Runtime flow. Не брать последнюю автоматически.
- Для первой версии выбрать проверенную модель, совместимую с OpenCV 4.x, после smoke test. Зафиксировать commit и SHA-256.

## 2. pyvirtualcam

- PyPI: https://pypi.org/project/pyvirtualcam/
- GitHub: https://github.com/letmaik/pyvirtualcam

Важные сведения из документации:
- pyvirtualcam передаёт кадры в уже установленную виртуальную камеру.
- Windows: OBS Virtual Camera и Unity Capture.
- Linux: v4l2loopback.
- На Linux для создания loopback device может потребоваться установка kernel module и системная настройка. Само приложение не должно запускаться от root.

## 3. Qt for Python / PySide6

- Официальная документация: https://doc.qt.io/qtforpython-6/
- Deployment: https://doc.qt.io/qtforpython-6/deployment/index.html

Важно:
- PySide6/Qt for Python доступен под LGPLv3/GPLv3 или коммерческой лицензией.
- Перед распространением собранного приложения нужно добавить корректные notices и проверить соблюдение применимой лицензии.
- Официальная документация описывает несколько вариантов упаковки и `pyside6-deploy`.

## 4. Приватность и сетевое поведение

Проект сознательно не использует MediaPipe, облачные API, аналитические SDK или crash-reporting SDK.

Само наличие локальной модели не доказывает отсутствие сетевого доступа во всём приложении. Это подтверждается только проверкой runtime dependencies, исходящего трафика и запуском с заблокированным интернетом.

## 5. Контрольные URL

- OpenCV Zoo YuNet: https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet
- YuNet license: https://github.com/opencv/opencv_zoo/blob/main/models/face_detection_yunet/LICENSE
- pyvirtualcam docs: https://pypi.org/project/pyvirtualcam/
- Qt for Python license/docs: https://doc.qt.io/qtforpython-6/
- Qt for Python deployment: https://doc.qt.io/qtforpython-6/deployment/index.html

Claude обязан перепроверять ссылки и актуальные версии. Эта документация — отправная точка, а не замена тестам на целевых ОС.


## 6. Claude.ai Web / Free — ограничения рабочего процесса

Проверено по официальной справке Anthropic на 2026-12-05:

- Projects доступны пользователям Free; Free-пользователи могут создать до пяти Projects: https://support.claude.com/en/articles/9517075-what-are-projects
- Обычный Claude на Free может создавать/редактировать файлы и выполнять код в sandbox, если включена настройка Code execution and file creation. Использование этой функции расходует общий лимит, а создание файлов может расходовать его быстрее обычного чата: https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude
- GitHub integration позволяет подключать репозитории и выбирать файлы для Project Knowledge; она даёт Claude содержание файлов и синхронизацию, но не должна трактоваться как локальный терминал или гарантированная возможность записи/commit: https://support.claude.com/en/articles/10167454-use-the-github-integration
- Claude Code — отдельный продуктовый режим. Этот комплект не зависит от Claude Code и должен работать в обычном Claude Chat/Projects на Free.

Практический вывод: Claude выдаёт файлы/ZIP из своей sandbox-среды; пользователь переносит изменения в репозиторий через браузер и затем обновляет GitHub Sync. Проверки sandbox не заменяют тесты на реальном компьютере пользователя.
