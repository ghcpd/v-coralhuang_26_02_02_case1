# Empty alias regression (Spark SQL)

## Issue

Some callers build `SELECT` lists by automatically aliasing each projection using the expression's `output_name`.

For function / aggregate expressions (e.g. `MAX`, `MIN`, `SUM`, `COUNT`, `ABS`), `output_name` is legitimately the empty string (`""`) when no explicit alias is present.

The bug was that an empty string alias was treated as a *real* alias during SQL generation, producing invalid SQL such as:

```sql
SELECT MAX(col) AS "" FROM t
```

Spark SQL allows aggregates without aliases:

```sql
SELECT MAX(col) FROM (SELECT 1 AS col) t
```

## Root cause

Two things combined:

1. `sqlglot.expressions.alias_()` would accept `alias=""` and convert it into an `Identifier` node whose SQL rendering becomes a quoted empty identifier (`""`).
2. Several generator call sites check alias presence using the rendered SQL string. Since `""` is a non-empty string, it was treated as "alias exists", so `AS ""` was emitted.

## Fix

This repo now guarantees:

- Empty strings are never treated as valid aliases
- SQL generation only emits `AS <alias>` when the alias is non-empty
- Generated SQL never contains `AS ""` or `AS ''`

Implementation details:

- `sqlglot.expressions.alias_()` now treats an empty alias as "no alias" and returns the original expression unmodified.
- The SQL generator treats empty identifiers as absent (they render to an empty string), and it normalizes alias SQL so `""` / `''` are never emitted as aliases.

## Running tests (Windows)

From the repo root:

```bat
run_tests.bat
```

This runs a small `unittest` regression suite covering:

- Aggregate/function without alias does not generate `AS ""`
- Aggregate/function with explicit alias still works
- Mixed select list like `SELECT MAX(col), col FROM t`
