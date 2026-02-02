"""
Regression test suite for the empty alias bug fix.

This test ensures that function and aggregate expressions without explicit aliases
do not produce empty string output names or generate invalid SQL like 'AS ""'.

The fix ensures:
1. Empty string ("") is never treated as a valid alias
2. SQL generation only emits 'AS <alias>' when alias is non-empty
3. SQL never contains 'AS ""' or "AS ''"
4. Existing behavior (columns, qualified names, explicit aliases) is preserved
"""
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlglot import parse_one
from sqlglot.generator import Generator
from sqlglot import expressions as exp


class TestEmptyAliasRegressions:
    """Test suite for empty alias bug fix"""
    
    def __init__(self):
        self.gen = Generator()
        self.passed = 0
        self.failed = 0
        
    def assert_true(self, condition, test_name, message=""):
        """Assert that condition is true"""
        if condition:
            self.passed += 1
            print(f"  ✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"  ❌ {test_name}")
            if message:
                print(f"     {message}")
            return False
    
    def assert_not_in(self, substring, string, test_name):
        """Assert that substring is not in string"""
        if substring not in string:
            self.passed += 1
            print(f"  ✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"  ❌ {test_name}")
            print(f"     Found '{substring}' in: {string}")
            return False
    
    def assert_in(self, substring, string, test_name):
        """Assert that substring is in string"""
        if substring in string:
            self.passed += 1
            print(f"  ✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"  ❌ {test_name}")
            print(f"     Expected '{substring}' in: {string}")
            return False
    
    def test_aggregate_without_alias(self):
        """Test that aggregate functions without alias do not generate AS ''"""
        print("\n[Test 1] Aggregate functions without alias")
        
        test_cases = [
            ("MAX(col)", "SELECT MAX(col) FROM t"),
            ("MIN(col)", "SELECT MIN(col) FROM t"),
            ("SUM(col)", "SELECT SUM(col) FROM t"),
            ("COUNT(col)", "SELECT COUNT(col) FROM t"),
            ("AVG(col)", "SELECT AVG(col) FROM t"),
        ]
        
        for func_name, sql in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should not contain AS "" or AS ''
            self.assert_not_in(' AS ""', generated, f"{func_name} should not generate AS \"\"")
            self.assert_not_in(" AS ''", generated, f"{func_name} should not generate AS ''")
            
            # The original function should still be there
            self.assert_in(func_name.split('(')[0], generated, f"{func_name} should be in output")
    
    def test_function_without_alias(self):
        """Test that regular functions without alias do not generate AS ''"""
        print("\n[Test 2] Regular functions without alias")
        
        test_cases = [
            ("ABS(col)", "SELECT ABS(col) FROM t"),
            ("UPPER(col)", "SELECT UPPER(col) FROM t"),
            ("LOWER(col)", "SELECT LOWER(col) FROM t"),
        ]
        
        for func_name, sql in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should not contain AS "" or AS ''
            self.assert_not_in(' AS ""', generated, f"{func_name} should not generate AS \"\"")
            self.assert_not_in(" AS ''", generated, f"{func_name} should not generate AS ''")
    
    def test_explicit_alias_preserved(self):
        """Test that explicit aliases still work correctly"""
        print("\n[Test 3] Explicit aliases are preserved")
        
        test_cases = [
            ("SELECT MAX(col) AS max_val FROM t", "AS max_val"),
            ("SELECT MIN(col) AS min_val FROM t", "AS min_val"),
            ("SELECT COUNT(*) AS cnt FROM t", "AS cnt"),
            ("SELECT col AS c FROM t", "AS c"),
        ]
        
        for sql, expected_alias in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should contain the explicit alias
            self.assert_in(expected_alias, generated, f"Should preserve '{expected_alias}'")
    
    def test_mixed_select_list(self):
        """Test mixed select lists with and without aliases"""
        print("\n[Test 4] Mixed select lists")
        
        test_cases = [
            ("SELECT MAX(col), col FROM t", ["MAX(col)", "col"]),
            ("SELECT MAX(a) AS max_a, b FROM t", ["AS max_a", "b"]),
            ("SELECT COUNT(*), SUM(x), y FROM t", ["COUNT(*)", "SUM(x)", "y"]),
        ]
        
        for sql, expected_parts in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should contain all expected parts
            for part in expected_parts:
                self.assert_in(part, generated, f"Should contain '{part}'")
            
            # Should not contain empty aliases
            self.assert_not_in(' AS ""', generated, "Should not contain AS \"\"")
            self.assert_not_in(" AS ''", generated, "Should not contain AS ''")
    
    def test_empty_quoted_alias_parsed(self):
        """Test that parsing SQL with empty quoted alias doesn't generate it back"""
        print("\n[Test 5] Empty quoted alias from parser")
        
        test_cases = [
            'SELECT MAX(col) AS "" FROM t',
            "SELECT MAX(col) AS '' FROM t",
        ]
        
        for sql in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should not re-generate the empty alias
            self.assert_not_in(' AS ""', generated, f"Parser output should not contain AS \"\"")
            self.assert_not_in(" AS ''", generated, f"Parser output should not contain AS ''")
            
            # Should still have the function
            self.assert_in("MAX(col)", generated, "Should still contain MAX(col)")
    
    def test_programmatic_empty_alias(self):
        """Test programmatically created empty aliases"""
        print("\n[Test 6] Programmatically created empty aliases")
        
        # Create MAX with empty alias manually
        max_func = exp.Max(this=exp.Column(this="col"))
        
        # Unquoted empty identifier
        aliased1 = exp.Alias(this=max_func, alias=exp.Identifier(this=""))
        select1 = exp.Select(expressions=[aliased1], from_=exp.From(this=exp.Table(this="t")))
        sql1 = self.gen.generate(select1)
        
        self.assert_not_in(' AS ""', sql1, "Unquoted empty alias should not generate AS \"\"")
        self.assert_not_in(" AS ''", sql1, "Unquoted empty alias should not generate AS ''")
        
        # Quoted empty identifier
        aliased2 = exp.Alias(this=max_func.copy(), alias=exp.Identifier(this="", quoted=True))
        select2 = exp.Select(expressions=[aliased2], from_=exp.From(this=exp.Table(this="t")))
        sql2 = self.gen.generate(select2)
        
        self.assert_not_in(' AS ""', sql2, "Quoted empty alias should not generate AS \"\"")
        self.assert_not_in(" AS ''", sql2, "Quoted empty alias should not generate AS ''")
    
    def test_qualified_column_names(self):
        """Test that qualified column names (table.col) work correctly"""
        print("\n[Test 7] Qualified column names")
        
        test_cases = [
            "SELECT t.col FROM t",
            "SELECT MAX(t.col) FROM t",
            "SELECT t.a, MAX(t.b) FROM t",
        ]
        
        for sql in test_cases:
            parsed = parse_one(sql)
            generated = self.gen.generate(parsed)
            
            # Should not contain empty aliases
            self.assert_not_in(' AS ""', generated, "Should not contain AS \"\"")
            self.assert_not_in(" AS ''", generated, "Should not contain AS ''")
    
    def run_all_tests(self):
        """Run all tests and report results"""
        print("=" * 70)
        print("EMPTY ALIAS BUG FIX - REGRESSION TEST SUITE")
        print("=" * 70)
        
        self.test_aggregate_without_alias()
        self.test_function_without_alias()
        self.test_explicit_alias_preserved()
        self.test_mixed_select_list()
        self.test_empty_quoted_alias_parsed()
        self.test_programmatic_empty_alias()
        self.test_qualified_column_names()
        
        print("\n" + "=" * 70)
        print(f"RESULTS: {self.passed} passed, {self.failed} failed")
        print("=" * 70)
        
        return self.failed == 0


if __name__ == "__main__":
    test_suite = TestEmptyAliasRegressions()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n✓ All tests passed!")
        sys.exit(0)
    else:
        print(f"\n❌ {test_suite.failed} test(s) failed")
        sys.exit(1)
