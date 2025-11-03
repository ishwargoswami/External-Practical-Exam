"""
Unit Tests for Employee Record Manager
Tests CRUD operations with equivalence partitioning, boundary value analysis, and fault injection
"""

import pytest
import threading
import time
from employee_record import EmployeeRecord
from employee_record_manager import EmployeeRecordManager


class TestEmployeeRecordManagerCreate:
    """Test suite for create operation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.manager = EmployeeRecordManager()
    
    # EQUIVALENCE PARTITIONING - Valid inputs
    def test_create_valid_employee(self):
        """EP1: Valid employee record with all fields"""
        record = EmployeeRecord("E001", "John Doe", 50000, 85, 0.2, "IT")
        assert self.manager.create(record) is True
        assert self.manager.count() == 1
    
    def test_create_employee_minimal_fields(self):
        """EP2: Valid employee with minimal required fields"""
        record = EmployeeRecord("E002", "Jane Smith", 30000, 50, 0.15)
        assert self.manager.create(record) is True
        assert self.manager.find_by_id("E002") is not None
    
    # BOUNDARY VALUE ANALYSIS - Employee ID
    def test_create_employee_single_char_id(self):
        """BVA1: Employee ID with single character"""
        record = EmployeeRecord("A", "Test User", 25000, 60, 0.1)
        assert self.manager.create(record) is True
    
    def test_create_employee_long_id(self):
        """BVA2: Employee ID with very long string"""
        long_id = "E" * 100
        record = EmployeeRecord(long_id, "Test User", 25000, 60, 0.1)
        assert self.manager.create(record) is True
    
    # FAULT INJECTION - Duplicate IDs
    def test_create_duplicate_employee_id(self):
        """FAULT1: Attempting to create duplicate employee ID"""
        record1 = EmployeeRecord("E003", "Alice", 40000, 70, 0.18)
        record2 = EmployeeRecord("E003", "Bob", 45000, 80, 0.20)
        
        assert self.manager.create(record1) is True
        assert self.manager.create(record2) is False  # Should reject duplicate
        assert self.manager.count() == 1
    
    # FAULT INJECTION - None record
    def test_create_none_record(self):
        """FAULT2: Attempting to create None record"""
        with pytest.raises(ValueError, match="record is None"):
            self.manager.create(None)
    
    # FAULT INJECTION - Empty/None employee ID
    def test_create_empty_employee_id(self):
        """FAULT3: Employee with empty ID"""
        record = EmployeeRecord("", "Test User", 25000, 60, 0.1)
        with pytest.raises(ValueError, match="ID cannot be empty"):
            self.manager.create(record)
    
    def test_create_whitespace_employee_id(self):
        """FAULT4: Employee with whitespace-only ID"""
        record = EmployeeRecord("   ", "Test User", 25000, 60, 0.1)
        with pytest.raises(ValueError, match="ID cannot be empty"):
            self.manager.create(record)
    
    def test_create_none_employee_id(self):
        """FAULT5: Employee with None ID"""
        record = EmployeeRecord(None, "Test User", 25000, 60, 0.1)
        with pytest.raises(ValueError, match="ID cannot be empty"):
            self.manager.create(record)


class TestEmployeeRecordManagerFind:
    """Test suite for find operation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.manager = EmployeeRecordManager()
        self.record1 = EmployeeRecord("E101", "John", 50000, 85, 0.2)
        self.record2 = EmployeeRecord("E102", "Jane", 60000, 90, 0.25)
        self.manager.create(self.record1)
        self.manager.create(self.record2)
    
    # EQUIVALENCE PARTITIONING - Valid search
    def test_find_existing_employee(self):
        """EP3: Find existing employee by ID"""
        found = self.manager.find_by_id("E101")
        assert found is not None
        assert found.employee_id == "E101"
        assert found.name == "John"
    
    def test_find_non_existing_employee(self):
        """EP4: Search for non-existing employee"""
        found = self.manager.find_by_id("E999")
        assert found is None
    
    # BOUNDARY VALUE ANALYSIS
    def test_find_with_empty_id(self):
        """BVA3: Search with empty string"""
        found = self.manager.find_by_id("")
        assert found is None
    
    def test_find_with_whitespace_id(self):
        """BVA4: Search with whitespace-only ID"""
        found = self.manager.find_by_id("   ")
        assert found is None
    
    # FAULT INJECTION
    def test_find_with_none_id(self):
        """FAULT6: Search with None ID"""
        found = self.manager.find_by_id(None)
        assert found is None


