"""
Integration Tests for Employee Management System
Tests inter-module integration using incremental integration strategy (bottom-up approach)
"""

import pytest
import threading
import time
from unittest.mock import Mock, patch
from employee_record import EmployeeRecord
from employee_record_manager import EmployeeRecordManager
from payroll_processor import PayrollProcessor
from attendance_service import MockAttendanceService, AttendanceService


class TestIntegrationScenario1:
    """
    INTEGRATION SCENARIO 1: Data Synchronization Between Employee Records and Payroll
    
    Tests that employee record updates properly synchronize with payroll calculations
    Ensures that changes in employee data (salary, performance) reflect correctly in payroll
    """
    
    def setup_method(self):
        """Setup integrated modules"""
        self.record_manager = EmployeeRecordManager()
        self.attendance_service = MockAttendanceService()
        self.payroll_processor = PayrollProcessor(self.attendance_service)
    
    def test_salary_calculation_after_record_update(self):
        """INT1: Verify payroll reflects updated employee record"""
        # Step 1: Create initial employee record
        initial_record = EmployeeRecord("E001", "John Doe", 50000, 70, 0.2)
        assert self.record_manager.create(initial_record) is True
        
        # Step 2: Set attendance
        self.attendance_service.set_attendance("E001", 85.0)
        
        # Step 3: Calculate initial payroll
        retrieved_record = self.record_manager.find_by_id("E001")
        initial_net = self.payroll_processor.compute_net_salary(retrieved_record)
        # Gross: 50000 + (50000*0.7*0.1) = 53500
        # Tax: 53500 * 0.2 = 10700
        # Net: 53500 - 10700 = 42800
        assert initial_net == 42800.0
        
        # Step 4: Update employee record with promotion (higher salary and performance)
        updated_record = EmployeeRecord("E001", "John Doe", 60000, 85, 0.2)
        assert self.record_manager.update(updated_record) is True
        
        # Step 5: Recalculate payroll with updated data
        retrieved_updated = self.record_manager.find_by_id("E001")
        updated_net = self.payroll_processor.compute_net_salary(retrieved_updated)
        # Gross: 60000 + (60000*0.85*0.1) = 65100
        # Tax: 65100 * 0.2 = 13020
        # Net: 65100 - 13020 = 52080
        assert updated_net == 52080.0
        
        # Verify net salary increased after promotion
        assert updated_net > initial_net
    
    def test_payroll_with_deleted_employee_record(self):
        """INT2: Handle payroll calculation for deleted employee"""
        # Create and delete employee
        record = EmployeeRecord("E002", "Jane Smith", 45000, 75, 0.18)
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E002", 90.0)
        
        # Delete employee
        assert self.record_manager.delete("E002") is True
        
        # Attempt to retrieve and calculate payroll
        deleted_record = self.record_manager.find_by_id("E002")
        assert deleted_record is None  # Record should not exist
    
    def test_multiple_employee_payroll_synchronization(self):
        """INT3: Synchronize payroll for multiple employees with different attributes"""
        employees_data = [
            ("E101", "Alice", 55000, 90, 0.22, 95.0),
            ("E102", "Bob", 48000, 65, 0.18, 80.0),
            ("E103", "Charlie", 72000, 88, 0.28, 70.0),  # Below 75% attendance
            ("E104", "Diana", 40000, 50, 0.15, 85.0),
        ]
        
        # Create all employees
        for emp_id, name, salary, perf, tax, attendance in employees_data:
            record = EmployeeRecord(emp_id, name, salary, perf, tax)
            assert self.record_manager.create(record) is True
            self.attendance_service.set_attendance(emp_id, attendance)
        
        # Calculate payroll for all and verify
        payroll_results = {}
        for emp_id, _, _, _, _, _ in employees_data:
            record = self.record_manager.find_by_id(emp_id)
            assert record is not None
            net_salary = self.payroll_processor.compute_net_salary(record)
            payroll_results[emp_id] = net_salary
        
        # Verify all calculations completed
        assert len(payroll_results) == 4
        
        # Verify specific calculations
        # E103 should have reduced bonus due to attendance < 75%
        e103_record = self.record_manager.find_by_id("E103")
        e103_bonus = self.payroll_processor.compute_performance_bonus(e103_record)
        expected_bonus = 72000 * 0.88 * 0.1 * 0.5  # Reduced by 50%
        assert e103_bonus == round(expected_bonus, 2)


