import unittest

from sqlglot import parse_one


class TestEmptyAlias(unittest.TestCase):
    def assert_no_empty_alias(self, sql: str) -> None:
        self.assertNotIn('AS ""', sql)
        self.assertNotIn("AS ''", sql)

    def test_aggregate_without_alias(self) -> None:
        expression = parse_one("SELECT MAX(col) FROM t", read="spark")
        sql = expression.sql(dialect="spark")
        self.assert_no_empty_alias(sql)
        self.assertIn("SELECT MAX(col)", sql)

    def test_aggregate_with_alias(self) -> None:
        expression = parse_one("SELECT MAX(col) AS m FROM t", read="spark")
        sql = expression.sql(dialect="spark")
        self.assertIn("AS m", sql)
        self.assert_no_empty_alias(sql)

    def test_mixed_select_list(self) -> None:
        expression = parse_one("SELECT MAX(col), col FROM t", read="spark")
        sql = expression.sql(dialect="spark")
        self.assert_no_empty_alias(sql)
        self.assertIn("MAX(col)", sql)
        self.assertIn(" col", sql)


if __name__ == "__main__":
    unittest.main()
