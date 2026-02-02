# sqlglot – Fix empty aliases for functions/aggregates

## 🐛 Issue

Some function/aggregate expressions (e.g., `MAX`, `MIN`, `SUM`, `COUNT`, `ABS`) with **no explicit alias** were producing an **empty string** (`""`) as `output_name`. Downstream logic could construct an `Alias` node with an empty identifier, leading SQL generation to emit invalid SQL such as:

```
SELECT MAX(col) AS "" FROM t
```

Spark SQL (and other dialects) allow aggregates/functions without aliases, so emitting `AS ""` is incorrect.

## 🔍 Root cause

- `alias_` and related builders would accept `""` and turn it into an `Identifier` with an empty name (`""`), because `to_identifier` happily builds quoted identifiers even for empty strings.
- `alias_sql` would render whatever alias was present; an empty identifier renders as `""`, producing `AS ""`.
- Functions/aggregates without aliases report `output_name == ""`, which should be treated as “no alias,” not a real alias.

## ✅ Fix

- Normalize aliases: treat `""` (or an `Identifier` with an empty name) as **no alias** in `alias_`.
- Harden SQL generation: `alias_sql` now **skips emitting `AS <alias>` when the alias is effectively empty**, avoiding `AS ""` or `AS ''`.
- Added regression tests to ensure empty aliases are never emitted and explicit aliases still work.

## 🔧 Files touched

- `sqlglot/expressions.py`
  - `alias_` now ignores empty-string aliases instead of creating empty identifiers.
- `sqlglot/generator.py`
  - `alias_sql` skips rendering aliases whose `output_name` is empty (or whose rendered SQL is `""`/`''`).
- `tests/test_empty_alias.py`
  - Regression coverage for aggregates/functions with/without aliases and mixed select lists.
- `run_tests.bat`
  - One-click Windows test runner.

## 🧪 How to run tests (Windows)

```bat
run_tests.bat
```

This runs:

```bat
python -m unittest discover -s tests -p "test_*.py"
```

## 📈 Impact

- ✅ Empty string aliases are **never treated as valid output names**.
- ✅ SQL generation **never emits** `AS ""` or `AS ''`.
- ✅ Explicit aliases and columns/qualified names remain unchanged.
- ✅ Minimal, targeted change; no external dependencies introduced.