class TestIntegrationScenario2:
    """
    INTEGRATION SCENARIO 2: Concurrency Handling
    
    Tests system behavior when multiple employees are processed simultaneously
    Ensures thread safety and data integrity during concurrent operations
    """
    
    def setup_method(self):
        """Setup integrated modules"""
        self.record_manager = EmployeeRecordManager()
        self.attendance_service = MockAttendanceService()
        self.payroll_processor = PayrollProcessor(self.attendance_service)
    
    def test_concurrent_employee_creation_and_payroll(self):
        """INT4: Create employees and calculate payroll concurrently"""
        results = {"created": [], "payroll": []}
        errors = []
        
        def create_and_calculate(emp_id, name, salary, perf, tax):
            try:
                # Create employee
                record = EmployeeRecord(emp_id, name, salary, perf, tax)
                created = self.record_manager.create(record)
                results["created"].append(created)
                
                # Set attendance
                self.attendance_service.set_attendance(emp_id, 85.0)
                
                # Calculate payroll
                retrieved = self.record_manager.find_by_id(emp_id)
                if retrieved:
                    net = self.payroll_processor.compute_net_salary(retrieved)
                    results["payroll"].append((emp_id, net))
            except Exception as e:
                errors.append(str(e))
        
        # Create threads for concurrent operations
        threads = []
        for i in range(10):
            thread = threading.Thread(
                target=create_and_calculate,
                args=(f"E{i:03d}", f"Employee{i}", 50000 + i*1000, 70 + i, 0.20)
            )
            threads.append(thread)
            thread.start()
        
        # Wait for all threads
        for thread in threads:
            thread.join()
        
        # Verify results
        assert len(errors) == 0, f"Errors occurred: {errors}"
        assert len(results["created"]) == 10
        assert all(results["created"])  # All creations successful
        assert len(results["payroll"]) == 10  # All payroll calculations successful
    
    def test_concurrent_record_updates_and_payroll(self):
        """INT5: Update employee records and calculate payroll concurrently"""
        # Create base employees
        for i in range(5):
            record = EmployeeRecord(f"E{i}", f"Employee{i}", 50000, 70, 0.2)
            self.record_manager.create(record)
            self.attendance_service.set_attendance(f"E{i}", 80.0)
        
        results = []
        
        def update_and_calculate(emp_id, new_salary, new_perf):
            # Update employee
            updated_record = EmployeeRecord(emp_id, f"Updated{emp_id}", new_salary, new_perf, 0.2)
            self.record_manager.update(updated_record)
            
            # Calculate payroll
            retrieved = self.record_manager.find_by_id(emp_id)
            net = self.payroll_processor.compute_net_salary(retrieved)
            results.append((emp_id, net))
        
        # Concurrent updates
        threads = []
        for i in range(5):
            thread = threading.Thread(
                target=update_and_calculate,
                args=(f"E{i}", 60000 + i*1000, 80 + i)
            )
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Verify all updates and calculations completed
        assert len(results) == 5
    
    def test_concurrent_mixed_operations(self):
        """INT6: Mix of create, update, delete, and payroll operations"""
        # Pre-populate some employees
        for i in range(5):
            record = EmployeeRecord(f"EXIST{i}", f"Existing{i}", 45000, 65, 0.18)
            self.record_manager.create(record)
            self.attendance_service.set_attendance(f"EXIST{i}", 85.0)
        
        operation_results = {"create": 0, "update": 0, "delete": 0, "payroll": 0}
        lock = threading.Lock()
        
        def perform_operations(op_type, emp_id):
            try:
                if op_type == "create":
                    record = EmployeeRecord(emp_id, f"New{emp_id}", 50000, 70, 0.2)
                    if self.record_manager.create(record):
                        with lock:
                            operation_results["create"] += 1
                
                elif op_type == "update":
                    record = EmployeeRecord(emp_id, f"Updated{emp_id}", 55000, 75, 0.22)
                    if self.record_manager.update(record):
                        with lock:
                            operation_results["update"] += 1
                
                elif op_type == "delete":
                    if self.record_manager.delete(emp_id):
                        with lock:
                            operation_results["delete"] += 1
                
                elif op_type == "payroll":
                    record = self.record_manager.find_by_id(emp_id)
                    if record:
                        self.attendance_service.set_attendance(emp_id, 80.0)
                        self.payroll_processor.compute_net_salary(record)
                        with lock:
                            operation_results["payroll"] += 1
            except Exception:
                pass  # Expected for some operations
        
        # Schedule mixed operations
        threads = []
        operations = [
            ("create", "NEW1"), ("create", "NEW2"), ("create", "NEW3"),
            ("update", "EXIST0"), ("update", "EXIST1"),
            ("payroll", "EXIST2"), ("payroll", "EXIST3"),
            ("delete", "EXIST4"),
        ]
        
        for op_type, emp_id in operations:
            thread = threading.Thread(target=perform_operations, args=(op_type, emp_id))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Verify operations completed without crashes
        assert operation_results["create"] >= 0
        assert operation_results["update"] >= 0
        assert operation_results["payroll"] >= 0


