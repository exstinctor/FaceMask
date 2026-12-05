"""Этап 1: в коде приложения нет сетевых библиотек.

Это защита от случайной ошибки, а не полный аудит (динамические импорты и зависимости
зависимостей тест не видит). Полный аудит и проверка с заблокированной сетью: Этап 10.
"""

import ast
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "facemask"

FORBIDDEN_MODULES = {
    "socket", "ssl", "http", "urllib", "urllib3", "ftplib", "smtplib", "poplib", "imaplib",
    "telnetlib", "xmlrpc", "socketserver", "requests", "httpx", "aiohttp", "websocket",
    "websockets", "grpc", "paramiko", "pycurl",
}  # fmt: skip
FORBIDDEN_QT = {
    "QtNetwork", "QtWebEngineCore", "QtWebEngineWidgets", "QtWebEngineQuick", "QtWebSockets",
    "QtWebChannel", "QtHttpServer", "QtNetworkAuth", "QtWebView",
}  # fmt: skip


def imported_names(tree: ast.AST):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module
            for alias in node.names:
                yield f"{node.module}.{alias.name}"


def test_source_has_python_files():
    assert list(SRC.rglob("*.py"))


def test_no_network_imports_in_source():
    problems = []
    for path in SRC.rglob("*.py"):
        for name in imported_names(ast.parse(path.read_text(encoding="utf-8"))):
            parts = name.split(".")
            if parts[0] in FORBIDDEN_MODULES or (
                parts[0] == "PySide6" and any(p in FORBIDDEN_QT for p in parts[1:])
            ):
                problems.append(f"{path.relative_to(ROOT)}: {name}")
    assert not problems, problems


def test_no_network_packages_in_runtime_requirements():
    text = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    for name in FORBIDDEN_MODULES | {"pyside6-addons", "pyside6-webengine"}:
        assert name not in text, name


def test_pyproject_and_requirements_agree():
    def clean(lines):
        out = set()
        for line in lines:
            line = line.split("#")[0].strip()
            if line and not line.startswith("-r"):
                out.add(line.replace(" ", "").lower())
        return out

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    req = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    dev = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").splitlines()
    assert clean(req) == clean(project["dependencies"])
    assert clean(dev) == clean(project["optional-dependencies"]["dev"])
