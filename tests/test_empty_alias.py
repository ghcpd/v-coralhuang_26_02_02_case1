import unittest

from sqlglot import expressions as exp, parse_one


class EmptyAliasTests(unittest.TestCase):
    def test_func_without_alias_does_not_emit_empty_alias(self):
        sql = exp.alias_(exp.func("MAX", exp.column("col")), "").sql(dialect="spark")
        self.assertEqual(sql, "MAX(col)")
        self.assertNotIn("AS ``", sql)
        self.assertNotIn("AS ''", sql)
        self.assertNotIn("AS \"\"", sql)

    def test_func_with_explicit_alias(self):
        sql = exp.alias_(exp.func("MAX", exp.column("col")), "max_col").sql(dialect="spark")
        self.assertIn("AS max_col", sql)

    def test_mixed_select_list(self):
        sql = (
            exp.select(exp.func("MAX", exp.column("col")), exp.column("col"))
            .from_("t")
            .sql(dialect="spark")
        )
        self.assertIn("MAX(col)", sql)
        self.assertIn(", col", sql)
        self.assertNotIn("AS ``", sql)
        self.assertNotIn("AS ''", sql)
        self.assertNotIn("AS \"\"", sql)

    def test_parse_one_aggregate_without_alias(self):
        sql = parse_one("SELECT MAX(col) FROM (SELECT 1 AS col) t").sql(dialect="spark")
        self.assertNotIn("AS ``", sql)
        self.assertNotIn("AS ''", sql)
        self.assertNotIn("AS \"\"", sql)


if __name__ == "__main__":
    unittest.main()