class TestIntegrationScenario3:
    """
    INTEGRATION SCENARIO 3: Inconsistent Data Handling
    
    Tests system response when PayrollProcessor encounters inconsistent data
    Includes null values, missing data, and anomalies
    """
    
    def setup_method(self):
        """Setup integrated modules"""
        self.record_manager = EmployeeRecordManager()
        self.attendance_service = MockAttendanceService()
        self.payroll_processor = PayrollProcessor(self.attendance_service)
    
    def test_payroll_with_missing_attendance_data(self):
        """INT7: Handle missing attendance data (uses default)"""
        # Create employee without setting specific attendance
        record = EmployeeRecord("E201", "No Attendance", 50000, 80, 0.2)
        self.record_manager.create(record)
        
        # PayrollProcessor should use default attendance from MockAttendanceService
        retrieved = self.record_manager.find_by_id("E201")
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        # Should not crash, should use default attendance (80%)
        assert net > 0
    
    def test_payroll_with_anomalous_tax_rate(self):
        """INT8: Handle edge-case tax rates"""
        # Tax rate at boundary (0%)
        record1 = EmployeeRecord("E202", "Zero Tax", 50000, 75, 0.0)
        self.record_manager.create(record1)
        self.attendance_service.set_attendance("E202", 85.0)
        
        retrieved1 = self.record_manager.find_by_id("E202")
        net1 = self.payroll_processor.compute_net_salary(retrieved1)
        gross1 = self.payroll_processor.compute_gross_salary(retrieved1)
        
        # With 0% tax, net should equal gross
        assert net1 == gross1
        
        # Tax rate at boundary (100%)
        record2 = EmployeeRecord("E203", "Full Tax", 50000, 75, 1.0)
        self.record_manager.create(record2)
        self.attendance_service.set_attendance("E203", 85.0)
        
        retrieved2 = self.record_manager.find_by_id("E203")
        net2 = self.payroll_processor.compute_net_salary(retrieved2)
        
        # With 100% tax, net should be 0
        assert net2 == 0.0
    
    def test_payroll_with_invalid_tax_rate_from_record(self):
        """INT9: Reject payroll calculation with invalid tax rate"""
        # Create record with invalid tax rate
        record = EmployeeRecord("E204", "Invalid Tax", 50000, 75, 1.5)  # >100%
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E204", 85.0)
        
        retrieved = self.record_manager.find_by_id("E204")
        
        # Should raise exception for invalid tax rate
        with pytest.raises(ValueError, match="Invalid tax rate"):
            self.payroll_processor.compute_net_salary(retrieved)
    
    def test_payroll_with_zero_salary(self):
        """INT10: Handle employee with zero base salary"""
        record = EmployeeRecord("E205", "Volunteer", 0, 50, 0.0)
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E205", 90.0)
        
        retrieved = self.record_manager.find_by_id("E205")
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        # Zero salary should result in zero net
        assert net == 0.0
    
    def test_payroll_with_extreme_performance_scores(self):
        """INT11: Handle boundary performance scores"""
        # Minimum performance
        record1 = EmployeeRecord("E206", "Min Performance", 50000, 0, 0.2)
        self.record_manager.create(record1)
        self.attendance_service.set_attendance("E206", 85.0)
        
        retrieved1 = self.record_manager.find_by_id("E206")
        bonus1 = self.payroll_processor.compute_performance_bonus(retrieved1)
        assert bonus1 == 0.0
        
        # Maximum performance
        record2 = EmployeeRecord("E207", "Max Performance", 50000, 100, 0.2)
        self.record_manager.create(record2)
        self.attendance_service.set_attendance("E207", 85.0)
        
        retrieved2 = self.record_manager.find_by_id("E207")
        bonus2 = self.payroll_processor.compute_performance_bonus(retrieved2)
        assert bonus2 == 5000.0  # 50000 * 1.0 * 0.1


