import unittest

from sqlglot import expressions as exp
from sqlglot import parse_one


class EmptyAliasTests(unittest.TestCase):
    def test_alias_sql_skips_empty_identifier(self):
        # Build alias expression explicitly with an empty identifier to simulate the bug
        func_expr = exp.Max(this=exp.column("col"))
        alias_expr = exp.Alias(this=func_expr, alias=exp.to_identifier(""))

        sql = alias_expr.sql(dialect="spark")

        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        self.assertEqual(sql, "MAX(col)")

    def test_aggregate_without_alias(self):
        expression = parse_one("SELECT MAX(col) FROM (SELECT 1 AS col) t")
        sql = expression.sql(dialect="spark")

        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        self.assertIn("MAX(col)", sql)

    def test_aggregate_with_explicit_alias(self):
        expression = parse_one("SELECT MAX(col) AS max_col FROM t")
        sql = expression.sql(dialect="spark")

        self.assertIn("AS max_col", sql)
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)

    def test_mixed_select_list(self):
        expression = parse_one("SELECT MAX(col), col FROM t")
        sql = expression.sql(dialect="spark")

        # Ensure no empty alias emitted for the function, column stays intact
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        self.assertIn("MAX(col)", sql)
        self.assertIn("col", sql)


if __name__ == "__main__":
    unittest.main()
