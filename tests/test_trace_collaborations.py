"""Tests for the collaboration tracer (resources/skills/rdd/scripts/trace_collaborations.py)."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from hamcrest import assert_that, contains_inanyorder, empty, equal_to, has_entries

from tests.collab_example import (
    AuditingPaymentGateway,
    Basket,
    FakePaymentGateway,
    Ledger,
    PlaceOrder,
)

TRACER_PATH = (Path(__file__).parents[1]
               / "resources" / "skills" / "rdd" / "scripts" / "trace_collaborations.py")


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


EdgeFields = tuple[str, str, str, str, int]


def edges_of(tracer: object) -> list[EdgeFields]:
    return [tuple(e)[:5] for e in tracer.edges()]  # type: ignore[attr-defined]


def test_records_collaborations_with_the_callee_class_its_role_and_counts():
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    expected: list[EdgeFields] = [
        ("PlaceOrder", "Basket", "Basket", "total", 2),
        ("PlaceOrder", "FakePaymentGateway", "PaymentGateway", "charge", 2),
    ]
    assert_that(edges_of(tracer), contains_inanyorder(*expected))


def test_records_the_concrete_class_as_caller_even_when_it_implements_a_port():
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        PlaceOrder(AuditingPaymentGateway(Ledger())).place(Basket([5]))
    expected: list[EdgeFields] = [
        ("PlaceOrder", "Basket", "Basket", "total", 1),
        ("PlaceOrder", "AuditingPaymentGateway", "PaymentGateway", "charge", 1),
        ("AuditingPaymentGateway", "Ledger", "Ledger", "record", 1),
    ]
    assert_that(edges_of(tracer), contains_inanyorder(*expected))


def test_records_construction_separately_from_requests():
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        order = PlaceOrder(FakePaymentGateway())
        order.make_basket([1])
    assert_that(edges_of(tracer), empty())
    assert_that(tracer.creations(), contains_inanyorder(("PlaceOrder", "Basket", 1)))


class Shopper:
    def shop(self, basket: Basket) -> int:
        return basket.total()


def test_ignores_callers_in_excluded_modules():
    with tc.CollaborationTracer("tests") as everything:
        Shopper().shop(Basket([1]))
    with tc.CollaborationTracer("tests", exclude=("tests.test_",)) as without_tests:
        Shopper().shop(Basket([1]))
    assert_that([e.caller for e in everything.edges()], contains_inanyorder("Shopper"))
    assert_that(without_tests.edges(), empty())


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
    assert_that(saved["edges"][0], has_entries(caller="PlaceOrder", calls=2))


def write_card(path: Path, candidate: str, collaborators: str) -> Path:
    path.write_text(
        f"## Candidate: {candidate}\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        f"| Do things | doing | {collaborators} |\n"
    )
    return path


def test_a_card_may_name_any_package_base_class_of_the_callee(tmp_path: Path):
    card = write_card(tmp_path / "card.md", "PlaceOrder", "Priced, PaymentGateway")
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    assert_that(tc.compare_with_cards(tracer.edges(), [card]), empty())


def test_reports_only_classes_that_have_cards(tmp_path: Path):
    card = write_card(tmp_path / "card.md", "Ledger", "—")
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    assert_that(tc.compare_with_cards(tracer.edges(), [card]), empty())


def test_reads_collaborators_written_as_markdown_links():
    cards = tc.read_cards(
        "## Candidate: PlaceOrder\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Take payment | doing | [PaymentGateway](#candidate-paymentgateway) (dependency), "
        "[Basket](#candidate-basket) |\n"
    )
    assert_that(cards, equal_to({"PlaceOrder": {"PaymentGateway", "Basket"}}))


def test_does_not_check_role_cards_whose_calls_come_from_their_players(tmp_path: Path):
    card = tmp_path / "card.md"
    card.write_text(
        "## Candidate: PaymentGateway\n\n"
        "- Kind: role\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Record each charge | doing | Ledger |\n"
    )
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    assert_that(tc.compare_with_cards(tracer.edges(), [card]), empty())


def test_a_class_without_a_card_is_checked_against_its_nearest_carded_base_class(tmp_path: Path):
    card = tmp_path / "card.md"
    card.write_text(
        "## Candidate: PaymentGateway\n\n"
        "- Kind: object\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Charge | doing | Basket |\n"
    )
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        PlaceOrder(AuditingPaymentGateway(Ledger())).place(Basket([5]))
    assert_that(tc.compare_with_cards(tracer.edges(), [card]), equal_to({
        "PaymentGateway": {"not_on_card": ["Ledger"], "never_used": ["Basket"]},
    }))


def test_does_not_check_module_cards(tmp_path: Path):
    card = tmp_path / "card.md"
    card.write_text(
        "## Candidate: web_glue\n\n"
        "- Kind: module\n\n"
        "| Responsibility | Kind | Collaborators |\n"
        "| --- | --- | --- |\n"
        "| Render | doing | Basket |\n"
    )
    with tc.CollaborationTracer("tests.collab_example") as tracer:
        place_two_orders()
    assert_that(tc.compare_with_cards(tracer.edges(), [card]), empty())
