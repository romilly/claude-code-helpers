# Planned: static control-style checks (`control_metrics.py`)

A baseline-relative gate, in the style of the refactoring skill's `gate.py`, to go with
the `crc-cards` skill and its run-time collaboration tracer. Checks start as warnings
until their false alarms are understood on real code.

1. **Card drift:** a class's collaborators (constructor parameters, using their type
   annotations, and project classes it uses) must match its CRC card.
2. **Fan-out:** no class may gain collaborators beyond its card.
3. **Ask density:** reads of other objects' attributes, and branches on them, may not
   rise.
4. **Smart controller with dumb holders:** a new class with fields and no behaviour whose
   fields another class reads and decides on.
5. **Deep nesting:** the depth of nested `if` statements in a function may not rise.
6. **Long `elif` chains:** a chain longer than the baseline's is a candidate for Chain
   of Responsibility, a strategy table, or polymorphism.

Exemptions follow each card's declared stereotype: interfacers may ask, coordinators may
fan out up to their card, and the composition root is excluded.

Later: refactoring to patterns, starting with long `elif` chains.
