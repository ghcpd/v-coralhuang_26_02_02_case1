# sqlglot: Fix empty aliases

## Issue
Function and aggregate expressions without explicit aliases were producing empty `output_name` strings. When converted to SQL, empty aliases were emitted as `AS ""` / `AS ```, yielding invalid SQL like `SELECT MAX(col) AS ""`.

## Root cause
`alias_` created an `Identifier` even for empty alias strings. `generator.alias_sql` treated any alias node as valid and always rendered `AS <alias>`, so empty identifiers became quoted empty aliases.

## Fix
`generator.alias_sql` now detects empty identifier/string aliases and suppresses alias emission. Empty strings are never treated as valid aliases; SQL generation only emits `AS <alias>` when the alias is non-empty.

## Tests
- Added `tests/test_empty_alias.py` covering:
  - aggregate/function without alias does **not** emit `AS ""`/`AS ```
  - aggregate/function with explicit alias works
  - mixed select list works
- Windows one-click runner: `run_tests.bat`

```bat
run_tests.bat
```

or

```ps1
python -m unittest discover -s tests -v
```
