"""Refactoring quality gate.

Run from the project root, inside the project's venv:

    python <skill>/scripts/gate.py baseline   # once, on a clean tree, then commit the file
    python <skill>/scripts/gate.py check      # after every refactoring step

A step passes when:
  * nothing under tests/ (or the baseline file itself) differs from the commit
    tagged refactor-baseline, even if the change has been committed since,
  * pytest passes, and no fewer tests pass than in the baseline,
  * ruff and pyright report nothing that is not already in the baseline.

Issues are compared by (file, rule, message), ignoring line numbers, so code that
merely moves does not count as new. Exit status is 0 for pass, 1 for fail.

The functions can also be imported or pasted into a notebook: call
record_baseline() or check() directly.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

BASELINE_FILE = Path("REFACTOR-baseline.json")
BASELINE_TAG = "refactor-baseline"
TESTS_DIR = "tests"


SKIP_DIRS = {".git", "venv", ".venv", "node_modules"}


def run(*args: str, fresh_bytecode: bool = False) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    if fresh_bytecode:
        # Python trusts a .pyc whose source has the same size and mtime, so a quick,
        # same-size edit could otherwise run the old code. Clear the project's caches
        # and don't write new ones; installed libraries keep theirs.
        clear_project_bytecode()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-m", *args], capture_output=True, text=True,
                          check=False, env=env)


def clear_project_bytecode() -> None:
    for dirpath, dirnames, _ in os.walk("."):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "__pycache__" in dirnames:
            shutil.rmtree(Path(dirpath) / "__pycache__")
            dirnames.remove("__pycache__")


def source_dirs() -> list[str]:
    return ["src"] if Path("src").is_dir() else ["."]


def ruff_issues() -> list[str]:
    result = run("ruff", "check", "--output-format", "json", "--exit-zero")
    if result.returncode != 0:
        raise RuntimeError(f"ruff failed to run:\n{result.stderr}")
    root = Path.cwd()
    return sorted(
        f"ruff {Path(i['filename']).resolve().relative_to(root)} {i['code']} {i['message']}"
        for i in json.loads(result.stdout or "[]")
    )


def pyright_issues() -> list[str]:
    result = run("pyright", "--outputjson", *source_dirs())
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"pyright failed to run:\n{result.stdout}{result.stderr}")
    root = Path.cwd()
    return sorted(
        f"pyright {Path(d['file']).resolve().relative_to(root)} "
        f"{d.get('rule', d['severity'])} {' '.join(d['message'].split())}"
        for d in data.get("generalDiagnostics", [])
        if d["severity"] in ("error", "warning")
    )


def pytest_result() -> tuple[bool, int, str]:
    result = run("pytest", "-q", "-p", "no:cacheprovider", fresh_bytecode=True)
    match = re.search(r"(\d+) passed", result.stdout)
    passed = int(match.group(1)) if match else 0
    summary = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else result.stderr
    return result.returncode == 0, passed, summary


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{result.stderr}")
    return result.stdout


def changed_since_baseline() -> list[str]:
    """Files under tests/, or the baseline file, that differ from the tagged baseline.

    Compares with the tag rather than HEAD, so committing a test edit doesn't hide it.
    """
    paths = [TESTS_DIR, str(BASELINE_FILE)]
    changed = git("diff", "--name-status", BASELINE_TAG, "--", *paths).splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard", "--", *paths).splitlines()
    return [line for line in changed + [f"?\t{u}" for u in untracked]
            if "__pycache__" not in line and not line.endswith(".pyc")]


def record_baseline() -> bool:
    ok, passed, summary = pytest_result()
    if not ok:
        print(f"Tests are not green, so there is no baseline to record: {summary}")
        return False
    baseline = {"tests_passed": passed, "issues": ruff_issues() + pyright_issues()}
    BASELINE_FILE.write_text(json.dumps(baseline, indent=2) + "\n")
    print(f"Baseline: {passed} tests pass, {len(baseline['issues'])} accepted issues.")
    print(f"Now commit {BASELINE_FILE} and tag it before refactoring starts:")
    print(f"    git add {BASELINE_FILE} && git commit -m 'Refactoring baseline'"
          f" && git tag -f {BASELINE_TAG}")
    return True


def check() -> bool:
    if not BASELINE_FILE.exists():
        print(f"FAIL: no {BASELINE_FILE}. Run 'gate.py baseline' on a clean tree first.")
        return False
    baseline = json.loads(BASELINE_FILE.read_text())
    failures: list[str] = []

    if not git("tag", "--list", BASELINE_TAG).strip():
        print(f"FAIL: no git tag {BASELINE_TAG}. Commit the baseline and tag it first.")
        return False
    tampered = changed_since_baseline()
    if tampered:
        failures.append(f"Protected files differ from tag {BASELINE_TAG}:\n    "
                        + "\n    ".join(tampered))

    ok, passed, summary = pytest_result()
    if not ok:
        failures.append(f"Tests fail: {summary}")
    elif passed < baseline["tests_passed"]:
        failures.append(f"Only {passed} tests pass; the baseline had {baseline['tests_passed']}.")

    new = Counter(ruff_issues() + pyright_issues()) - Counter(baseline["issues"])
    if new:
        failures.append("New issues:\n    " + "\n    ".join(sorted(new.elements())))

    if failures:
        print("GATE FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return False
    print(f"GATE PASS: {passed} tests pass, no new ruff or pyright issues, tests unchanged.")
    return True


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    if command not in ("baseline", "check"):
        sys.exit("usage: gate.py baseline | check")
    sys.exit(0 if (record_baseline() if command == "baseline" else check()) else 1)
