"""
Employee Record Data Class
Contains employee information for the EMS system
"""

class EmployeeRecord:
    """
    Represents an employee record with all necessary attributes
    """
    
    def __init__(self, employee_id, name, base_salary, performance_score, tax_rate, department=None):
        """
        Initialize an Employee Record
        
        Args:
            employee_id (str): Unique employee identifier
            name (str): Employee name
            base_salary (float): Base monthly salary
            performance_score (int): Performance score (0-100)
            tax_rate (float): Tax rate (0.0-1.0)
            department (str): Department name (optional)
        """
        self._employee_id = employee_id
        self._name = name
        self._base_salary = base_salary
        self._performance_score = performance_score
        self._tax_rate = tax_rate
        self._department = department
    
    @property
    def employee_id(self):
        return self._employee_id
    
    @property
    def name(self):
        return self._name
    
    @name.setter
    def name(self, value):
        self._name = value
    
    @property
    def base_salary(self):
        return self._base_salary
    
    @base_salary.setter
    def base_salary(self, value):
        self._base_salary = value
    
    @property
    def performance_score(self):
        return self._performance_score
    
    @performance_score.setter
    def performance_score(self, value):
        self._performance_score = value
    
    @property
    def tax_rate(self):
        return self._tax_rate
    
    @tax_rate.setter
    def tax_rate(self, value):
        self._tax_rate = value
    
    @property
    def department(self):
        return self._department
    
    @department.setter
    def department(self, value):
        self._department = value
    
    def __repr__(self):
        return (f"EmployeeRecord(id={self._employee_id}, name={self._name}, "
                f"salary={self._base_salary}, score={self._performance_score})")
    
    def __eq__(self, other):
        if not isinstance(other, EmployeeRecord):
            return False
        return self._employee_id == other._employee_id
    
    def __hash__(self):
        return hash(self._employee_id)

