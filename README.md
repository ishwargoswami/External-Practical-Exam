# Employee Management System (EMS) - Testing Project

**Course:** Software Testing - External Practical Exam  
**Student ID:** 22DIT016  
**Date:** November 3, 2025

---

## 📋 Project Overview

This project implements a comprehensive **Employee Management System (EMS)** with complete unit and integration testing. The system manages employee records, payroll computation, performance evaluation, and ensures data consistency and fault tolerance.

### Key Features

- ✅ Employee record management (CRUD operations)
- ✅ Payroll processing with performance-based bonuses
- ✅ Tax calculation and net salary computation
- ✅ Attendance-based bonus adjustments
- ✅ Thread-safe concurrent operations
- ✅ Comprehensive test suite (70+ test cases)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────┐
│     PayrollProcessor                │
│  (Business Logic Layer)             │
│  - Gross salary calculation         │
│  - Performance bonus computation    │
│  - Tax deduction                    │
│  - Net salary calculation           │
└──────────┬──────────────────────────┘
           │
           ├──────────────┬─────────────────┐
           │              │                 │
           ▼              ▼                 ▼
┌──────────────────┐  ┌──────────────┐  ┌──────────────┐
│EmployeeRecord    │  │EmployeeRecord│  │ Attendance   │
│    Manager       │  │  (Data Model)│  │  Service     │
│ (Data Layer)     │  │              │  │  (External)  │
│ - Create         │  │ - ID         │  │ - Attendance │
│ - Read           │  │ - Name       │  │   percentage │
│ - Update         │  │ - Salary     │  │              │
│ - Delete         │  │ - Performance│  │              │
└──────────────────┘  └──────────────┘  └──────────────┘
```

---

## 📁 Project Structure

```
Employee Management System/
│
├── employee_record.py                 # Employee data model
├── employee_record_manager.py         # Record management module
├── payroll_processor.py               # Payroll calculation module
├── attendance_service.py              # Attendance service interface & mock
│
├── test_unit_employee_record_manager.py   # Unit tests for record manager
├── test_unit_payroll_processor.py         # Unit tests for payroll processor
├── test_integration.py                    # Integration tests (5 scenarios)
│
├── conftest.py                        # PyTest configuration & fixtures
├── run_tests.py                       # Test execution script
├── requirements.txt                   # Python dependencies
│
├── TEST_SUMMARY_REPORT.md            # Comprehensive test analysis report
├── README.md                         # This file
│
└── (Generated after test execution)
    ├── htmlcov/                      # HTML coverage report
    ├── test_report.html              # HTML test results
    └── coverage.xml                  # XML coverage data
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
```bash
cd "D:\sem7\Software tessting\External Practical Exam"
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

Required packages:
- `pytest==7.4.3` - Testing framework
- `pytest-cov==4.1.0` - Coverage plugin
- `pytest-html==4.1.1` - HTML report generation
- `coverage==7.3.2` - Coverage measurement

### Running Tests

#### Option 1: Run All Tests with Coverage (Recommended)
```bash
python run_tests.py
```

This will:
- Execute all unit tests
- Execute all integration tests
- Generate coverage reports (HTML, terminal, XML)
- Create HTML test report
- Display summary

#### Option 2: Run Specific Test Files
```bash
# Unit tests for Employee Record Manager
pytest test_unit_employee_record_manager.py -v

# Unit tests for Payroll Processor
pytest test_unit_payroll_processor.py -v

# Integration tests
pytest test_integration.py -v
```

#### Option 3: Run with Coverage
```bash
pytest --cov=. --cov-report=html --cov-report=term -v
```

#### Option 4: Run Specific Test Class or Method
```bash
# Run specific test class
pytest test_unit_payroll_processor.py::TestPayrollProcessorPerformanceBonus -v

