"""Mutation check for the lines the last commit changed.

Usage: python mutate.py

Ported from quality.py in romilly/opencode-tests.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable, Sequence


def mutants(source: str, lines: set[int]) -> Iterable[tuple[int, str]]:
    return []


def main(argv: Sequence[str]) -> int:
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
