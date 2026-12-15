"""Draw the import graph of a package's components, for the architecture overview.

Needs Python 3.10 or later and nothing outside the standard library. Run it from the
project root:

    python import_graph.py src shop        # components two levels down: domain.cart
    python import_graph.py src shop 1      # top-level components: domain, ports

It prints a Mermaid flowchart of which components import which, then the third-party
packages each component imports. A component is a module or subpackage, named relative
to the package and cut to the given depth; imports within one component are ignored.
Imports inside `if TYPE_CHECKING:` count: they are still dependencies.
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ImportGraph:
    edges: set[tuple[str, str]] = field(default_factory=lambda: set[tuple[str, str]]())
    external: dict[str, set[str]] = field(default_factory=lambda: dict[str, set[str]]())


def import_graph(src: Path, package: str, depth: int = 2) -> ImportGraph:
    graph = ImportGraph()
    paths = sorted((src / package).rglob("*.py"))
    modules = {module_name(path.relative_to(src)) for path in paths}
    for path in paths:
        module = module_name(path.relative_to(src))
        here = component(module, package, depth)
        for imported in imports_of(path, module, modules):
            top = imported.split(".")[0]
            if top == package:
                there = component(imported, package, depth)
                if there and there != here:
                    graph.edges.add((here, there))
            elif top not in sys.stdlib_module_names:
                graph.external.setdefault(here, set()).add(top)
    return graph


def module_name(relative: Path) -> str:
    parts = list(relative.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def component(module: str, package: str, depth: int) -> str:
    return ".".join(module.split(".")[1:depth + 1]) if module.startswith(package) else ""


def imports_of(path: Path, module: str, modules: set[str]) -> list[str]:
    is_package = path.name == "__init__.py"
    found: list[str] = []
    for node in ast.walk(ast.parse(path.read_text(), str(path))):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = resolve(node, module, is_package)
            for alias in node.names:  # from a import b: b may be a module
                submodule = f"{base}.{alias.name}"
                found.append(submodule if submodule in modules else base)
    return found


def resolve(node: ast.ImportFrom, module: str, is_package: bool) -> str:
    if node.level == 0:
        return node.module or ""
    parts = module.split(".")
    keep = len(parts) - node.level + (1 if is_package else 0)
    return ".".join(parts[:keep] + ([node.module] if node.module else []))


def to_mermaid(graph: ImportGraph) -> str:
    lines = ["```mermaid", "flowchart LR"]
    lines += [f"    {a} --> {b}" for a, b in sorted(graph.edges)]
    return "\n".join(lines) + "\n```\n"


def external_table(graph: ImportGraph) -> str:
    rows = [f"| {name} | {', '.join(sorted(pkgs))} |"
            for name, pkgs in sorted(graph.external.items())]
    return "\n".join(["| Component | Third-party imports |", "| --- | --- |", *rows]) + "\n"


if __name__ == "__main__":
    args = sys.argv[1:]
    result = import_graph(Path(args[0]), args[1], int(args[2]) if len(args) > 2 else 2)
    print(to_mermaid(result))
    print(external_table(result))
