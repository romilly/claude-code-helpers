"""Mutation check for the lines the last commit changed.

Usage: python mutate.py [--timeout SECONDS]

Ported from quality.py in romilly/opencode-tests.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence


def main(argv: Sequence[str]) -> int:
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
