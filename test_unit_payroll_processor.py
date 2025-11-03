"""
Unit Tests for Payroll Processor
Tests salary calculations with equivalence partitioning, boundary value analysis, and mocking
"""

import pytest
from unittest.mock import Mock, MagicMock
from employee_record import EmployeeRecord
from payroll_processor import PayrollProcessor
from attendance_service import MockAttendanceService, AttendanceService


class TestPayrollProcessorInitialization:
    """Test suite for PayrollProcessor initialization"""
    
    def test_init_with_valid_service(self):
        """INIT1: Initialize with valid attendance service"""
        service = MockAttendanceService()
        processor = PayrollProcessor(service)
        assert processor is not None
    
    def test_init_with_none_service(self):
        """FAULT9: Initialize with None attendance service"""
        with pytest.raises(ValueError, match="AttendanceService cannot be None"):
            PayrollProcessor(None)


class TestPayrollProcessorPerformanceBonus:
    """Test suite for performance bonus calculation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MockAttendanceService()
        self.processor = PayrollProcessor(self.service)
    
    # EQUIVALENCE PARTITIONING - Different performance scores
    def test_bonus_high_performance_high_attendance(self):
        """EP9: High performance score (90) with high attendance (95%)"""
        self.service.set_attendance("E001", 95.0)
        record = EmployeeRecord("E001", "Top Performer", 100000, 90, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 100000 * (90/100) * 0.10 = 9000
        assert bonus == 9000.0
    
    def test_bonus_medium_performance_high_attendance(self):
        """EP10: Medium performance score (50) with high attendance (85%)"""
        self.service.set_attendance("E002", 85.0)
        record = EmployeeRecord("E002", "Average Performer", 80000, 50, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 80000 * (50/100) * 0.10 = 4000
        assert bonus == 4000.0
    
    def test_bonus_low_performance_high_attendance(self):
        """EP11: Low performance score (20) with high attendance (90%)"""
        self.service.set_attendance("E003", 90.0)
        record = EmployeeRecord("E003", "Low Performer", 60000, 20, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 60000 * (20/100) * 0.10 = 1200
        assert bonus == 1200.0
    
    # BOUNDARY VALUE ANALYSIS - Performance score boundaries
    def test_bonus_zero_performance(self):
        """BVA7: Performance score at minimum boundary (0)"""
        self.service.set_attendance("E004", 80.0)
        record = EmployeeRecord("E004", "Zero Score", 50000, 0, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        assert bonus == 0.0
    
    def test_bonus_max_performance(self):
        """BVA8: Performance score at maximum boundary (100)"""
        self.service.set_attendance("E005", 85.0)
        record = EmployeeRecord("E005", "Perfect Score", 50000, 100, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 50000 * (100/100) * 0.10 = 5000
        assert bonus == 5000.0
    
    # BOUNDARY VALUE ANALYSIS - Attendance threshold (75%)
    def test_bonus_attendance_just_above_threshold(self):
        """BVA9: Attendance just above 75% threshold (76%)"""
        self.service.set_attendance("E006", 76.0)
        record = EmployeeRecord("E006", "Above Threshold", 50000, 80, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 50000 * (80/100) * 0.10 = 4000 (no reduction)
        assert bonus == 4000.0
    
    def test_bonus_attendance_at_threshold(self):
        """BVA10: Attendance exactly at 75% threshold"""
        self.service.set_attendance("E007", 75.0)
        record = EmployeeRecord("E007", "At Threshold", 50000, 80, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 50000 * (80/100) * 0.10 = 4000 (no reduction at 75%)
        assert bonus == 4000.0
    
    def test_bonus_attendance_just_below_threshold(self):
        """BVA11: Attendance just below 75% threshold (74%)"""
        self.service.set_attendance("E008", 74.0)
        record = EmployeeRecord("E008", "Below Threshold", 50000, 80, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 50000 * (80/100) * 0.10 * 0.5 = 2000 (50% reduction)
        assert bonus == 2000.0
    
    def test_bonus_very_low_attendance(self):
        """BVA12: Very low attendance (30%)"""
        self.service.set_attendance("E009", 30.0)
        record = EmployeeRecord("E009", "Poor Attendance", 60000, 90, 0.2)
        
        bonus = self.processor.compute_performance_bonus(record)
        # Expected: 60000 * (90/100) * 0.10 * 0.5 = 2700 (50% reduction)
        assert bonus == 2700.0
    
    # FAULT INJECTION - Invalid records
    def test_bonus_none_record(self):
        """FAULT10: Calculate bonus for None record"""
        with pytest.raises(ValueError, match="EmployeeRecord is None"):
            self.processor.compute_performance_bonus(None)
    
    def test_bonus_negative_performance_score(self):
        """FAULT11: Negative performance score"""
        record = EmployeeRecord("E010", "Invalid", 50000, -10, 0.2)
        with pytest.raises(ValueError, match="Performance score must be between 0 and 100"):
            self.processor.compute_performance_bonus(record)
    
    def test_bonus_excessive_performance_score(self):
        """FAULT12: Performance score exceeding maximum (>100)"""
        record = EmployeeRecord("E011", "Invalid", 50000, 150, 0.2)
        with pytest.raises(ValueError, match="Performance score must be between 0 and 100"):
            self.processor.compute_performance_bonus(record)


class TestPayrollProcessorGrossSalary:
    """Test suite for gross salary calculation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MockAttendanceService()
        self.processor = PayrollProcessor(self.service)
    
    # EQUIVALENCE PARTITIONING
    def test_gross_salary_with_bonus(self):
        """EP12: Gross salary includes base + bonus"""
        self.service.set_attendance("E101", 90.0)
        record = EmployeeRecord("E101", "Employee", 50000, 80, 0.2)
        
        gross = self.processor.compute_gross_salary(record)
        # Expected: 50000 + (50000 * 0.8 * 0.1) = 50000 + 4000 = 54000
        assert gross == 54000.0
    
    def test_gross_salary_zero_bonus(self):
        """EP13: Gross salary with zero performance"""
        self.service.set_attendance("E102", 80.0)
        record = EmployeeRecord("E102", "Zero Performance", 40000, 0, 0.15)
        
        gross = self.processor.compute_gross_salary(record)
        # Expected: 40000 + 0 = 40000
        assert gross == 40000.0
    
    # BOUNDARY VALUE ANALYSIS - Salary boundaries
    def test_gross_salary_minimum_base(self):
        """BVA13: Minimum base salary (0)"""
        self.service.set_attendance("E103", 80.0)
        record = EmployeeRecord("E103", "Minimum", 0, 50, 0.1)
        
        gross = self.processor.compute_gross_salary(record)
        assert gross == 0.0
    
    def test_gross_salary_very_high_base(self):
        """BVA14: Very high base salary"""
        self.service.set_attendance("E104", 95.0)
        record = EmployeeRecord("E104", "Executive", 500000, 95, 0.3)
        
        gross = self.processor.compute_gross_salary(record)
        # Expected: 500000 + (500000 * 0.95 * 0.1) = 500000 + 47500 = 547500
        assert gross == 547500.0
    
    # FAULT INJECTION
    def test_gross_salary_negative_base(self):
        """FAULT13: Negative base salary"""
        record = EmployeeRecord("E105", "Invalid", -10000, 70, 0.2)
        with pytest.raises(ValueError, match="Base salary cannot be negative"):
            self.processor.compute_gross_salary(record)


