"""
Employee Management System - Demonstration Script
Student ID: 22DIT016
Software Testing - External Practical Exam
"""

from employee_record import EmployeeRecord
from employee_record_manager import EmployeeRecordManager
from payroll_processor import PayrollProcessor
from attendance_service import MockAttendanceService


def print_separator():
    print("\n" + "="*80)


def demonstrate_ems():
    """Demonstrate the Employee Management System functionality"""
    
    print("="*80)
    print("  EMPLOYEE MANAGEMENT SYSTEM - DEMONSTRATION")
    print("  Student ID: 22DIT016")
    print("="*80)
    
    # Initialize system
    print("\n[1] Initializing System Components...")
    record_manager = EmployeeRecordManager()
    attendance_service = MockAttendanceService()
    payroll_processor = PayrollProcessor(attendance_service)
    print("[OK] System initialized successfully")
    
    # Create employees
    print_separator()
    print("[2] Creating Employee Records...")
    
    employees = [
        EmployeeRecord("E001", "John Manager", 100000, 95, 0.30),
        EmployeeRecord("E002", "Jane Developer", 80000, 88, 0.25),
        EmployeeRecord("E003", "Bob Analyst", 60000, 75, 0.20),
        EmployeeRecord("E004", "Alice Junior", 40000, 60, 0.15),
    ]
    
    for emp in employees:
        created = record_manager.create(emp)
        status = "[OK]" if created else "[FAIL]"
        print(f"  {status} Created: {emp.employee_id} - {emp.name}")
    
    print(f"\nTotal employees created: {record_manager.count()}")
    
    # Set attendance
    print_separator()
    print("[3] Recording Attendance Data...")
    
    attendance_data = {
        "E001": 95.0,
        "E002": 88.0,
        "E003": 72.0,  # Below 75% threshold - bonus will be reduced
        "E004": 85.0,
    }
    
    for emp_id, attendance in attendance_data.items():
        attendance_service.set_attendance(emp_id, attendance)
        print(f"  [OK] {emp_id}: {attendance}%")
    
    # Calculate payroll
    print_separator()
    print("[4] Processing Monthly Payroll...")
    print("\n{:<12} {:<18} {:>12} {:>10} {:>12} {:>10} {:>12}".format(
        "ID", "Name", "Base Salary", "Bonus", "Gross", "Tax", "Net Salary"
    ))
    print("-" * 92)
    
    total_payroll = 0
    
    for emp in employees:
        record = record_manager.find_by_id(emp.employee_id)
        
        bonus = payroll_processor.compute_performance_bonus(record)
        gross = payroll_processor.compute_gross_salary(record)
        tax = payroll_processor.compute_tax(record, gross)
        net = payroll_processor.compute_net_salary(record)
        
        total_payroll += net
        
        print("{:<12} {:<18} ${:>10,.2f} ${:>8,.2f} ${:>10,.2f} ${:>8,.2f} ${:>10,.2f}".format(
            emp.employee_id,
            emp.name[:17],
            emp.base_salary,
            bonus,
            gross,
            tax,
            net
        ))
    
    print("-" * 92)
    print(f"{'TOTAL MONTHLY PAYROLL:':<70} ${total_payroll:>10,.2f}")
    
    # Demonstrate update
    print_separator()
    print("[5] Employee Promotion - Updating Record...")
    
    print(f"\n  Before: Alice Junior - Salary: $40,000, Performance: 60")
    
    updated_alice = EmployeeRecord("E004", "Alice Developer", 55000, 75, 0.18)
    record_manager.update(updated_alice)
    
    print(f"  After:  Alice Developer - Salary: $55,000, Performance: 75")
    
    # Recalculate for promoted employee
    alice_record = record_manager.find_by_id("E004")
    new_net = payroll_processor.compute_net_salary(alice_record)
    print(f"  [OK] New Net Salary: ${new_net:,.2f}")
    
    # Special case demonstration
    print_separator()
    print("[6] Special Case: Low Attendance Impact...")
    
    e003_record = record_manager.find_by_id("E003")
    e003_attendance = attendance_service.get_monthly_attendance_percentage("E003")
    
    print(f"\n  Employee: Bob Analyst (E003)")
    print(f"  Attendance: {e003_attendance}% (Below 75% threshold)")
    print(f"  Impact: Bonus reduced by 50%")
    
    full_bonus = e003_record.base_salary * (e003_record.performance_score / 100.0) * 0.10
    actual_bonus = payroll_processor.compute_performance_bonus(e003_record)
    
    print(f"  Full Bonus (100% attendance): ${full_bonus:,.2f}")
    print(f"  Actual Bonus (72% attendance): ${actual_bonus:,.2f}")
    print(f"  Reduction: ${full_bonus - actual_bonus:,.2f}")
    
    # Summary
    print_separator()
    print("[7] System Summary")
    print(f"\n  Total Employees: {record_manager.count()}")
    print(f"  Total Monthly Payroll: ${total_payroll:,.2f}")
    print(f"  Average Net Salary: ${total_payroll / record_manager.count():,.2f}")
    print(f"  System Status: [OPERATIONAL]")
    
    print_separator()
    print("\n[SUCCESS] DEMONSTRATION COMPLETED SUCCESSFULLY")
    print("="*80)
    
    print("\n>> To run comprehensive tests, execute:")
    print("   python run_tests.py")
    print("\n>> To view reports:")
    print("   - Test Summary: TEST_SUMMARY_REPORT.md")
    print("   - Documentation: README.md")
    print("   - Coverage Report: htmlcov/index.html (after running tests)")
    print()


if __name__ == "__main__":
    demonstrate_ems()