# Run specific test method
pytest test_unit_payroll_processor.py::TestPayrollProcessorPerformanceBonus::test_bonus_high_performance_high_attendance -v
```

### Viewing Reports

After running tests:

1. **Coverage Report (HTML):**
   - Open `htmlcov/index.html` in a web browser
   - Interactive line-by-line coverage visualization

2. **Test Report (HTML):**
   - Open `test_report.html` in a web browser
   - Detailed test results with pass/fail status

3. **Terminal Output:**
   - Immediate feedback during test execution
   - Coverage summary displayed

---

## 🧪 Testing Methodology

### Q1: Unit Testing (20 Marks)

#### Testing Techniques Applied

1. **Equivalence Partitioning:**
   - Valid inputs (normal operations)
   - Invalid inputs (error cases)
   - Boundary cases
   - 19 distinct equivalence classes identified

2. **Boundary Value Analysis:**
   - Employee ID boundaries (empty, single char, 100 chars)
   - Performance score boundaries (0, 100)
   - Attendance threshold (75%)
   - Tax rate boundaries (0%, 100%)
   - Salary ranges (0 to 1,000,000)

3. **Fault Injection:**
   - Duplicate employee IDs
   - None/empty/whitespace values
   - Negative salaries
   - Invalid performance scores (-10, 150)
   - Invalid tax rates (-0.1, 1.5)
   - Missing attendance data

4. **Mock Objects:**
   - `MockAttendanceService` - Simulates unavailable HR database
   - Mock `PerformanceEvaluator` - External performance service
   - Mock `TaxService` - External tax service

#### Test Metrics

| Module | Test Cases | Coverage | Faults Detected |
|--------|-----------|----------|-----------------|
| EmployeeRecordManager | 25+ | >95% | 8/8 (100%) |
| PayrollProcessor | 30+ | >95% | 9/9 (100%) |
| Integration Tests | 25+ | >90% | 2/2 (100%) |
| **Total** | **70+** | **>90%** | **19/19 (100%)** |

### Q2: Integration Testing (25 Marks)

#### Integration Strategy: Bottom-Up Incremental

**Rationale:**
- Lower-level modules (EmployeeRecord, EmployeeRecordManager) tested first
- No stubs required for lower modules
- Progressive integration with validation at each level
- Real implementations used wherever possible

**Integration Levels:**
1. **Level 1:** EmployeeRecord (data class)
2. **Level 2:** EmployeeRecord + EmployeeRecordManager
3. **Level 3:** MockAttendanceService (external dependency simulation)
4. **Level 4:** Complete system integration
5. **Level 5:** End-to-end workflows

#### Five Complex Integration Scenarios

| Scenario | Test Cases | Description | Status |
|----------|-----------|-------------|--------|
| **1. Data Synchronization** | INT1-INT3 | Employee record updates sync with payroll | ✅ PASSED |
| **2. Concurrency Handling** | INT4-INT6 | Multiple employees processed simultaneously | ✅ PASSED |
| **3. Inconsistent Data** | INT7-INT11 | Null/anomalous data handling | ✅ PASSED |
| **4. Boundary Value Testing** | INT12-INT15 | Cross-module boundary conditions | ✅ PASSED |
| **5. Asynchronous Processing** | INT16-INT20 | Report generation delays, mocking | ✅ PASSED |

#### Defects Found & Fixed

1. **DEFECT-001:** Missing tax rate validation at processor level
   - **Severity:** Medium
   - **Fix:** Added redundant validation in PayrollProcessor
   - **Impact:** Enhanced financial calculation safety

2. **DEFECT-002:** Floating-point rounding inconsistency
   - **Severity:** Low
   - **Fix:** Applied consistent 2-decimal rounding
   - **Impact:** Accurate financial calculations to cent precision

### Q3: Test Summary Report (5 Marks)

📄 See detailed analysis in: **[TEST_SUMMARY_REPORT.md](TEST_SUMMARY_REPORT.md)**

**Contents:**
- Integration strategy justification
- Major defects and root causes
- Fault detection ratio analysis
- Code coverage metrics
- Reliability assessment
- Reflective analysis

---

## 💡 Key Business Rules

### Payroll Calculation Logic

1. **Performance Bonus:**
   - Base bonus = Base Salary × (Performance Score / 100) × 0.10
   - Maximum bonus: 10% of base salary
   - **Attendance adjustment:** If attendance < 75%, bonus reduced by 50%

2. **Tax Calculation:**
   - Tax = Gross Salary × Tax Rate
   - Valid tax rate: 0.0 to 1.0 (0% to 100%)

3. **Salary Components:**
   - **Gross Salary** = Base Salary + Performance Bonus
   - **Net Salary** = Gross Salary - Tax

### Example Calculation

```
Employee: John Doe
Base Salary: $50,000
Performance Score: 80/100
Attendance: 85% (above 75% threshold)
Tax Rate: 20%

Calculation:
1. Performance Bonus = $50,000 × 0.80 × 0.10 = $4,000
2. Gross Salary = $50,000 + $4,000 = $54,000
3. Tax = $54,000 × 0.20 = $10,800
4. Net Salary = $54,000 - $10,800 = $43,200