class TestPayrollProcessorTaxCalculation:
    """Test suite for tax calculation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MockAttendanceService()
        self.processor = PayrollProcessor(self.service)
    
    # EQUIVALENCE PARTITIONING - Different tax rates
    def test_tax_with_standard_rate(self):
        """EP14: Tax with standard rate (20%)"""
        record = EmployeeRecord("E201", "Employee", 50000, 70, 0.2)
        tax = self.processor.compute_tax(record, 60000)
        # Expected: 60000 * 0.2 = 12000
        assert tax == 12000.0
    
    def test_tax_with_low_rate(self):
        """EP15: Tax with low rate (10%)"""
        record = EmployeeRecord("E202", "Employee", 30000, 60, 0.1)
        tax = self.processor.compute_tax(record, 35000)
        # Expected: 35000 * 0.1 = 3500
        assert tax == 3500.0
    
    def test_tax_with_high_rate(self):
        """EP16: Tax with high rate (35%)"""
        record = EmployeeRecord("E203", "High Earner", 100000, 85, 0.35)
        tax = self.processor.compute_tax(record, 110000)
        # Expected: 110000 * 0.35 = 38500
        assert tax == 38500.0
    
    # BOUNDARY VALUE ANALYSIS - Tax rate boundaries
    def test_tax_zero_rate(self):
        """BVA15: Tax rate at minimum (0%)"""
        record = EmployeeRecord("E204", "Tax Exempt", 40000, 70, 0.0)
        tax = self.processor.compute_tax(record, 45000)
        assert tax == 0.0
    
    def test_tax_maximum_rate(self):
        """BVA16: Tax rate at maximum (100%)"""
        record = EmployeeRecord("E205", "Full Tax", 50000, 70, 1.0)
        tax = self.processor.compute_tax(record, 55000)
        # Expected: 55000 * 1.0 = 55000
        assert tax == 55000.0
    
    # BOUNDARY VALUE ANALYSIS - Gross salary boundaries
    def test_tax_zero_gross_salary(self):
        """BVA17: Tax on zero gross salary"""
        record = EmployeeRecord("E206", "Zero Gross", 0, 50, 0.15)
        tax = self.processor.compute_tax(record, 0)
        assert tax == 0.0
    
    # FAULT INJECTION - Invalid tax rates
    def test_tax_negative_rate(self):
        """FAULT14: Negative tax rate"""
        record = EmployeeRecord("E207", "Invalid", 50000, 70, -0.1)
        with pytest.raises(ValueError, match="Invalid tax rate"):
            self.processor.compute_tax(record, 55000)
    
    def test_tax_excessive_rate(self):
        """FAULT15: Tax rate exceeding 100%"""
        record = EmployeeRecord("E208", "Invalid", 50000, 70, 1.5)
        with pytest.raises(ValueError, match="Invalid tax rate"):
            self.processor.compute_tax(record, 55000)
    
    def test_tax_negative_gross_salary(self):
        """FAULT16: Negative gross salary"""
        record = EmployeeRecord("E209", "Employee", 50000, 70, 0.2)
        with pytest.raises(ValueError, match="Gross salary cannot be negative"):
            self.processor.compute_tax(record, -10000)
    
    # FAULT INJECTION - Missing tax rate
    def test_tax_none_record(self):
        """FAULT17: Calculate tax for None record"""
        with pytest.raises(ValueError, match="EmployeeRecord is None"):
            self.processor.compute_tax(None, 50000)


class TestPayrollProcessorNetSalary:
    """Test suite for net salary calculation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MockAttendanceService()
        self.processor = PayrollProcessor(self.service)
    
    # EQUIVALENCE PARTITIONING - Complete calculation
    def test_net_salary_standard_case(self):
        """EP17: Standard net salary calculation"""
        self.service.set_attendance("E301", 85.0)
        record = EmployeeRecord("E301", "Employee", 50000, 80, 0.2)
        
        net = self.processor.compute_net_salary(record)
        # Gross: 50000 + (50000 * 0.8 * 0.1) = 54000
        # Tax: 54000 * 0.2 = 10800
        # Net: 54000 - 10800 = 43200
        assert net == 43200.0
    
    def test_net_salary_with_reduced_bonus(self):
        """EP18: Net salary with attendance penalty"""
        self.service.set_attendance("E302", 70.0)  # Below 75%
        record = EmployeeRecord("E302", "Employee", 60000, 80, 0.25)
        
        net = self.processor.compute_net_salary(record)
        # Bonus: 60000 * 0.8 * 0.1 * 0.5 = 2400 (reduced)
        # Gross: 60000 + 2400 = 62400
        # Tax: 62400 * 0.25 = 15600
        # Net: 62400 - 15600 = 46800
        assert net == 46800.0
    
    def test_net_salary_zero_performance(self):
        """EP19: Net salary with zero performance bonus"""
        self.service.set_attendance("E303", 80.0)
        record = EmployeeRecord("E303", "Zero Performance", 40000, 0, 0.15)
        
        net = self.processor.compute_net_salary(record)
        # Gross: 40000 + 0 = 40000
        # Tax: 40000 * 0.15 = 6000
        # Net: 40000 - 6000 = 34000
        assert net == 34000.0
    
    # BOUNDARY VALUE ANALYSIS
    def test_net_salary_zero_tax(self):
        """BVA18: Net salary with zero tax rate"""
        self.service.set_attendance("E304", 90.0)
        record = EmployeeRecord("E304", "Tax Exempt", 45000, 70, 0.0)
        
        net = self.processor.compute_net_salary(record)
        # Gross: 45000 + (45000 * 0.7 * 0.1) = 45000 + 3150 = 48150
        # Tax: 48150 * 0 = 0
        # Net: 48150
        assert net == 48150.0
    
    def test_net_salary_maximum_tax(self):
        """BVA19: Net salary with 100% tax rate"""
        self.service.set_attendance("E305", 85.0)
        record = EmployeeRecord("E305", "Full Tax", 30000, 60, 1.0)
        
        net = self.processor.compute_net_salary(record)
        # Net should be 0 (all taxed)
        assert net == 0.0


