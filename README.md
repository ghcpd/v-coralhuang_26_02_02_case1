# Empty Alias Fix

## Issue
Function and aggregate expressions (e.g. `MAX`, `MIN`, `SUM`, `COUNT`, `ABS`) could end up with an empty string output name when no explicit alias was provided. During SQL generation, that empty string was treated as a real alias, producing invalid SQL such as:

```
SELECT MAX(col) AS "" FROM t
```

Spark SQL (and most dialects) allows aggregates without aliases, so this output is incorrect.

## Root Cause
`exp.to_identifier("")` produced an `Identifier` node with an empty name. When this empty identifier was used as an alias, the SQL generator emitted `AS ""` because the alias was considered present (it was a quoted, empty identifier).

## Fix
- `exp.to_identifier` now returns `None` for empty strings, preventing empty identifiers from being created.
- `exp.alias_` skips aliasing when the alias resolves to `None`.
- The SQL generator ignores empty aliases defensively, ensuring `AS ""` and `AS ''` are never emitted.

These changes keep existing correct behavior intact for real aliases, columns, and qualified names.

## Tests (Windows)
Run the tests with:

```
run_tests.bat
```

This runs the minimal regression tests covering:
- Aggregate/function without alias does not generate `AS ""`
- Aggregate/function with explicit alias still works
- Mixed select list like `SELECT MAX(col), col FROM t`
