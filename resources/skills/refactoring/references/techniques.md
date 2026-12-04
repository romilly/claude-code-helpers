# Refactoring Techniques

The catalogue of transformations. `SKILL.md` covers the process; this file covers what to do once a smell has been diagnosed. Numbered sections are referred to from `smells.md` and from plan rows.

## Baby Steps for Introducing a Hierarchy

For hierarchy introductions, the pattern is:
1. Add the base class / ABC — no behaviour change
2. Add inheritance to one subclass — no behaviour change
3. Add the polymorphic method to that subclass — still delegates to existing code
4. Replace one isinstance check with the polymorphic call — test
5. Repeat steps 2-4 for each subclass
6. Once all subclasses are done, make the method abstract
7. Remove the now-unused executor methods

## General Code Smells

### 1. isinstance Chains → Dictionary Dispatch or Polymorphism

**Smell**: Multiple `isinstance` checks dispatching to type-specific methods. isinstance outside of `__eq__` is always a code smell — it implies procedural dispatch where polymorphism would be clearer. The same applies to `hasattr`.

**Option A — Dictionary dispatch** (when types are external, e.g. AST nodes):

```python
_node_handlers = {
    ast.ClassDef: _handle_class_def,
    ast.FunctionDef: _handle_function_def,
}
for node in ast.walk(tree):
    handler = _node_handlers.get(type(node))
    if handler:
        handler(node, defined, graph)
```

**Option B — Polymorphic method** (when you own the types):

```python
class Handler(ABC):
    @abstractmethod
    def handle(self) -> Result: ...

class TypeA(Handler):
    def handle(self) -> Result: ...
```

The dispatch site becomes `value.handle()` — one line, no isinstance.

### 2. Complex Boolean Conditions → Named Helper Functions

**Smell**: Long boolean expression that's hard to understand.

**Refactoring**: Extract to a well-named function. Use `TypeGuard` when the condition narrows a type:

```python
def _is_self_method_call(func: ast.expr, class_name: str | None) -> TypeGuard[ast.Attribute]:
    """Check if func is a self.method() call within a class."""
    return (type(func) is ast.Attribute
            and type(func.value) is ast.Name
            and func.value.id == "self"
            and class_name is not None)
```

### 3. Functions with Shared State → Class with Methods

**Smell**: Multiple functions passing the same state through parameters.

**Refactoring**: Create a class with state as fields. Methods access state directly instead of receiving it as parameters.

### 4. Accumulator Parameter → Instance Field

**Smell**: Passing a mutable collection through multiple methods to accumulate results.

**Refactoring**: Make the accumulator a field, reset at start of operation. Note: this makes the class not thread-safe.

### 5. Inline Type Check → Named Predicate

**Smell**: `type(x) is SomeType` scattered through code.

**Refactoring**: Extract to named predicates with TypeGuard:

```python
def _is_call(node: ast.AST) -> TypeGuard[ast.Call]:
    return type(node) is ast.Call
```

## Type Hierarchy Refactorings

### 6. `object` / `Any` Type Hints → Proper Type Hierarchies

**Smell**: Parameters or fields typed `object` or `Any` because the code handles several types.

**Ask**: Is there a concept these types share? Can the caller's type tell you what to do?

**Refactoring**: Create a base class with the discriminating method:

```python
class APLValue(ABC):
    @abstractmethod
    def name_class(self) -> int: ...

def process(self, value: APLValue) -> int:
    return value.name_class()
```

**Diagnostic**: Run `pyright` with the tighter type — the errors show you every call site that needs attention.

### 7. Raw Primitives on Internal Interfaces → Wrapper Types

**Smell**: Raw strings (or ints, etc.) flowing through internal code where they represent a domain concept.

**Refactoring**: Wrap at the source, unwrap only at the leaf where the raw value is consumed:

```python
items.append(Adverb(op))  # wrap at entry
# ...
return dispatch(self.operator.symbol, ...)  # unwrap at leaf
```

**Principle**: Wrap once at the boundary, propagate the wrapper everywhere, unwrap only at the final consumer.

### 8. Parallel Hierarchies → Single Hierarchy with Multiple Roles

**Smell**: Two (or more) type hierarchies representing the same domain content. Common shapes:
- Monadic-vs-dyadic pairs with duplicated dispatch logic.
- A lexer Token hierarchy mirrored by an AST Node hierarchy for the same grammatical entities.
- Request/Response DTOs parallel to internal model classes.

**Refactoring**: Either

(a) Add a polymorphic method to a shared base and collapse both dispatch sites to one call, or

