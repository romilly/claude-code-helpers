"""Tests for the refactoring quality gate (resources/skills/refactoring/scripts/gate.py).

Each test builds a small git project in a temporary directory, records and tags a
baseline, makes a change, and checks the gate's verdict.
"""

import importlib.util
import os
import subprocess
from pathlib import Path
from types import ModuleType

import pytest
from hamcrest import assert_that, contains_string

GATE_PATH = (Path(__file__).parents[1]
             / "resources" / "skills" / "refactoring" / "scripts" / "gate.py")

ORIGINAL_CODE = '''import os


def grade(score: int) -> str:
    if score > 90:
        return "A"
    else:
        if score > 50:
            return "B"
        else:
            return "C"
'''

TESTS = '''import sys

sys.path.insert(0, "src")

from demo.calc import grade  # noqa: E402


def test_a() -> None:
    assert grade(95) == "A"


def test_b() -> None:
    assert grade(60) == "B"


def test_c() -> None:
    assert grade(10) == "C"
'''


def load_gate() -> ModuleType:
    spec = importlib.util.spec_from_file_location("gate", GATE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = load_gate()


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
    """A green project with a committed, tagged baseline, as the skill's phase 3 leaves it."""
    monkeypatch.chdir(tmp_path)
    Path("src/demo").mkdir(parents=True)
    Path("tests").mkdir()
    write("src/demo/__init__.py", "")
    write("src/demo/calc.py", ORIGINAL_CODE)
    write("tests/test_calc.py", TESTS)
    write(".gitignore", "__pycache__/\n")
    git("init", "-q", "-b", "main")
    commit_all("Initial")
    assert gate.record_baseline()
    commit_all("Refactoring baseline")
    git("tag", "refactor-baseline")
    return tmp_path


def test_unchanged_project_passes(project: Path) -> None:
    assert gate.check()


def test_refactoring_that_moves_existing_issues_passes(project: Path) -> None:
    # The unused import is an accepted baseline issue; it now sits on a different line.
    write("src/demo/calc.py", '''

import os


def grade(score: int) -> str:
    if score > 90:
        return "A"
    if score > 50:
        return "B"
    return "C"
''')
    commit_all("Refactor #1: guard clauses")
    assert gate.check()


def test_behaviour_change_fails(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Same size and same mtime as the original, so Python's bytecode cache from the
    # baseline run would look valid. The gate must still run the new code.
    calc = Path("src/demo/calc.py")
    before = calc.stat()
    write(str(calc), ORIGINAL_CODE.replace('return "C"', 'return "B"'))
    os.utime(calc, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("Tests fail"))


def test_new_ruff_issue_fails(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write("src/demo/calc.py", "import sys\n" + ORIGINAL_CODE)
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("F401 `sys` imported but unused"))


def test_new_pyright_issue_fails(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write("src/demo/calc.py", ORIGINAL_CODE + '\n\nLIMIT: int = "ninety"\n')
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("pyright src/demo/calc.py"))


def test_committed_test_edit_fails(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write("tests/test_calc.py", TESTS.replace('== "C"', 'in ("B", "C")'))
    commit_all("Weaken a test")
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("tests/test_calc.py"))


def test_new_untracked_test_file_fails(project: Path,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    write("tests/test_extra.py", "def test_extra() -> None:\n    pass\n")
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("tests/test_extra.py"))


def test_committed_baseline_edit_fails(project: Path,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    write("REFACTOR-baseline.json", '{"tests_passed": 0, "issues": []}\n')
    commit_all("Loosen the baseline")
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("REFACTOR-baseline.json"))


def test_check_without_tag_fails(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    git("tag", "-d", "refactor-baseline")
    assert not gate.check()
    assert_that(capsys.readouterr().out, contains_string("no git tag refactor-baseline"))


def test_baseline_refused_when_tests_fail(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(tmp_path)
    Path("tests").mkdir()
    write("tests/test_red.py", "def test_red() -> None:\n    assert False\n")
    assert not gate.record_baseline()
    assert not Path("REFACTOR-baseline.json").exists()
    assert_that(capsys.readouterr().out, contains_string("not green"))
