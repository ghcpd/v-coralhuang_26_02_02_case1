# Empty Alias Fix for Function/Aggregate Expressions

## 🐛 Issue
Function and aggregate expressions (e.g., `MAX`, `MIN`, `SUM`, `COUNT`, `ABS`) without explicit aliases produced an empty string (`""`) as `output_name`. Downstream SQL generation treated this empty string as a real alias and emitted invalid SQL like:

```sql
SELECT MAX(col) AS "" FROM t
```

Spark SQL (and most engines) allow aggregates/functions without aliases, so emitting `AS ""` or `AS ''` is wrong.

## 🔍 Root Cause
- `exp.to_identifier("")` produced an `Identifier` with an empty `this`, so helpers like `exp.alias_(..., "")` would attach an empty alias node.
- `Generator.alias_sql` decided whether to emit `AS <alias>` based on the rendered alias SQL string. An empty identifier still renders as `""`, which is truthy, so `AS ""` was emitted.

## ✅ Fix
- Treat empty strings as “no identifier”: `to_identifier("")` (and empty `Identifier.this`) now return `None`.
- `alias_sql` now checks the semantic alias name (`expression.alias`) instead of the rendered SQL to decide whether to emit `AS <alias>`. Empty alias names are skipped, preventing `AS ""` / `AS ''`.
- `exp.alias_` returns the original expression (or a non-rendering alias wrapper) when the alias is empty/None.

These changes are local to this codebase; no external `sqlglot` dependency is used.

## 🧪 Tests
New regression tests cover:
- Aggregate/function without alias does **not** generate `AS ""`
- Aggregate/function with explicit alias still works
- Mixed select list (`SELECT MAX(col), col FROM t`)
- Helper behavior (`exp.alias_(..., "")` and `exp.to_identifier("")`)

### ▶️ Run tests on Windows
Use the one-click runner:

```bat
run_tests.bat
```

This runs:

```bat
python -m unittest discover -s tests -p "test_*.py"
```

## 🔧 Files Touched
- `sqlglot/expressions.py`: treat empty identifiers as None; `alias_` ignores empty aliases but still allows later aliasing.
- `sqlglot/generator.py`: skip emitting `AS` when alias name is empty.
- `tests/test_empty_alias.py`: regression tests.
- `run_tests.bat`: Windows test runner.
- `fix_empty_alias.diff`: patch with the above changes.

## 📌 Guarantees
- Empty string is never treated as a valid alias/output name
- SQL generation only emits `AS <alias>` when alias is non-empty
- SQL never contains `AS ""` or `AS ''`
- Existing correct behavior (columns, qualified names, explicit aliases) remains unchanged
