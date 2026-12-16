"""Tests for the pipeline's mutation check (resources/skills/tdd-pipeline/scripts/mutate.py).

Each test builds a small git project in a temporary directory, commits a change, and
runs the script's main() on it.
"""

from pathlib import Path

import pytest
from hamcrest import assert_that, contains_inanyorder, contains_string, empty, equal_to

from tests.helpers import commit_all, git, load_script, write

MUTATE_PATH = (Path(__file__).parents[1]
               / "resources" / "skills" / "tdd-pipeline" / "scripts" / "mutate.py")

mutate = load_script("mutate", MUTATE_PATH)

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
    write("README.md", "A demo project.\n")
    commit_all("Add a readme")

    status = mutate.main([])

    assert_that(status, equal_to(0))


def test_mutant_the_tests_miss_is_listed_and_fails_the_run(
        project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write("src/demo/calc.py", CODE + (
        "\n"
        "def is_adult(age: int, limit: int) -> bool:\n"
        "    return (age  # years\n"
        "            >= limit)\n"))
    commit_all("Add is_adult")

    status = mutate.main([])

    assert_that(status, equal_to(1))
    assert_that(capsys.readouterr().out, contains_string(
        "src/demo/calc.py:7: return (age  # years  ->  return age < limit\n"))


def test_source_with_no_mutation_sites_has_no_mutants() -> None:
    source = 'GREETING = "hello"\nNAME = GREETING\n'

    result = mutate.mutants(source, {1, 2})

    assert_that(list(result), empty())


@pytest.mark.parametrize("operator, opposite", [
    ("==", "!="),
    ("!=", "=="),
    ("<", ">="),
    ("<=", ">"),
    (">", "<="),
    (">=", "<"),
    ("in", "not in"),
    ("not in", "in"),
    ("is", "is not"),
    ("is not", "is"),
])
def test_each_comparison_operator_is_flipped_to_its_opposite(
        operator: str, opposite: str) -> None:
    source = f"def check(a, b):\n    return a {operator} b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result),
                equal_to([(2, f"def check(a, b):\n    return a {opposite} b")]))


def test_comparison_on_unchanged_line_is_left_alone() -> None:
    source = "def check(a, b):\n    return a < b\n"

    result = mutate.mutants(source, {1})

    assert_that(list(result), empty())


def test_comparison_spanning_a_changed_line_is_mutated() -> None:
    source = "def check(a, b):\n    return (a\n            < b)\n"

    result = mutate.mutants(source, {3})

    assert_that(list(result),
                equal_to([(2, "def check(a, b):\n    return a >= b")]))


def test_each_mutation_site_gives_its_own_mutant() -> None:
    source = "def check(a, b):\n    x = a < b\n    y = a == b\n    return x\n"

    result = mutate.mutants(source, {2, 3})

    assert_that(list(result), equal_to([
        (2, "def check(a, b):\n    x = a >= b\n    y = a == b\n    return x"),
        (3, "def check(a, b):\n    x = a < b\n    y = a != b\n    return x"),
    ]))


def test_chained_comparison_gives_one_mutant_per_operator_each_with_one_flip() -> None:
    source = "def check(a, b, c):\n    return a < b < c\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to([
        (2, "def check(a, b, c):\n    return a >= b < c"),
        (2, "def check(a, b, c):\n    return a < b >= c"),
    ]))


@pytest.mark.parametrize("operator, swapped", [
    ("+", "-"),
    ("-", "+"),
    ("*", "/"),
    ("/", "*"),
    ("//", "*"),
])
def test_arithmetic_operators_are_swapped(operator: str, swapped: str) -> None:
    source = f"def calc(a, b):\n    return a {operator} b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result),
                equal_to([(2, f"def calc(a, b):\n    return a {swapped} b")]))


