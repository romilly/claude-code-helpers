"""Tests for the import graph (resources/skills/arch-sync/scripts/import_graph.py)."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest
from hamcrest import (
    assert_that,
    contains_inanyorder,
    contains_string,
    equal_to,
    has_entries,
)

GRAPH_PATH = (Path(__file__).parents[1]
              / "resources" / "skills" / "arch-sync" / "scripts" / "import_graph.py")


def load_graph() -> ModuleType:
    spec = importlib.util.spec_from_file_location("import_graph", GRAPH_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["import_graph"] = module
    spec.loader.exec_module(module)
    return module


ig = load_graph()


def write(root: Path, relative: str, source: str = "") -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)


@pytest.fixture
def src(tmp_path: Path) -> Path:
    write(tmp_path, "shop/__init__.py")
    write(tmp_path, "shop/domain/__init__.py")
    write(tmp_path, "shop/domain/cart.py", "from shop.ports.prices import PriceList\n")
    write(tmp_path, "shop/ports/__init__.py")
    write(tmp_path, "shop/ports/prices.py", "from abc import ABC\n")
    write(tmp_path, "shop/adapters/__init__.py")
    write(tmp_path, "shop/adapters/postgres.py",
          "import psycopg\nfrom ..ports.prices import PriceList\n")
    write(tmp_path, "shop/adapters/web.py",
          "from fastapi import FastAPI\nfrom shop.domain import cart\n")
    write(tmp_path, "shop/app.py",
          "from .adapters.postgres import PgPrices\nfrom .adapters import web\n")
    return tmp_path


def test_collapses_imports_to_components_two_levels_below_the_package(src: Path):
    graph = ig.import_graph(src, "shop")
    assert_that(graph.edges, contains_inanyorder(
        ("domain.cart", "ports.prices"),
        ("adapters.postgres", "ports.prices"),
        ("adapters.web", "domain.cart"),
        ("app", "adapters.postgres"),
        ("app", "adapters.web"),
    ))


def test_collapses_to_top_level_components_at_depth_one(src: Path):
    graph = ig.import_graph(src, "shop", depth=1)
    assert_that(graph.edges, contains_inanyorder(
        ("domain", "ports"),
        ("adapters", "ports"),
        ("adapters", "domain"),
        ("app", "adapters"),
    ))


def test_records_third_party_imports_per_component_but_not_the_standard_library(src: Path):
    graph = ig.import_graph(src, "shop", depth=1)
    assert_that(graph.external, equal_to({"adapters": {"fastapi", "psycopg"}}))


def test_ignores_imports_within_one_component(tmp_path: Path):
    write(tmp_path, "shop/domain/cart.py", "from shop.domain.money import Money\n")
    write(tmp_path, "shop/domain/money.py")
    assert_that(ig.import_graph(tmp_path, "shop", depth=1).edges, equal_to(set()))


def test_shows_third_party_imports_in_the_domain(tmp_path: Path):
    write(tmp_path, "shop/domain/cart.py", "import sqlalchemy.orm\n")
    graph = ig.import_graph(tmp_path, "shop")
    assert_that(graph.external, has_entries({"domain.cart": {"sqlalchemy"}}))


def test_draws_the_edges_as_a_mermaid_flowchart(src: Path):
    mermaid = ig.to_mermaid(ig.import_graph(src, "shop", depth=1))
    assert mermaid.startswith("```mermaid\nflowchart LR\n")
    assert_that(mermaid, contains_string("    adapters --> ports\n"))
    assert_that(mermaid, contains_string("    app --> adapters\n"))
