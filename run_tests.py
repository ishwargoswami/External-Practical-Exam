"""
Test Execution Script
Runs all tests and generates comprehensive coverage reports
"""

import subprocess
import sys
import os


def run_command(command, description):
    """Run a command and print results"""
    print(f"\n{'='*80}")
    print(f"  {description}")
    print('='*80)
    
    result = subprocess.run(command, shell=True, capture_output=False, text=True)
    
    if result.returncode != 0:
        print(f"\n⚠ Warning: {description} returned non-zero exit code: {result.returncode}")
    
    return result.returncode


def main():
    """Main test execution function"""
    print("\n" + "="*80)
    print("  EMPLOYEE MANAGEMENT SYSTEM - TEST EXECUTION")
    print("="*80)
    
    # Check if pytest is installed
    try:
        import pytest
        print(f"✓ PyTest version: {pytest.__version__}")
    except ImportError:
        print("✗ PyTest not found. Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Run unit tests for EmployeeRecordManager
    run_command(
        f"{sys.executable} -m pytest test_unit_employee_record_manager.py -v --tb=short",
        "UNIT TESTS: Employee Record Manager"
    )
    
    # Run unit tests for PayrollProcessor
    run_command(
        f"{sys.executable} -m pytest test_unit_payroll_processor.py -v --tb=short",
        "UNIT TESTS: Payroll Processor"
    )
    
    # Run integration tests
    run_command(
        f"{sys.executable} -m pytest test_integration.py -v --tb=short",
        "INTEGRATION TESTS: Complete System"
    )
    
    # Run all tests with coverage
    run_command(
        f"{sys.executable} -m pytest --cov=. --cov-report=html --cov-report=term --cov-report=xml -v",
        "COVERAGE ANALYSIS: All Tests"
    )
    
    # Generate HTML report
    run_command(
        f"{sys.executable} -m pytest --html=test_report.html --self-contained-html",
        "HTML TEST REPORT GENERATION"
    )
    
    print("\n" + "="*80)
    print("  TEST EXECUTION COMPLETED")
    print("="*80)
    print("\n📊 Reports Generated:")
    print("  - Coverage Report: htmlcov/index.html")
    print("  - Test Report: test_report.html")
    print("  - Coverage XML: coverage.xml")
    print("\n")


if __name__ == "__main__":
    main()

