"""
Attendance Service Interface
Provides attendance data for employees
"""

from abc import ABC, abstractmethod


class AttendanceService(ABC):
    """
    Abstract base class for attendance services
    """
    
    @abstractmethod
    def get_monthly_attendance_percentage(self, employee_id: str) -> float:
        """
        Get the monthly attendance percentage for an employee
        
        Args:
            employee_id: Employee ID
            
        Returns:
            float: Attendance percentage (0.0-100.0)
        """
        pass


class MockAttendanceService(AttendanceService):
    """
    Mock implementation of AttendanceService for testing
    """
    
    def __init__(self):
        self._attendance_data = {}
        self._default_attendance = 80.0
    
    def set_attendance(self, employee_id: str, percentage: float):
        """
        Set attendance percentage for a specific employee
        
        Args:
            employee_id: Employee ID
            percentage: Attendance percentage (0.0-100.0)
        """
        if percentage < 0 or percentage > 100:
            raise ValueError("Attendance percentage must be between 0 and 100")
        self._attendance_data[employee_id] = percentage
    
    def get_monthly_attendance_percentage(self, employee_id: str) -> float:
        """
        Get the monthly attendance percentage for an employee
        
        Args:
            employee_id: Employee ID
            
        Returns:
            float: Attendance percentage (0.0-100.0)
        """
        return self._attendance_data.get(employee_id, self._default_attendance)
    
    def set_default_attendance(self, percentage: float):
        """Set the default attendance percentage"""
        if percentage < 0 or percentage > 100:
            raise ValueError("Attendance percentage must be between 0 and 100")
        self._default_attendance = percentage
    
    def clear(self):
        """Clear all attendance data"""
        self._attendance_data.clear()

