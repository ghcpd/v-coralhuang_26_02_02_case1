import unittest

import sqlglot
from sqlglot import expressions as exp


class EmptyAliasTests(unittest.TestCase):
    def test_function_without_alias_does_not_emit_empty_alias(self):
        expression = sqlglot.parse_one("SELECT MAX(col) FROM (SELECT 1 AS col) t")
        sql = expression.sql(dialect="spark")
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)
        # Ensure the function remains unaliased
        self.assertIn("MAX(col)", sql)

    def test_function_with_explicit_alias_still_works(self):
        expression = sqlglot.parse_one("SELECT MAX(col) AS mx FROM t")
        sql = expression.sql(dialect="spark")
        self.assertIn("MAX(col) AS mx", sql)
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)

    def test_mixed_select_list(self):
        expression = sqlglot.parse_one("SELECT MAX(col), col FROM t")
        sql = expression.sql(dialect="spark")
        self.assertIn("MAX(col)", sql)
        self.assertIn("col", sql)
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)

    def test_alias_helper_ignores_empty_string(self):
        aliased = exp.alias_("col", "")
        sql = aliased.sql(dialect="spark")
        self.assertEqual(sql, "col")

    def test_alias_helper_allows_setting_later(self):
        aliased = exp.alias_("col", "")
        self.assertEqual(aliased.sql(dialect="spark"), "col")
        aliased.set("alias", exp.to_identifier("x"))
        self.assertEqual(aliased.sql(dialect="spark"), "col AS x")

    def test_to_identifier_returns_none_for_empty_string(self):
        self.assertIsNone(exp.to_identifier(""))
        identifier = exp.to_identifier("alias")
        self.assertIsNotNone(identifier)
        self.assertEqual(identifier.this, "alias")


if __name__ == "__main__":
    unittest.main()
