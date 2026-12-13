"""Tests for the collaboration tracer (resources/skills/crc-cards/scripts/trace_collaborations.py)."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from hamcrest import assert_that, contains_inanyorder, empty, equal_to, has_entries

from tests.collab_example import Basket, FakePaymentGateway, PlaceOrder

TRACER_PATH = (Path(__file__).parents[1]
               / "resources" / "skills" / "crc-cards" / "scripts" / "trace_collaborations.py")


def load_tracer() -> ModuleType:
    spec = importlib.util.spec_from_file_location("trace_collaborations", TRACER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["trace_collaborations"] = module
    spec.loader.exec_module(module)
    return module


tc = load_tracer()


def place_two_orders() -> None:
    order = PlaceOrder(FakePaymentGateway())
    order.place(Basket([1, 2]))
    order.place(Basket([3]))


def traced_edges() -> list[tuple[str, str, str, int]]:
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    return [(e.caller, e.callee, e.method, e.count) for e in tracer.edges()]


def test_records_collaborations_between_classes_as_roles_with_counts():
    assert_that(traced_edges(), contains_inanyorder(
        ("PlaceOrder", "Basket", "total", 2),
        ("PlaceOrder", "PaymentGateway", "charge", 2),
    ))


def test_ignores_calls_after_the_tracer_stops():
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        pass
    place_two_orders()
    assert_that(tracer.edges(), empty())


def test_compares_observed_collaborators_with_crc_cards(tmp_path: Path):
    cards = tmp_path / "place-order.md"
    cards.write_text(
        "# Place order\n\n"
        "## Candidate: PlaceOrder\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Take payment | doing | PaymentGateway (dependency) |\n"
        "| Announce order placed | doing | OrderEvents (notification) |\n\n"
        "## Candidate: Basket\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Total its prices | knowing | — |\n"
    )
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()

    report = tc.compare_with_cards(tracer.edges(), [cards])

    assert_that(report, equal_to({
        "PlaceOrder": {"not_on_card": ["Basket"], "never_used": ["OrderEvents"]},
    }))


def test_saves_edges_as_json(tmp_path: Path):
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    out = tmp_path / "collaborations.json"

    tracer.save(out)

    import json
    saved = json.loads(out.read_text())
    assert_that(saved[0], has_entries(caller="PlaceOrder", count=2))
