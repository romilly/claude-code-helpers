---
name: logging
description: Logging via a port and adapter (LoggingPort, StandardLogging, FakeLogger). Use when adding logging to a Python project that follows hexagonal architecture and TDD.
---

# Logging via Port and Adapter

Use when adding logging to a Python project that follows hexagonal architecture and TDD.

## Principle

Never use Python's `logging` module directly in domain or application code. Instead, define a `LoggingPort` abstraction, implement it with a real adapter (`StandardLogging`) for production, and a fake (`FakeLogger`) for tests. This keeps domain code decoupled from the logging framework and makes log output testable.

## Step 1: Define the LoggingPort

Create an abstract port with one method per log level. Keep the interface minimal — just `message: str`, no kwargs.

```python
# src/<package>/ports/logging_port.py
from abc import ABC, abstractmethod


class LoggingPort(ABC):
    @abstractmethod
    def debug(self, message: str) -> None: ...

    @abstractmethod
    def info(self, message: str) -> None: ...

    @abstractmethod
    def warning(self, message: str) -> None: ...

    @abstractmethod
    def error(self, message: str) -> None: ...
```

## Step 2: Create the FakeLogger (TDD — write this first)

The fake records `(level, message)` tuples for test assertions.

```python
# tests/adapters/fake_logger.py
from <package>.ports.logging_port import LoggingPort


class FakeLogger(LoggingPort):
    def __init__(self) -> None:
        self.messages: list[tuple[str, str]] = []

    def debug(self, message: str) -> None:
        self.messages.append(("debug", message))

    def info(self, message: str) -> None:
        self.messages.append(("info", message))

    def warning(self, message: str) -> None:
        self.messages.append(("warning", message))

    def error(self, message: str) -> None:
        self.messages.append(("error", message))
```

## Step 3: Create the StandardLogging adapter

A thin wrapper around Python's `logging.getLogger`. This adapter does NOT configure handlers — the caller (entry point) is responsible for configuring handlers, levels, and formatters on the underlying logger before passing it in.

```python
# src/<package>/adapters/standard_logging.py
import logging

from <package>.ports.logging_port import LoggingPort


class StandardLogging(LoggingPort):
    def __init__(self, name: str) -> None:
        self._logger = logging.getLogger(name)

    def debug(self, message: str) -> None:
        self._logger.debug(message)

    def info(self, message: str) -> None:
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    def error(self, message: str) -> None:
        self._logger.error(message)
```

## Step 4: Inject the logger into components

Pass `LoggingPort` as a required constructor parameter. Components depend on the port, never on `logging` directly.

```python
class MyService:
    def __init__(self, logger: LoggingPort) -> None:
        self._logger = logger

    def do_work(self) -> None:
        self._logger.info("Starting work...")
        # ...
        self._logger.warning("Something unexpected")
```

## Step 5: Configure logging in the entry point

The entry point (script, web app runner) is the only place that imports `logging` and configures handlers. This is the "caller configures handler" pattern.

```python
# scripts/run_app.py
import logging
from <package>.adapters.standard_logging import StandardLogging

# Configure the underlying Python logger here
handler = logging.FileHandler("app.log")
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
logging.getLogger("my_app").addHandler(handler)
logging.getLogger("my_app").setLevel(logging.INFO)

# Create the port adapter and inject it
logger = StandardLogging("my_app")
service = MyService(logger=logger)
```

### Log files, and keeping tests out of them

- **The log directory is a parameter.** Put file-handler setup in a function that takes the directory, e.g. `configure_file_logging(log_dir: Path, logger_name: str) -> logging.Handler`. It creates the directory if needed and returns the handler so callers can detach it. Only the entry point passes the production directory (e.g. `Path("logs")`).
- **Tests never write to the production log directory.** Components get a `FakeLogger`. An entry point takes an optional injected logger (`main(argv, *, logger: LoggingPort | None = None)`) and configures file logging only when none is given, so tests that pass a `FakeLogger` never create the log file. Tests of the file-handler setup pass pytest's `tmp_path` and a logger name unique to the test, and remove and close the returned handler afterwards so it can't leak into other tests.
- **Production log directories go in `.gitignore`.**
- **A terminal UI (e.g. Textual) logs to a file, never to the console**, because log lines written to the terminal corrupt the screen. Give file log lines timestamps.

## Step 6: Test with FakeLogger

Use PyHamcrest `has_item` to assert specific log messages without being brittle about the full list.

```python
from hamcrest import assert_that, equal_to, has_item
from tests.adapters.fake_logger import FakeLogger


def test_logs_warning_when_something_fails() -> None:
    logger = FakeLogger()
    service = MyService(logger=logger)
    service.do_risky_thing()
    expected: tuple[str, str] = ("warning", "Something went wrong")
    assert_that(logger.messages, has_item(equal_to(expected)))
```

Under strict pyright, `has_item(("warning", "..."))` fails: the bare tuple is inferred as a tuple of literal types, so the matcher's type doesn't match `list[tuple[str, str]]`. Wrapping the expected value in `equal_to` fixes it; typing the tuple alone is not enough.

## Key principles

- **Domain and application code** depend on `LoggingPort`, never on `import logging`
- **StandardLogging** is a thin wrapper — it does not configure handlers
- **Caller configures handlers** — the entry point sets up file/console handlers, levels, and formatters on the Python logger before creating `StandardLogging`
- **Log directory is a parameter** — tests inject `FakeLogger` or pass `tmp_path`, and never write to the production log directory, which is gitignored
- **A TUI logs to a file**, never the console
- **FakeLogger** stores `(level, message)` tuples — simple and easy to assert against
- **Logger is required** — pass it as a constructor parameter, not optional
- **Replace print statements** with appropriate logger calls when adding logging
- **Log at appropriate levels**: `error` for failures, `warning` for recoverable issues, `info` for key steps, `debug` for detail