(b) **Collapse one hierarchy into the other entirely.** Example: a tokenizer can emit AST nodes directly (`tokenize()` produces `Num`, `Var`, `PrimitiveFunction` nodes alongside a small set of marker tokens), eliminating the Token→Node translation step. The token list becomes a heterogeneous `list[Node]`.

**Anti-pattern to avoid**: Adding a new parallel hierarchy *alongside* an existing one without collapsing it. Replacing `Token(type, value)` with 22 per-type Token classes *mirroring* existing AST classes makes things worse — more code, same translation step. Collapse must happen for the refactor to pay off. If you can't see how to collapse, stop and re-diagnose.

### 9. Extract Common Superclass When Types Share a Capability

**Smell**: Two or more types are used interchangeably in certain contexts, requiring isinstance to determine which one you have.

**Ask**: What capability do these types share? Name it.

**Refactoring**: Extract a superclass that declares the shared capability. Each subclass implements it differently. The caller uses one polymorphic call.

### 10. Move Methods to Value Types to Eliminate Post-Execute isinstance

**Smell**: Code calls `execute()` which returns a base type, then isinstance-checks the result.

**Refactoring**: Add the method to the base type with a default that raises. The caller becomes `self.execute(ctx).apply_to_monadic(ctx, omega)` — no isinstance. The default-raises on the base class is honest — it catches misuse while allowing the caller to be clean.

### 11. Strategy Pattern for Runtime-Determined Behaviour

**Smell**: isinstance chains where the type of a value determines which algorithm to use, and the same dispatch appears in multiple methods.

**Refactoring**: Extract varying behaviour into strategy objects. Each value type returns its own strategy via a polymorphic method. Eliminates both the isinstance and the code duplication.

### 12. Adapter Pattern for Interface Mismatch

**Smell**: A method takes already-evaluated values, but the polymorphic interface expects unevaluated nodes.

**Refactoring**: Create a lightweight adapter (wrapper node) that bridges the gap:

```python
class Literal(Evaluatable):
    def __init__(self, value: APLArray) -> None:
        self.value = value
    def execute(self, ctx) -> APLArray:
        return self.value
```

## Structural Refactorings

### 13. Extract Type to Break Circular Imports

**Smell**: A base type in module A needs methods that reference types in module B, but B imports from A.

**Refactoring**: Extract the base type into its own leaf module with no project imports. All modules import from the leaf. Use `TYPE_CHECKING` for annotations that would otherwise create cycles.

### 14. Dead Code Detection via Type Tightening

**Smell**: Defensive isinstance or hasattr guards for callers that don't exist.

**Detection**: Tighten the parameter type (e.g., `Any` → `NDArray`). If tests break, check whether they're testing real behaviour or just the defensive code itself. Tests that pass plain lists to ndarray-only functions are testing a scenario that the type system now prevents — delete them.

Deleting or changing those tests is a test change, so this is an interactive-only row (see the rules in `SKILL.md`).

### 15. Unify First / Subsequent Loop Iterations

**Smell**: Separate handling for the "first item" and the "rest of items" that repeats the same rule twice — typically a leading block before the loop plus the loop body itself.

```python
# Smell: first slot handled specially, then same rule inside loop
if current_is_terminator():
    slots.append(empty())
else:
    slots.append(parse())
while current == separator:
    advance()
    if current_is_terminator():
        slots.append(empty())
    else:
        slots.append(parse())
```

**Refactoring**: One loop with a break-in-the-middle or condition-at-top expresses the rule once.

```python
while True:
    if current_is_terminator():
        slots.append(empty())
    else:
        slots.append(parse())
    if current == closer:
        break
    advance()  # skip separator
```

### 16. Accessor Method for Sequence Lookahead

**Smell**: Raw indexing with offsets — `self._source[self._pos + 1]`, `self._source[self._pos + 2]` — scattered through code.

**Refactoring**: A `_peek(offset: int = 1)` method centralises the access, hides the underlying container (and any sentinel-padding convention), and mirrors naming like `_current`.

```python
def _peek(self, offset: int = 1) -> str | None:
    return self._source[self._pos + offset]
```

Call sites read as `self._peek() == "x"` or `self._peek(2) == "y"` instead of raw indexing.

### 17. Assert-for-Impossibility → `typing.cast`

**Smell**: `assert x is not None` (or equivalent) where the caller contract guarantees the condition. The assert isn't protecting behaviour — it's only narrowing for the type checker.

**Refactoring**: Replace with `typing.cast`. The cast silences pyright without a runtime check for something that can't happen.

```python
# Smell
m = PATTERN.match(text, pos)
assert m is not None  # but caller guarantees a match
return m.group()

# Refactored
m = cast(re.Match[str], PATTERN.match(text, pos))
return m.group()
```