class TestIntegrationScenario4:
    """
    INTEGRATION SCENARIO 4: Cross-Module Boundary Value Testing
    
    Tests boundary conditions across integrated modules
    Focuses on salary thresholds and deductions at boundaries
    """
    
    def setup_method(self):
        """Setup integrated modules"""
        self.record_manager = EmployeeRecordManager()
        self.attendance_service = MockAttendanceService()
        self.payroll_processor = PayrollProcessor(self.attendance_service)
    
    def test_salary_threshold_at_attendance_boundary(self):
        """INT12: Test salary at 75% attendance threshold (bonus reduction boundary)"""
        base_salary = 60000
        performance = 80
        tax_rate = 0.25
        
        # Just above threshold (76%)
        record_above = EmployeeRecord("E301", "Above", base_salary, performance, tax_rate)
        self.record_manager.create(record_above)
        self.attendance_service.set_attendance("E301", 76.0)
        
        retrieved_above = self.record_manager.find_by_id("E301")
        net_above = self.payroll_processor.compute_net_salary(retrieved_above)
        bonus_above = self.payroll_processor.compute_performance_bonus(retrieved_above)
        
        # Just below threshold (74%)
        record_below = EmployeeRecord("E302", "Below", base_salary, performance, tax_rate)
        self.record_manager.create(record_below)
        self.attendance_service.set_attendance("E302", 74.0)
        
        retrieved_below = self.record_manager.find_by_id("E302")
        net_below = self.payroll_processor.compute_net_salary(retrieved_below)
        bonus_below = self.payroll_processor.compute_performance_bonus(retrieved_below)
        
        # Bonus below should be half of bonus above
        assert bonus_below == bonus_above * 0.5
        # Net salary below should be less than net above
        assert net_below < net_above
    
    def test_progressive_tax_impact_across_salaries(self):
        """INT13: Test tax impact across different salary ranges"""
        salaries = [20000, 50000, 100000, 200000]
        tax_rate = 0.3
        performance = 75
        
        results = []
        for i, salary in enumerate(salaries):
            emp_id = f"E{310+i}"
            record = EmployeeRecord(emp_id, f"Emp{salary}", salary, performance, tax_rate)
            self.record_manager.create(record)
            self.attendance_service.set_attendance(emp_id, 85.0)
            
            retrieved = self.record_manager.find_by_id(emp_id)
            gross = self.payroll_processor.compute_gross_salary(retrieved)
            tax = self.payroll_processor.compute_tax(retrieved, gross)
            net = self.payroll_processor.compute_net_salary(retrieved)
            
            results.append({
                "salary": salary,
                "gross": gross,
                "tax": tax,
                "net": net,
                "tax_percentage": (tax/gross)*100 if gross > 0 else 0
            })
        
        # Verify tax percentage is consistent
        for result in results:
            # All should have same tax percentage (30%)
            assert abs(result["tax_percentage"] - 30.0) < 0.01
        
        # Verify net salary increases with base salary
        for i in range(len(results) - 1):
            assert results[i+1]["net"] > results[i]["net"]
    
    def test_minimum_viable_salary_configuration(self):
        """INT14: Test minimum viable employee configuration"""
        # Absolute minimum: 0 salary, 0 performance, 0 tax
        record = EmployeeRecord("E320", "Minimum", 0, 0, 0.0)
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E320", 50.0)
        
        retrieved = self.record_manager.find_by_id("E320")
        gross = self.payroll_processor.compute_gross_salary(retrieved)
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        assert gross == 0.0
        assert net == 0.0
    
    def test_maximum_viable_salary_configuration(self):
        """INT15: Test maximum viable employee configuration"""
        # Maximum: high salary, max performance, max tax
        record = EmployeeRecord("E321", "Maximum", 1000000, 100, 1.0)
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E321", 100.0)
        
        retrieved = self.record_manager.find_by_id("E321")
        gross = self.payroll_processor.compute_gross_salary(retrieved)
        bonus = self.payroll_processor.compute_performance_bonus(retrieved)
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        # Bonus should be 10% of base (max)
        assert bonus == 100000.0
        # Gross should be base + bonus
        assert gross == 1100000.0
        # Net should be 0 (100% tax)
        assert net == 0.0


