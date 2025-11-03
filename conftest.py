"""
PyTest Configuration File
Provides fixtures and configuration for all test files
"""

import pytest
from employee_record_manager import EmployeeRecordManager
from payroll_processor import PayrollProcessor
from attendance_service import MockAttendanceService


@pytest.fixture
def clean_record_manager():
    """Provides a clean EmployeeRecordManager instance"""
    manager = EmployeeRecordManager()
    yield manager
    manager.clear()


@pytest.fixture
def mock_attendance():
    """Provides a MockAttendanceService instance"""
    service = MockAttendanceService()
    yield service
    service.clear()


@pytest.fixture
def payroll_processor(mock_attendance):
    """Provides a PayrollProcessor instance with mocked attendance"""
    return PayrollProcessor(mock_attendance)


@pytest.fixture
def integrated_system():
    """Provides a complete integrated system"""
    record_manager = EmployeeRecordManager()
    attendance_service = MockAttendanceService()
    payroll_processor = PayrollProcessor(attendance_service)
    
    yield {
        "record_manager": record_manager,
        "attendance_service": attendance_service,
        "payroll_processor": payroll_processor
    }
    
    record_manager.clear()
    attendance_service.clear()