class TestEmployeeRecordManagerUpdate:
    """Test suite for update operation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.manager = EmployeeRecordManager()
        self.record = EmployeeRecord("E201", "Alice", 55000, 75, 0.22)
        self.manager.create(self.record)
    
    # EQUIVALENCE PARTITIONING - Valid update
    def test_update_existing_employee(self):
        """EP5: Update existing employee record"""
        updated_record = EmployeeRecord("E201", "Alice Smith", 60000, 80, 0.25)
        assert self.manager.update(updated_record) is True
        
        found = self.manager.find_by_id("E201")
        assert found.name == "Alice Smith"
        assert found.base_salary == 60000
        assert found.performance_score == 80
    
    def test_update_non_existing_employee(self):
        """EP6: Update non-existing employee"""
        new_record = EmployeeRecord("E999", "Ghost", 40000, 70, 0.2)
        assert self.manager.update(new_record) is False
    
    # FAULT INJECTION
    def test_update_none_record(self):
        """FAULT7: Update with None record"""
        with pytest.raises(ValueError, match="record is None"):
            self.manager.update(None)
    
    def test_update_empty_id(self):
        """FAULT8: Update with empty employee ID"""
        record = EmployeeRecord("", "Test", 25000, 60, 0.1)
        with pytest.raises(ValueError, match="ID cannot be empty"):
            self.manager.update(record)


class TestEmployeeRecordManagerDelete:
    """Test suite for delete operation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.manager = EmployeeRecordManager()
        self.record = EmployeeRecord("E301", "Bob", 45000, 65, 0.18)
        self.manager.create(self.record)
    
    # EQUIVALENCE PARTITIONING
    def test_delete_existing_employee(self):
        """EP7: Delete existing employee"""
        assert self.manager.delete("E301") is True
        assert self.manager.find_by_id("E301") is None
        assert self.manager.count() == 0
    
    def test_delete_non_existing_employee(self):
        """EP8: Delete non-existing employee"""
        assert self.manager.delete("E999") is False
    
    # BOUNDARY VALUE ANALYSIS
    def test_delete_empty_id(self):
        """BVA5: Delete with empty ID"""
        assert self.manager.delete("") is False
    
    def test_delete_none_id(self):
        """BVA6: Delete with None ID"""
        assert self.manager.delete(None) is False


class TestEmployeeRecordManagerConcurrency:
    """Test suite for thread safety"""
    
    def test_concurrent_create_operations(self):
        """CONCURRENCY1: Multiple threads creating records simultaneously"""
        manager = EmployeeRecordManager()
        results = []
        
        def create_employee(emp_id):
            record = EmployeeRecord(emp_id, f"Employee{emp_id}", 50000, 75, 0.2)
            results.append(manager.create(record))
        
        threads = []
        for i in range(10):
            thread = threading.Thread(target=create_employee, args=(f"E{i}",))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        assert all(results)  # All should succeed (different IDs)
        assert manager.count() == 10
    
    def test_concurrent_duplicate_create(self):
        """CONCURRENCY2: Multiple threads attempting to create same ID"""
        manager = EmployeeRecordManager()
        results = []
        
        def create_duplicate():
            record = EmployeeRecord("E500", "Duplicate", 50000, 75, 0.2)
            result = manager.create(record)
            results.append(result)
        
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=create_duplicate)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Only one should succeed
        assert sum(results) == 1
        assert manager.count() == 1


class TestEmployeeRecordManagerIntegrated:
    """Integrated test scenarios for complex workflows"""
    
    def test_complete_employee_lifecycle(self):
        """INTEGRATED1: Create, find, update, delete lifecycle"""
        manager = EmployeeRecordManager()
        
        # Create
        record = EmployeeRecord("E401", "Charlie", 52000, 88, 0.23)
        assert manager.create(record) is True
        
        # Find
        found = manager.find_by_id("E401")
        assert found is not None
        assert found.name == "Charlie"
        
        # Update
        updated = EmployeeRecord("E401", "Charlie Brown", 55000, 90, 0.24)
        assert manager.update(updated) is True
        
        # Verify update
        found = manager.find_by_id("E401")
        assert found.name == "Charlie Brown"
        assert found.base_salary == 55000
        
        # Delete
        assert manager.delete("E401") is True
        assert manager.find_by_id("E401") is None
    
    def test_bulk_operations(self):
        """INTEGRATED2: Bulk create and retrieve operations"""
        manager = EmployeeRecordManager()
        
        # Create multiple employees
        for i in range(50):
            record = EmployeeRecord(f"E{i:03d}", f"Employee{i}", 40000 + i*1000, 70 + (i % 30), 0.15 + (i % 10) * 0.01)
            assert manager.create(record) is True
        
        assert manager.count() == 50
        
        # Retrieve all
        all_records = manager.get_all()
        assert len(all_records) == 50
        
        # Verify specific records
        assert manager.find_by_id("E025") is not None
        assert manager.find_by_id("E049") is not None