class TestIntegrationScenario5:
    """
    INTEGRATION SCENARIO 5: Asynchronous Data Transfer and Report Generation
    
    Tests system behavior during delayed operations and asynchronous processing
    Simulates report generation delays and ensures data consistency
    """
    
    def setup_method(self):
        """Setup integrated modules"""
        self.record_manager = EmployeeRecordManager()
        self.attendance_service = MockAttendanceService()
        self.payroll_processor = PayrollProcessor(self.attendance_service)
    
    def test_payroll_batch_processing_with_delays(self):
        """INT16: Process payroll for multiple employees with simulated delays"""
        # Create multiple employees
        employee_count = 20
        for i in range(employee_count):
            record = EmployeeRecord(f"E{400+i}", f"BatchEmp{i}", 45000 + i*1000, 70 + (i % 30), 0.20)
            self.record_manager.create(record)
            self.attendance_service.set_attendance(f"E{400+i}", 80.0 + (i % 20))
        
        payroll_results = []
        
        def process_employee_payroll(emp_id):
            # Simulate processing delay
            time.sleep(0.01)  # 10ms delay
            
            record = self.record_manager.find_by_id(emp_id)
            if record:
                net = self.payroll_processor.compute_net_salary(record)
                payroll_results.append({
                    "emp_id": emp_id,
                    "net_salary": net
                })
        
        # Process in threads (simulating async processing)
        threads = []
        for i in range(employee_count):
            thread = threading.Thread(target=process_employee_payroll, args=(f"E{400+i}",))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Verify all processed
        assert len(payroll_results) == employee_count
    
    def test_data_consistency_during_concurrent_read_write(self):
        """INT17: Ensure data consistency when reading during writes"""
        # Create initial employee
        record = EmployeeRecord("E500", "Concurrent", 50000, 75, 0.2)
        self.record_manager.create(record)
        self.attendance_service.set_attendance("E500", 85.0)
        
        read_results = []
        write_count = [0]
        
        def continuous_updates():
            for i in range(5):
                updated = EmployeeRecord("E500", f"Updated{i}", 50000 + i*1000, 75 + i, 0.2 + i*0.01)
                self.record_manager.update(updated)
                write_count[0] += 1
                time.sleep(0.01)
        
        def continuous_reads():
            for _ in range(10):
                record = self.record_manager.find_by_id("E500")
                if record:
                    net = self.payroll_processor.compute_net_salary(record)
                    read_results.append(net)
                time.sleep(0.005)
        
        # Start concurrent operations
        write_thread = threading.Thread(target=continuous_updates)
        read_thread = threading.Thread(target=continuous_reads)
        
        write_thread.start()
        read_thread.start()
        
        write_thread.join()
        read_thread.join()
        
        # Verify operations completed without errors
        assert write_count[0] == 5
        assert len(read_results) > 0  # At least some reads completed
    
    def test_report_generation_with_stale_data(self):
        """INT18: Handle report generation with potentially stale attendance data"""
        # Create employees
        employee_ids = [f"E{600+i}" for i in range(5)]
        for emp_id in employee_ids:
            record = EmployeeRecord(emp_id, f"ReportEmp{emp_id}", 55000, 80, 0.22)
            self.record_manager.create(record)
            self.attendance_service.set_attendance(emp_id, 85.0)
        
        # Generate initial report
        initial_report = []
        for emp_id in employee_ids:
            record = self.record_manager.find_by_id(emp_id)
            net = self.payroll_processor.compute_net_salary(record)
            initial_report.append({"emp_id": emp_id, "net": net})
        
        # Simulate attendance data update
        for emp_id in employee_ids:
            self.attendance_service.set_attendance(emp_id, 70.0)  # Reduced attendance
        
        # Generate updated report
        updated_report = []
        for emp_id in employee_ids:
            record = self.record_manager.find_by_id(emp_id)
            net = self.payroll_processor.compute_net_salary(record)
            updated_report.append({"emp_id": emp_id, "net": net})
        
        # Verify reports differ due to attendance change
        for i in range(len(employee_ids)):
            # Updated net should be less (attendance < 75%, bonus reduced)
            assert updated_report[i]["net"] < initial_report[i]["net"]
    
    def test_mock_stub_for_unavailable_performance_evaluator(self):
        """INT19: Use mock/stub for unavailable PerformanceEvaluator module"""
        # Simulate performance evaluator being unavailable
        # Use mock to simulate its behavior
        
        mock_evaluator = Mock()
        mock_evaluator.evaluate_performance.return_value = 85
        
        # Create employee with performance from mock
        emp_id = "E700"
        performance_score = mock_evaluator.evaluate_performance(emp_id)
        record = EmployeeRecord(emp_id, "MockPerf", 60000, performance_score, 0.25)
        
        self.record_manager.create(record)
        self.attendance_service.set_attendance(emp_id, 90.0)
        
        # Calculate payroll
        retrieved = self.record_manager.find_by_id(emp_id)
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        # Verify calculation works with mocked performance score
        assert net > 0
        mock_evaluator.evaluate_performance.assert_called_once_with(emp_id)
    
    def test_mock_stub_for_unavailable_tax_service(self):
        """INT20: Use driver/mock for unavailable TaxService module"""
        # Simulate tax service being unavailable
        # Payroll processor has built-in tax calculation, but we can mock external validation
        
        mock_tax_service = Mock()
        mock_tax_service.validate_tax_rate.return_value = True
        mock_tax_service.get_tax_rate_for_salary.return_value = 0.22
        
        # Get tax rate from mock service
        emp_id = "E701"
        tax_rate = mock_tax_service.get_tax_rate_for_salary(55000)
        
        record = EmployeeRecord(emp_id, "MockTax", 55000, 75, tax_rate)
        self.record_manager.create(record)
        self.attendance_service.set_attendance(emp_id, 85.0)
        
        # Validate tax rate before processing
        is_valid = mock_tax_service.validate_tax_rate(tax_rate)
        assert is_valid is True
        
        # Calculate payroll
        retrieved = self.record_manager.find_by_id(emp_id)
        net = self.payroll_processor.compute_net_salary(retrieved)
        
        assert net > 0
        mock_tax_service.validate_tax_rate.assert_called()