Result: Net Salary = $43,200
```

---

## 🔧 Module Documentation

### EmployeeRecord

**Purpose:** Data model for employee information

**Attributes:**
- `employee_id` (str): Unique identifier
- `name` (str): Employee name
- `base_salary` (float): Monthly base salary
- `performance_score` (int): Performance rating (0-100)
- `tax_rate` (float): Tax rate (0.0-1.0)
- `department` (str, optional): Department name

### EmployeeRecordManager

**Purpose:** CRUD operations for employee records

**Methods:**
- `create(record)` → bool: Create new employee
- `find_by_id(employee_id)` → Optional[EmployeeRecord]: Retrieve employee
- `update(record)` → bool: Update existing employee
- `delete(employee_id)` → bool: Delete employee
- `get_all()` → Dict: Get all employees
- `count()` → int: Count employees

**Thread Safety:** All operations are thread-safe using locks

### PayrollProcessor

**Purpose:** Salary and tax calculations

**Methods:**
- `compute_gross_salary(record)` → float
- `compute_performance_bonus(record)` → float
- `compute_tax(record, gross_salary)` → float
- `compute_net_salary(record)` → float

**Dependencies:** Requires AttendanceService

### AttendanceService (Interface + Mock)

**Purpose:** Provide attendance data

**Methods:**
- `get_monthly_attendance_percentage(employee_id)` → float

**MockAttendanceService:** Test implementation with configurable data

---

## 📊 Test Coverage Goals

### Unit Test Coverage

- [x] All public methods tested
- [x] All exception paths validated
- [x] All boundary conditions covered
- [x] Concurrent operations verified
- [x] Mock integration validated

### Integration Test Coverage

- [x] Data synchronization across modules
- [x] Concurrency and thread safety
- [x] Error handling and recovery
- [x] Boundary value integration
- [x] Asynchronous processing
- [x] Mock/stub for external services

---

## 🎯 Learning Objectives Achieved

### Bloom's Taxonomy Levels

✅ **Analyze:** Isolated logic faults through systematic testing  
✅ **Evaluate:** Interpreted test metrics to justify test adequacy  
✅ **Create:** Designed complex integration scenarios and test frameworks

### Technical Skills Demonstrated

- PyTest framework proficiency
- Mock object implementation
- Thread-safe programming
- Test-driven development (TDD)
- Coverage analysis
- Defect tracking and resolution
- Technical documentation

---

## 🐛 Known Limitations

1. **In-Memory Storage:** Uses dictionary storage (not persistent)
2. **No Database:** Real database integration not implemented
3. **No Authentication:** Security/authorization not included
4. **Limited Performance Testing:** No stress tests for 1000+ employees
5. **No UI:** Command-line/programmatic interface only

---

## 🔜 Future Enhancements

1. **Database Integration:** PostgreSQL/MySQL backend
2. **REST API:** Flask/FastAPI endpoints
3. **Authentication:** JWT-based security
4. **UI Dashboard:** Web interface for HR operations
5. **Advanced Reporting:** PDF/Excel report generation
6. **Audit Logging:** Track all record changes
7. **Performance Optimization:** Caching, indexing
8. **Deployment:** Docker containerization, CI/CD pipeline

---

## 📚 References

### Testing Concepts

- **Equivalence Partitioning:** Dividing input data into valid and invalid partitions
- **Boundary Value Analysis:** Testing at boundaries of input domains
- **Integration Testing Strategies:** Top-down, bottom-up, sandwich approaches
- **Mock Objects:** Test doubles for isolating components
- **Code Coverage:** Measuring percentage of code executed by tests

### Tools & Frameworks

- **PyTest:** [https://docs.pytest.org/](https://docs.pytest.org/)
- **Coverage.py:** [https://coverage.readthedocs.io/](https://coverage.readthedocs.io/)
- **unittest.mock:** [https://docs.python.org/3/library/unittest.mock.html](https://docs.python.org/3/library/unittest.mock.html)

---

## 🤝 Contributing

This is an academic project for evaluation purposes. For questions or clarifications:

**Student:** 22DIT016  
**Course:** Software Testing - External Practical Exam  
**Institution:** [Your Institution Name]

---

## 📝 License

This project is submitted as part of academic coursework and is intended for educational purposes only.

---

## 🎓 Academic Integrity Statement

This work is original and completed independently as part of the Software Testing External Practical Exam. All code, tests, and documentation were developed specifically for this assignment.

**Submitted by:** 22DIT016  
**Date:** November 3, 2025

---

## ✨ Quick Start Example

```python
# Example usage of the EMS system

from employee_record import EmployeeRecord
from employee_record_manager import EmployeeRecordManager
from payroll_processor import PayrollProcessor
from attendance_service import MockAttendanceService

# Initialize system
record_manager = EmployeeRecordManager()
attendance_service = MockAttendanceService()
payroll_processor = PayrollProcessor(attendance_service)

# Create employee
employee = EmployeeRecord("E001", "John Doe", 50000, 80, 0.2)
record_manager.create(employee)

# Set attendance
attendance_service.set_attendance("E001", 85.0)

# Calculate payroll
retrieved = record_manager.find_by_id("E001")
net_salary = payroll_processor.compute_net_salary(retrieved)

print(f"Net Salary for {retrieved.name}: ${net_salary:,.2f}")
# Output: Net Salary for John Doe: $43,200.00
```

---

**Happy Testing! 🧪✨**

can you edit in my .doc file according to the given demostraction in the practical exam task like what to submited and it should be in detailed.can you edit in my .doc file according to the given demostraction in the practical exam task like what to submited and it should be in detailed.