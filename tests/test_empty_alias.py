import os
import sys
import unittest


# Ensure we import the local sqlglot package from the repo root.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import sqlglot
import sqlglot.expressions as exp


class TestEmptyAliasRegression(unittest.TestCase):
    def test_aggregate_without_alias_does_not_generate_as_empty(self):
        max_expr = sqlglot.parse_one("MAX(col)")
        self.assertEqual(max_expr.output_name, "")

        # Simulate callers that (incorrectly) alias by output_name.
        select = exp.select(exp.alias_(max_expr, max_expr.output_name)).from_("t")
        sql = select.sql(dialect="spark")

        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        self.assertEqual(sql, "SELECT MAX(col) FROM t")

    def test_aggregate_with_explicit_alias_still_works(self):
        select = exp.select(exp.alias_("MAX(col)", "m")).from_("t")
        sql = select.sql(dialect="spark")
        self.assertEqual(sql, "SELECT MAX(col) AS m FROM t")

    def test_mixed_select_list_no_empty_alias(self):
        max_expr = sqlglot.parse_one("MAX(col)")
        select = exp.select(exp.alias_(max_expr, max_expr.output_name), "col").from_("t")
        sql = select.sql(dialect="spark")

        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        self.assertEqual(sql, "SELECT MAX(col), col FROM t")


if __name__ == "__main__":
    unittest.main()