Keep `assert` only where the condition actually could fail and the runtime check buys you a defensive stop.

**Don't write asserts as documentation.** An assert that documents an impossibility is both a runtime check for something that can't happen and a comment in the wrong place. A docstring sentence explaining the caller precondition (plus a `cast` for the type checker) communicates the same intent without the spurious runtime cost.

### 18. Descriptive Error at the Boundary

**Smell**: An invalid input surfaces as a bare `AssertionError` or `ValueError` from deep in the call stack, with a message (if any) that references internal state rather than the user-visible problem.

**Refactoring**: Validate at the earliest point where the invariant is checkable — typically the site that *dispatches* to the deeper code — and raise a domain-specific error (`SyntaxError_`, `DomainError`, etc.) with a message phrased in the user's terms.

```python
# Smell: caller dispatches blindly, inner code fails obscurely
elif ch == "¯":
    self._advance()
    num = self._read_number()  # fails with "invalid literal for int()" if next char isn't a digit

# Refactored: validate where the precondition is obvious
elif ch == "¯":
    self._advance()
    if not _isdigit(self._current()):
        raise SyntaxError_("High minus ¯ must be followed by a digit")
    num = self._read_number()
```

Bonus: once the boundary validates, inner code can rely on the precondition — `_read_number` no longer needs a defensive assert.

## Lexer / Tokenizer Refactorings

Patterns that show up repeatedly in hand-written character-walking code.

### T1. Sentinel-Padded Source

**Smell**: Every read has a bounds check — `self._pos >= len(self._source)` guards in `_current()`, `is not None and …` short-circuits before every character comparison, explicit `self._pos + N < len(_source)` checks around every lookahead.

**Refactoring**: Pad the source with N `None` sentinels (where N is the deepest lookahead, typically 1 or 2). `_current()` / `_peek()` become bounds-free. Equality / `in` checks against real characters fail naturally at/past the end because `None != "x"`.

```python
def __init__(self, source: str) -> None:
    # Two sentinels covers _pos, _pos+1, _pos+2 lookaheads.
    self._source: list[str | None] = list(source) + [None, None]
    self._pos = 0

def _current(self) -> str | None:
    return self._source[self._pos]
```

Predicates on characters (`_isdigit`, `_isalpha`) should accept `str | None` with the `None` check moved inside once, so every call site stops needing `is not None and _isdigit(ch)`.

**Exceptions**: Loops whose exit condition *doesn't* naturally fail on None still need an explicit None check — e.g. `while current != "'"` for a string reader, because `None != "'"` is True and would run past the sentinel. Use `while current not in ("'", None):` there.

### T2. Regex-Driven Readers

**Smell**: Hand-rolled character walks with state flags — `has_dot`, `in_exponent`, `prev_was_dot` — tracking which shape the reader is in.

**Refactoring**: Express the shape as a compiled regex and use `re.match(pattern, text, pos=start)` to consume the span in one call. Let `int()` / `float()` (or whatever parser the value type offers) do the final parse rather than hand-branching on flags.

```python
_NUM_RE = re.compile(r'\d+(?:\.\d*)?(?:[eE][¯\-+]?\d+)?')

def _read_number(self) -> Num:
    m = cast(re.Match[str], self._NUM_RE.match(self._text, self._pos))
    self._pos = m.end()
    text = m.group().replace("¯", "-")  # normalise domain-specific chars
    try:
        return Num(int(text))
    except ValueError:
        return Num(float(text))
```

Requires holding the source as a string alongside whatever token-walk representation you use. A regex needs a string to match against; if you've also adopted T1 (sentinel list), keep both: `self._text` for regex, `self._source` for per-char reads.

### T3. Find + Slice + Length Check for Bracketed Extents

**Smell**: Character-by-character accumulation loop for anything with an obvious terminator — string literals, bracket interiors, comments to end-of-line.

**Refactoring**: Use `source.find(closer, pos)` (or a similar library primitive) + a length check for unterminated input + a slice.

```python
def _read_string(self) -> Str:
    self._advance()  # skip opening quote
    end = self._text.find("'", self._pos)
    if end == -1:
        raise SyntaxError_("Unterminated string literal")
    result = self._text[self._pos:end]
    self._pos = end + 1
    return Str(result)
```

The length check is the natural validation point for unterminated input — removing a silent-partial-return bug in the process.

## Using pyright as a Refactoring Guide

When tightening types (e.g., `object` → `Evaluatable`), pyright errors are your friend:
- Each error shows a call site that needs attention
- Fix them one at a time, testing after each
- If the error count goes up after a change, you may be missing an abstraction
- Zero errors is the target — don't leave type: ignore comments without a clear reason