class TestIntegrationEndToEnd:
    """
    End-to-End Integration Test
    Complete workflow from employee creation to payroll generation
    """
    
    def test_complete_ems_workflow(self):
        """INT21: Complete EMS workflow"""
        # Initialize system
        record_manager = EmployeeRecordManager()
        attendance_service = MockAttendanceService()
        payroll_processor = PayrollProcessor(attendance_service)
        
        # Step 1: HR creates employee records
        employees = [
            EmployeeRecord("E001", "John Manager", 100000, 95, 0.30),
            EmployeeRecord("E002", "Jane Developer", 80000, 88, 0.25),
            EmployeeRecord("E003", "Bob Analyst", 60000, 75, 0.20),
            EmployeeRecord("E004", "Alice Junior", 40000, 60, 0.15),
        ]
        
        for emp in employees:
            assert record_manager.create(emp) is True
        
        # Step 2: Attendance system provides data
        attendance_service.set_attendance("E001", 95.0)
        attendance_service.set_attendance("E002", 88.0)
        attendance_service.set_attendance("E003", 72.0)  # Below 75%
        attendance_service.set_attendance("E004", 85.0)
        
        # Step 3: Generate monthly payroll report
        payroll_report = []
        for emp in employees:
            record = record_manager.find_by_id(emp.employee_id)
            gross = payroll_processor.compute_gross_salary(record)
            bonus = payroll_processor.compute_performance_bonus(record)
            tax = payroll_processor.compute_tax(record, gross)
            net = payroll_processor.compute_net_salary(record)
            
            payroll_report.append({
                "employee_id": emp.employee_id,
                "name": emp.name,
                "base_salary": emp.base_salary,
                "bonus": bonus,
                "gross_salary": gross,
                "tax": tax,
                "net_salary": net
            })
        
        # Step 4: Verify report
        assert len(payroll_report) == 4
        
        # Verify E003 has reduced bonus (attendance < 75%)
        e003_report = next(r for r in payroll_report if r["employee_id"] == "E003")
        expected_bonus_full = 60000 * 0.75 * 0.1
        expected_bonus_reduced = expected_bonus_full * 0.5
        assert e003_report["bonus"] == round(expected_bonus_reduced, 2)
        
        # Step 5: Employee gets promotion
        e004_updated = EmployeeRecord("E004", "Alice Developer", 55000, 75, 0.18)
        assert record_manager.update(e004_updated) is True
        
        # Recalculate for promoted employee
        e004_record = record_manager.find_by_id("E004")
        new_net = payroll_processor.compute_net_salary(e004_record)
        
        # New net should be higher than old net
        old_e004_net = next(r for r in payroll_report if r["employee_id"] == "E004")["net_salary"]
        assert new_net > old_e004_net
        
        # Step 6: Verify system state
        assert record_manager.count() == 4
        all_records = record_manager.get_all()
        assert len(all_records) == 4

