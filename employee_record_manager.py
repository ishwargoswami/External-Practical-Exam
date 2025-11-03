"""
Employee Record Manager Module
Handles CRUD operations for employee records
"""

import threading
from typing import Optional, Dict
from employee_record import EmployeeRecord


class EmployeeRecordManager:
    """
    Manages employee records with thread-safe operations
    Handles creation, retrieval, update, and deletion of employee records
    """
    
    def __init__(self):
        """Initialize the record manager with an empty store and thread lock"""
        self._store: Dict[str, EmployeeRecord] = {}
        self._lock = threading.Lock()
    
    def create(self, record: EmployeeRecord) -> bool:
        """
        Create a new employee record
        
        Args:
            record: EmployeeRecord object to create
            
        Returns:
            bool: True if created successfully, False if duplicate ID exists
            
        Raises:
            ValueError: If record is None or employee_id is invalid
        """
        if record is None:
            raise ValueError("Invalid employee record: record is None")
        
        if record.employee_id is None or not record.employee_id.strip():
            raise ValueError("Invalid employee record or id: ID cannot be empty")
        
        with self._lock:
            if record.employee_id in self._store:
                return False
            self._store[record.employee_id] = record
            return True
    
    def find_by_id(self, employee_id: str) -> Optional[EmployeeRecord]:
        """
        Find an employee record by ID
        
        Args:
            employee_id: Employee ID to search for
            
        Returns:
            Optional[EmployeeRecord]: Employee record if found, None otherwise
        """
        if employee_id is None or not employee_id.strip():
            return None
        
        return self._store.get(employee_id)
    
    def update(self, record: EmployeeRecord) -> bool:
        """
        Update an existing employee record
        
        Args:
            record: Updated EmployeeRecord object
            
        Returns:
            bool: True if updated successfully, False if record not found
            
        Raises:
            ValueError: If record is None or employee_id is invalid
        """
        if record is None:
            raise ValueError("Invalid employee record: record is None")
        
        if record.employee_id is None or not record.employee_id.strip():
            raise ValueError("Invalid employee record or id: ID cannot be empty")
        
        with self._lock:
            if record.employee_id not in self._store:
                return False
            self._store[record.employee_id] = record
            return True
    
    def delete(self, employee_id: str) -> bool:
        """
        Delete an employee record by ID
        
        Args:
            employee_id: ID of employee to delete
            
        Returns:
            bool: True if deleted successfully, False if not found
        """
        with self._lock:
            if employee_id in self._store:
                del self._store[employee_id]
                return True
            return False
    
    def get_all(self) -> Dict[str, EmployeeRecord]:
        """
        Get all employee records
        
        Returns:
            Dict[str, EmployeeRecord]: Immutable copy of all records
        """
        return self._store.copy()
    
    def count(self) -> int:
        """
        Get the count of employee records
        
        Returns:
            int: Number of records in the store
        """
        return len(self._store)
    
    def clear(self) -> None:
        """Clear all employee records (for testing purposes)"""
        with self._lock:
            self._store.clear()

