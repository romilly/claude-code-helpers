"""Trace which classes collaborate at run time, and compare the result with CRC cards.

Needs Python 3.12 or later (it uses sys.monitoring). Typical use, in a notebook or a
pytest fixture:

    with CollaborationTracer("shop") as tracer:
        run_the_code()
    tracer.save("collaborations.json")
    compare_with_cards(tracer.edges(), Path("design/crc").glob("*.md"))

An edge records that a method of one class called a method of another, within the
package. A class that implements one of the package's abstract base classes is
recorded under that ABC's name, so fakes and real adapters both appear as the role
(port) they play, as on the cards. Calls an object makes on itself are ignored.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
from abc import ABCMeta
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from types import CodeType, FrameType, TracebackType

monitoring = sys.monitoring


@dataclass(frozen=True)
class Edge:
    caller: str
    callee: str
    method: str
    count: int


class CollaborationTracer:
    def __init__(self, package: str) -> None:
        self._package = package
        self._counts: Counter[tuple[str, str, str]] = Counter()
        self._tool_id: int | None = None

    def __enter__(self) -> CollaborationTracer:
        self.start()
        return self

    def __exit__(self, exc_type: type[BaseException] | None,
                 exc: BaseException | None, tb: TracebackType | None) -> None:
        self.stop()

    def start(self) -> None:
        tool_id = _free_tool_id()
        monitoring.use_tool_id(tool_id, "trace_collaborations")
        monitoring.register_callback(tool_id, monitoring.events.PY_START, self._on_start)
        monitoring.set_events(tool_id, monitoring.events.PY_START)
        monitoring.restart_events()
        self._tool_id = tool_id

    def stop(self) -> None:
        if self._tool_id is None:
            return
        monitoring.set_events(self._tool_id, 0)
        monitoring.register_callback(self._tool_id, monitoring.events.PY_START, None)
        monitoring.free_tool_id(self._tool_id)
        self._tool_id = None

    def edges(self) -> list[Edge]:
        edges = [Edge(caller, callee, method, count)
                 for (caller, callee, method), count in self._counts.items()]
        return sorted(edges, key=lambda e: (-e.count, e.caller, e.callee, e.method))

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps([asdict(e) for e in self.edges()], indent=2))

    def _on_start(self, code: CodeType, offset: int) -> object:
        frame = _calling_frame()
        if frame is None or not self._in_package(frame) or not _is_method(code):
            return monitoring.DISABLE
        caller_frame = frame.f_back
        if caller_frame is None or not self._in_package(caller_frame):
            return None
        callee: object | None = frame.f_locals.get("self")
        caller: object | None = (caller_frame.f_locals.get("self")
                                 if _is_method(caller_frame.f_code) else None)
        if callee is None or caller is None:
            return None
        caller_role = self._role(type(caller))
        callee_role = self._role(type(callee))
        if caller_role != callee_role:
            self._counts[(caller_role, callee_role, code.co_name)] += 1
        return None

    def _in_package(self, frame: FrameType) -> bool:
        name = str(frame.f_globals.get("__name__", ""))
        return name == self._package or name.startswith(self._package + ".")

    def _role(self, cls: type) -> str:
        for base in cls.__mro__:
            if isinstance(base, ABCMeta) and self._owns(base) and inspect.isabstract(base):
                return base.__name__
        return cls.__name__

    def _owns(self, cls: type) -> bool:
        return cls.__module__ == self._package or cls.__module__.startswith(self._package + ".")


def compare_with_cards(edges: Iterable[Edge],
                       card_files: Iterable[str | Path]) -> dict[str, dict[str, list[str]]]:
    """For each class whose observed collaborators differ from its card, list the
    collaborators that are not on the card and those on the card never used."""
    cards: dict[str, set[str]] = {}
    for card_file in card_files:
        cards.update(read_cards(Path(card_file).read_text()))
    observed: dict[str, set[str]] = {}
    for edge in edges:
        observed.setdefault(edge.caller, set()).add(edge.callee)
    report: dict[str, dict[str, list[str]]] = {}
    for name in sorted(cards.keys() | observed.keys()):
        on_card = cards.get(name, set())
        used = observed.get(name, set())
        if on_card != used:
            report[name] = {"not_on_card": sorted(used - on_card),
                            "never_used": sorted(on_card - used)}
    return report


def read_cards(text: str) -> dict[str, set[str]]:
    """Map each candidate on a card file to the collaborators in its table."""
    cards: dict[str, set[str]] = {}
    current: set[str] | None = None
    for line in text.splitlines():
        heading = re.match(r"##\s+Candidate:\s*(\w+)", line)
        if heading:
            current = cards.setdefault(heading.group(1), set())
        elif line.startswith("## "):
            current = None
        elif current is not None and line.startswith("|"):
            cell = line.strip().strip("|").split("|")[-1]
            for name in cell.split(","):
                name = re.sub(r"\(.*?\)", "", name).strip()
                if re.fullmatch(r"[A-Za-z_]\w*", name) and name != "Collaborators":
                    current.add(name)
    return cards


def _calling_frame() -> FrameType | None:
    here = inspect.currentframe()
    callback = here.f_back if here else None
    return callback.f_back if callback else None


def _is_method(code: CodeType) -> bool:
    return code.co_argcount > 0 and code.co_varnames[0] == "self"


def _free_tool_id() -> int:
    for tool_id in (monitoring.PROFILER_ID, 3, 4, monitoring.OPTIMIZER_ID):
        if monitoring.get_tool(tool_id) is None:
            return tool_id
    raise RuntimeError("no free sys.monitoring tool id")
