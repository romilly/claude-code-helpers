"""Tests for the pipeline's mutation check (resources/skills/tdd-pipeline/scripts/mutate.py).

Each test builds a small git project in a temporary directory, commits a change, and
runs the script's main() on it.
"""

import importlib.util
import subprocess
from pathlib import Path
from types import ModuleType

import pytest
from hamcrest import assert_that, equal_to

MUTATE_PATH = (Path(__file__).parents[1]
               / "resources" / "skills" / "tdd-pipeline" / "scripts" / "mutate.py")

CODE = '''def grade(score: int) -> str:
    if score > 90:
        return "A"
    return "B"
'''

TESTS = '''import sys

sys.path.insert(0, "src")

from demo.calc import grade  # noqa: E402


def test_a() -> None:
    assert grade(95) == "A"
'''


def load_mutate() -> ModuleType:
    spec = importlib.util.spec_from_file_location("mutate", MUTATE_PATH)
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


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A green project with one committed history entry, ready for a second commit."""
    monkeypatch.chdir(tmp_path)
    Path("src/demo").mkdir(parents=True)
    Path("tests").mkdir()
    write("src/demo/__init__.py", "")
    write("src/demo/calc.py", CODE)
    write("tests/test_calc.py", TESTS)
    write(".gitignore", "__pycache__/\n")
    git("init", "-q", "-b", "main")
    commit_all("Initial")
    return tmp_path


def test_commit_that_changes_no_source_has_nothing_to_mutate_and_passes(
        project: Path) -> None:
    mutate = load_mutate()
    write("README.md", "A demo project.\n")
    commit_all("Add a readme")

    status = mutate.main([])

    assert_that(status, equal_to(0))
