import json
import os
from typing import Optional, Dict, Any
from google.genai import types
from google.genai.types import FunctionDeclaration, Tool, Schema

_DATA = None

def _load_data():
    global _DATA
    if _DATA is None:
        path = os.path.join(os.path.dirname(__file__), 'employeeData.json')
        with open(path, 'r', encoding='utf-8') as f:
            _DATA = json.load(f)
    return _DATA


def is_direct_report(employee_id, manager_id):
    """Checks if an employee reports directly to a given manager."""
    manager_info = _load_data().get(manager_id, {})
    return employee_id in manager_info.get("direct_reports", [])


# --- Tool Functions with Authorization ---
def getRemainingLeaves(employee_id: str, manager_id: str) -> int:
    """Returns the number of remaining leaves for the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id, manager_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("remaining_leave", 0)


def getEmployeePerformance(employee_id: str, manager_id: str) -> int:
    """Returns the performance review of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id, manager_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("performance_review_score", 0)


def getEmployeePerformanceSummary(employee_id: str, manager_id: str) -> str:
    """Returns a summary of the performance review of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id, manager_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("performance_summary", "")


def getEmployeeLogs(employee_id: str, manager_id: str) -> Dict[str, Any]:
    """Returns the logs of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id, manager_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("logs", {})    


# Mapping of tool names to functions
available_tools = {
    "getRemainingLeaves": getRemainingLeaves,
    "getEmployeePerformance": getEmployeePerformance,
    "getEmployeePerformanceSummary": getEmployeePerformanceSummary,
    "getEmployeeLogs": getEmployeeLogs
}

#Schema declaration for the tools

# Schema for remaining leaves of employee
get_remaining_leaves_schema = types.FunctionDeclaration(
    name="getRemainingLeaves",
    description="Gets the remaining leave days for a given employee ID. Can only be used for direct reports.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "employee_id": types.Schema(
                type=types.Type.STRING,
                description="The unique ID of the employee (e.g., 'E-001')."
            )
        },
        required=["employee_id"]
    )
)

# Schema for getEmployeePerformance
get_employee_performance_schema = types.FunctionDeclaration(
    name="getEmployeePerformance",
    description="Gets the performance review score for a given employee ID. Can only be used for direct reports.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "employee_id": types.Schema(
                type=types.Type.STRING,
                description="The unique ID of the employee (e.g., 'E-001')."
            )
        },
        required=["employee_id"]
    )
)

# Schema for getEmployeePerformanceSummary
get_employee_performance_summary_schema = types.FunctionDeclaration(
    name="getEmployeePerformanceSummary",
    description="Gets the performance review summary for a given employee ID. Can only be used for direct reports.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "employee_id": types.Schema(
                type=types.Type.STRING,
                description="The unique ID of the employee (e.g., 'E-001')."
            )
        },
        required=["employee_id"]
    )
)


# Schema for getEmployeeLogs
get_employee_logs_schema = types.FunctionDeclaration(
    name="getEmployeeLogs",
    description="Gets the logs for a given employee ID. Can only be used for direct reports.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "employee_id": types.Schema(
                type=types.Type.STRING,
                description="The unique ID of the employee (e.g., 'E-001')."
            )
        },
        required=["employee_id"]
    )
)

# Tool list containing all function declarations
toolsList = Tool(
    function_declarations=[
        get_remaining_leaves_schema,
        get_employee_performance_schema,
        get_employee_performance_summary_schema,
        get_employee_logs_schema
    ]
)

# Example usage:
# print(getRemainingLeaves(employee_id="E-001", manager_id="M-001"))