"""
Payroll Processor Module
Handles salary calculations including gross salary, tax, bonuses, and net salary
"""

from employee_record import EmployeeRecord
from attendance_service import AttendanceService


class PayrollProcessor:
    """
    Processes payroll calculations for employees
    Computes gross salary, performance bonus, tax deductions, and net salary
    """
    
    def __init__(self, attendance_service: AttendanceService):
        """
        Initialize PayrollProcessor with an attendance service
        
        Args:
            attendance_service: Service to retrieve attendance data
        """
        if attendance_service is None:
            raise ValueError("AttendanceService cannot be None")
        self._attendance_service = attendance_service
    
    def compute_gross_salary(self, record: EmployeeRecord) -> float:
        """
        Compute gross salary = base salary + performance bonus
        
        Args:
            record: Employee record
            
        Returns:
            float: Gross salary
            
        Raises:
            ValueError: If record is invalid
        """
        self._validate_record(record)
        base = record.base_salary
        bonus = self.compute_performance_bonus(record)
        return round(base + bonus, 2)
    
    def compute_performance_bonus(self, record: EmployeeRecord) -> float:
        """
        Compute performance-based bonus
        
        Bonus policy:
        - Base bonus = base_salary * (performance_score / 100) * 0.10 (max 10% of base)
        - If attendance < 75%, bonus is reduced by 50%
        
        Args:
            record: Employee record
            
        Returns:
            float: Performance bonus amount
            
        Raises:
            ValueError: If record is invalid
        """
        self._validate_record(record)
        
        score = record.performance_score  # 0-100
        attendance = self._attendance_service.get_monthly_attendance_percentage(
            record.employee_id
        )  # 0-100
        
        # Base bonus: max 10% of base salary based on performance score
        base_bonus = record.base_salary * (score / 100.0) * 0.10
        
        # Attendance multiplier: if attendance < 75%, reduce bonus by 50%
        if attendance < 75.0:
            base_bonus *= 0.5
        
        return round(base_bonus, 2)
    
    def compute_tax(self, record: EmployeeRecord, gross_salary: float) -> float:
        """
        Compute tax based on gross salary and tax rate
        
        Args:
            record: Employee record
            gross_salary: Gross salary amount
            
        Returns:
            float: Tax amount
            
        Raises:
            ValueError: If record or gross_salary is invalid
        """
        self._validate_record(record)
        
        if gross_salary < 0:
            raise ValueError("Gross salary cannot be negative")
        
        rate = record.tax_rate
        if rate < 0 or rate > 1:
            raise ValueError("Invalid tax rate: must be between 0 and 1")
        
        tax = gross_salary * rate
        return round(tax, 2)
    
    def compute_net_salary(self, record: EmployeeRecord) -> float:
        """
        Compute net salary = gross salary - tax
        
        Args:
            record: Employee record
            
        Returns:
            float: Net salary
            
        Raises:
            ValueError: If record is invalid
        """
        gross = self.compute_gross_salary(record)
        tax = self.compute_tax(record, gross)
        net = gross - tax
        return round(net, 2)
    
    def _validate_record(self, record: EmployeeRecord) -> None:
        """
        Validate employee record
        
        Args:
            record: Employee record to validate
            
        Raises:
            ValueError: If record is invalid
        """
        if record is None:
            raise ValueError("EmployeeRecord is None")
        
        if record.employee_id is None or not record.employee_id.strip():
            raise ValueError("Invalid employee id: ID cannot be empty")
        
        if record.base_salary < 0:
            raise ValueError("Base salary cannot be negative")
        
        if record.performance_score < 0 or record.performance_score > 100:
            raise ValueError("Performance score must be between 0 and 100")