@pytest.mark.parametrize("operator, swapped", [
    ("%", "/"),
    ("**", "*"),
    ("<<", ">>"),
    (">>", "<<"),
    ("&", "|"),
    ("|", "&"),
    ("^", "&"),
])
def test_remaining_arithmetic_operators_are_swapped(operator: str, swapped: str) -> None:
    source = f"def calc(a, b):\n    return a {operator} b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result),
                equal_to([(2, f"def calc(a, b):\n    return a {swapped} b")]))


def test_matrix_multiplication_is_left_alone() -> None:
    source = "def calc(a, b):\n    return a @ b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), empty())


@pytest.mark.parametrize("operator, swapped", [
    ("+=", "-="),
    ("*=", "/="),
    ("//=", "*="),
    ("|=", "&="),
])
def test_augmented_assignments_are_swapped(operator: str, swapped: str) -> None:
    source = f"def calc(a, b):\n    a {operator} b\n    return a\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to(
        [(2, f"def calc(a, b):\n    a {swapped} b\n    return a")]))


def test_arithmetic_on_unchanged_line_is_left_alone() -> None:
    source = "def calc(a, b):\n    return a + b\n"

    result = mutate.mutants(source, {1})

    assert_that(list(result), empty())


def test_nested_arithmetic_gives_one_mutant_per_operator() -> None:
    source = "def calc(a, b, c):\n    a += b * c\n    return a\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), contains_inanyorder(
        (2, "def calc(a, b, c):\n    a -= b * c\n    return a"),
        (2, "def calc(a, b, c):\n    a += b / c\n    return a"),
    ))


def test_arithmetic_inside_a_comparison_gives_a_mutant_for_each_operator() -> None:
    source = "def check(a, b, c, d):\n    return a + b * c < d\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), contains_inanyorder(
        (2, "def check(a, b, c, d):\n    return a + b * c >= d"),
        (2, "def check(a, b, c, d):\n    return a - b * c < d"),
        (2, "def check(a, b, c, d):\n    return a + b / c < d"),
    ))


@pytest.mark.parametrize("operator, swapped", [
    ("and", "or"),
    ("or", "and"),
])
def test_and_and_or_are_swapped(operator: str, swapped: str) -> None:
    source = f"def check(a, b):\n    return a {operator} b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result),
                equal_to([(2, f"def check(a, b):\n    return a {swapped} b")]))


def test_nested_boolean_operators_give_one_mutant_per_operator() -> None:
    source = "def check(a, b, c):\n    return a and (b or c)\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), contains_inanyorder(
        (2, "def check(a, b, c):\n    return a or (b or c)"),
        (2, "def check(a, b, c):\n    return a and (b and c)"),
    ))


def test_not_is_dropped() -> None:
    source = "def check(a):\n    return not a\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to([(2, "def check(a):\n    return a")]))


@pytest.mark.parametrize("operator", ["-", "+", "~"])
def test_other_unary_operators_are_left_alone(operator: str) -> None:
    source = f"def calc(a):\n    return {operator}a\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), empty())


def test_not_around_a_comparison_gives_a_mutant_for_each() -> None:
    source = "def check(a, b):\n    return not a < b\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), contains_inanyorder(
        (2, "def check(a, b):\n    return a < b"),
        (2, "def check(a, b):\n    return not a >= b"),
    ))


def test_numbers_are_incremented() -> None:
    source = "def limit():\n    return 10\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to([(2, "def limit():\n    return 11")]))


def test_booleans_are_flipped_not_incremented() -> None:
    source = "def enabled():\n    return True\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to([(2, "def enabled():\n    return False")]))


def test_floats_are_incremented_too() -> None:
    source = "def rate():\n    return 0.5\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), equal_to([(2, "def rate():\n    return 1.5")]))


def test_float_too_large_to_change_when_incremented_gives_no_mutant() -> None:
    source = "def big():\n    return 1e16\n"

    result = mutate.mutants(source, {2})

    assert_that(list(result), empty())
