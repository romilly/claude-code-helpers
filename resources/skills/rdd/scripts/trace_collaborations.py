"""Trace which classes collaborate at run time, and compare the result with CRC cards.

Needs Python 3.12 or later (it uses sys.monitoring). Typical use, in a notebook or a
pytest fixture:

    with CollaborationTracer("shop") as tracer:
        run_the_code()
    tracer.save("collaborations.json")
    compare_with_cards(tracer.edges(), Path("design/crc").glob("*.md"))

An edge records that a method of one class (the caller) called a method of another
object (the callee), within the package. Each edge also gives the callee's role: the
first abstract base class in the package that the callee's class inherits from, or its
own class if there is none. Fakes and real adapters therefore share a role, which is the
name to use on the cards. Calls an object makes on itself are ignored. Calls to
__init__ are recorded separately, as creations, not as collaborations.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
from abc import ABCMeta
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from types import CodeType, FrameType, TracebackType
from typing import NamedTuple

monitoring = sys.monitoring


class Edge(NamedTuple):
    caller: str
    callee: str
    role: str
    method: str
    calls: int
    ancestors: tuple[str, ...] = ()
    caller_ancestors: tuple[str, ...] = ()


class Creation(NamedTuple):
    creator: str
    created: str
    times: int


class CollaborationTracer:
    def __init__(self, package: str, exclude: tuple[str, ...] = ()) -> None:
        self._package = package
        self._exclude = exclude
        self._counts: Counter[tuple[str, str, str, str]] = Counter()
        self._ancestors: dict[str, tuple[str, ...]] = {}
        self._creations: Counter[tuple[str, str]] = Counter()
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
        edges = [Edge(*key, n, self._ancestors.get(key[1], ()), self._ancestors.get(key[0], ()))
                 for key, n in self._counts.items()]
        return sorted(edges, key=lambda e: (-e.calls, e.caller, e.callee, e.method))

    def creations(self) -> list[Creation]:
        made = [Creation(*key, n) for key, n in self._creations.items()]
        return sorted(made, key=lambda c: (-c.times, c.creator, c.created))

    def save(self, path: str | Path) -> None:
        data = {"edges": [e._asdict() for e in self.edges()],
                "creations": [c._asdict() for c in self.creations()]}
        Path(path).write_text(json.dumps(data, indent=2))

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
        caller_class = type(caller).__name__
        callee_class = type(callee).__name__
        if caller_class == callee_class:
            return None
        if code.co_name == "__init__":
            self._creations[(caller_class, callee_class)] += 1
        else:
            role = self._role(type(callee))
            self._counts[(caller_class, callee_class, role, code.co_name)] += 1
            for obj in (callee, caller):
                if type(obj).__name__ not in self._ancestors:
                    self._ancestors[type(obj).__name__] = tuple(
                        base.__name__ for base in type(obj).__mro__[1:] if self._owns(base))
        return None

    def _in_package(self, frame: FrameType) -> bool:
        name = str(frame.f_globals.get("__name__", ""))
        if name.startswith(self._exclude) and self._exclude:
            return False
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
    """For each class on the cards whose observed collaborators differ from its card,
    list the collaborators not on the card and the card's collaborators never used.

    A card may name the callee's class, its role, or any of its base classes in the
    package. A collaborator missing from the card is reported by its role. A class
    without a card of its own is checked against the card of its nearest base class
    in the package that has one. Only object cards are checked: a role's calls come
    from its players, and a module (`- Kind: module`) makes no calls between
    objects that the tracer can see."""
    cards: dict[str, set[str]] = {}
    for card_file in card_files:
        text = Path(card_file).read_text()
        kinds = card_kinds(text)
        cards.update({name: names for name, names in read_cards(text).items()
                      if kinds.get(name, "object") == "object"})
    used: dict[str, set[str]] = {name: set() for name in cards}
    missing: dict[str, set[str]] = {name: set() for name in cards}
    for edge in edges:
        card = next((name for name in (edge.caller, *edge.caller_ancestors) if name in cards),
                    None)
        if card is None:
            continue
        matches = cards[card] & {edge.callee, edge.role, *edge.ancestors}
        if matches:
            used[card] |= matches
        else:
            missing[card].add(edge.role)
    report: dict[str, dict[str, list[str]]] = {}
    for name in sorted(cards):
        never_used = cards[name] - used[name]
        if missing[name] or never_used:
            report[name] = {"not_on_card": sorted(missing[name]),
                            "never_used": sorted(never_used)}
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
            cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
            for name in cell.split(","):
                name = re.sub(r"\(.*?\)", "", name).strip()
                if re.fullmatch(r"[A-Za-z_]\w*", name) and name != "Collaborators":
                    current.add(name)
    return cards


def card_kinds(text: str) -> dict[str, str]:
    """Map each candidate to the kind on its card (`- Kind: object`, `role` or
    `module`), for the cards that give one."""
    kinds: dict[str, str] = {}
    current = ""
    for line in text.splitlines():
        heading = re.match(r"##\s+Candidate:\s*(\w+)", line)
        kind = re.match(r"-\s*Kind:\s*(\w+)", line)
        if heading:
            current = heading.group(1)
        elif kind and current:
            kinds[current] = kind.group(1)
    return kinds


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
