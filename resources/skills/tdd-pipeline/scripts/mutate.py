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
_ARITHMETIC: dict[type[ast.operator], type[ast.operator]] = {
    ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
    ast.FloorDiv: ast.Mult, ast.Mod: ast.Div, ast.Pow: ast.Mult,
    ast.LShift: ast.RShift, ast.RShift: ast.LShift, ast.BitAnd: ast.BitOr,
    ast.BitOr: ast.BitAnd, ast.BitXor: ast.BitAnd}


def _touches(node: ast.expr | ast.stmt, lines: set[int]) -> bool:
    return bool(lines & set(range(node.lineno, (node.end_lineno or node.lineno) + 1)))


class _Mutator(ast.NodeTransformer):
    """Counts mutation sites in visiting order, and mutates only the one numbered `target`."""

    def __init__(self, target: int, lines: set[int]) -> None:
        self.target = target
        self.lines = lines
        self.sites = 0
        self.hit_line = 0

    def _hit(self, node: ast.expr | ast.stmt) -> bool:
        """Count `node` as a site if it is on a changed line; True only for the targeted one."""
        if not _touches(node, self.lines):
            return False
        hit = self.sites == self.target
        if hit:
            self.hit_line = node.lineno
        self.sites += 1
        return hit

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        for i, op in enumerate(node.ops):
            if self._hit(node):
                node.ops[i] = _COMPARE[type(op)]()
        return self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        self._swap_arithmetic(node)
        return self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> ast.AST:
        self._swap_arithmetic(node)
        return self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
        if self._hit(node):
            node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
        return self.generic_visit(node)

    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.AST:
        drop = isinstance(node.op, ast.Not) and self._hit(node)
        self.generic_visit(node)
        return node.operand if drop else node

    def visit_Constant(self, node: ast.Constant) -> ast.AST:
        value = node.value
        if isinstance(value, bool):
            if self._hit(node):
                node.value = not value
        elif isinstance(value, (int, float)) and value + 1 != value and self._hit(node):
            node.value = value + 1
        return node

    def _swap_arithmetic(self, node: ast.BinOp | ast.AugAssign) -> None:
        if type(node.op) in _ARITHMETIC and self._hit(node):
            node.op = _ARITHMETIC[type(node.op)]()


def mutants(source: str, lines: set[int]) -> Iterable[tuple[int, str]]:
    count = _Mutator(-1, lines)
    count.visit(ast.parse(source))
    result: list[tuple[int, str]] = []
    for target in range(count.sites):
        mutator = _Mutator(target, lines)
        mutated = mutator.visit(ast.parse(source))
        result.append((mutator.hit_line, ast.unparse(ast.fix_missing_locations(mutated))))
    return result


def main(argv: Sequence[str]) -> int:
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
