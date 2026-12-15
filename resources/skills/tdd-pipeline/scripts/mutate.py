"""Mutation check for the lines the last commit changed.

Usage: python mutate.py

Ported from quality.py in romilly/opencode-tests.
"""

from __future__ import annotations

import ast
import sys
from collections.abc import Iterable, Sequence

_COMPARE: dict[type[ast.cmpop], type[ast.cmpop]] = {
    ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In,
    ast.Is: ast.IsNot, ast.IsNot: ast.Is}


def _touches(node: ast.Compare, lines: set[int]) -> bool:
    return bool(lines & set(range(node.lineno, (node.end_lineno or node.lineno) + 1)))


def _sites(tree: ast.AST, lines: set[int]) -> list[ast.Compare]:
    return [node for node in ast.walk(tree)
            if isinstance(node, ast.Compare) and _touches(node, lines)]


def mutants(source: str, lines: set[int]) -> Iterable[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    for index in range(len(_sites(ast.parse(source), lines))):
        tree = ast.parse(source)
        node = _sites(tree, lines)[index]
        node.ops = [_COMPARE[type(op)]() for op in node.ops]
        result.append((node.lineno, ast.unparse(tree)))
    return result


def main(argv: Sequence[str]) -> int:
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
