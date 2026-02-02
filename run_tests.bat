@echo off
REM ============================================================================
REM Test Runner for Empty Alias Bug Fix (Windows)
REM ============================================================================
REM 
REM This script runs the regression tests for the empty alias bug fix.
REM 
REM Usage:
REM   run_tests.bat          - Run all tests
REM   run_tests.bat -v       - Run tests with verbose output
REM
REM Requirements:
REM   - Python 3.x must be installed and in PATH
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ========================================================================
echo Empty Alias Bug Fix - Test Runner
echo ========================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.x and add it to your PATH
    exit /b 1
)

echo Running regression tests...
echo.

REM Run the regression test suite
python test_empty_alias_regression.py
set TEST_EXIT_CODE=%errorlevel%

echo.
echo ========================================================================

if %TEST_EXIT_CODE% equ 0 (
    echo Result: SUCCESS - All tests passed!
    echo ========================================================================
    exit /b 0
) else (
    echo Result: FAILURE - Some tests failed
    echo ========================================================================
    exit /b 1
)