class TestPayrollProcessorWithMocks:
    """Test suite using mocked attendance service"""
    
    def test_with_mock_attendance_service_unavailable(self):
        """MOCK1: Handle unavailable attendance service gracefully"""
        mock_service = Mock(spec=AttendanceService)
        mock_service.get_monthly_attendance_percentage.return_value = 80.0
        
        processor = PayrollProcessor(mock_service)
        record = EmployeeRecord("E401", "Employee", 50000, 75, 0.2)
        
        bonus = processor.compute_performance_bonus(record)
        
        # Verify attendance service was called
        mock_service.get_monthly_attendance_percentage.assert_called_once_with("E401")
        assert bonus == 3750.0  # 50000 * 0.75 * 0.1
    
    def test_with_mock_attendance_service_returns_zero(self):
        """MOCK2: Handle zero attendance from mocked service"""
        mock_service = Mock(spec=AttendanceService)
        mock_service.get_monthly_attendance_percentage.return_value = 0.0
        
        processor = PayrollProcessor(mock_service)
        record = EmployeeRecord("E402", "Employee", 50000, 90, 0.2)
        
        bonus = processor.compute_performance_bonus(record)
        
        # Bonus should be reduced by 50% due to attendance < 75%
        # 50000 * 0.9 * 0.1 * 0.5 = 2250
        assert bonus == 2250.0
    
    def test_with_mock_attendance_service_returns_hundred(self):
        """MOCK3: Handle perfect attendance from mocked service"""
        mock_service = Mock(spec=AttendanceService)
        mock_service.get_monthly_attendance_percentage.return_value = 100.0
        
        processor = PayrollProcessor(mock_service)
        record = EmployeeRecord("E403", "Perfect", 60000, 85, 0.22)
        
        bonus = processor.compute_performance_bonus(record)
        
        # 60000 * 0.85 * 0.1 = 5100
        assert bonus == 5100.0

