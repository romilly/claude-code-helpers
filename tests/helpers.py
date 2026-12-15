"""Helpers shared by the tests that build a small git project and run a script on it."""

import importlib.util
import subprocess
from pathlib import Path
from types import ModuleType


def load_script(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(*args: str) -> None:
    subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    *args], check=True, capture_output=True)


def commit_all(message: str) -> None:
    git("add", "-A")
    git("commit", "-q", "-m", message)


def write(path: str, text: str) -> None:
    Path(path).write_text(text)
