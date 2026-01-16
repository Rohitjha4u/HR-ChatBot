import json
# from json import tool
import os
from typing import Optional, Dict, Any
# from google.genai import types
# from google.genai.types import FunctionDeclaration, Tool, Schema
from langchain_core.tools import tool

_DATA = None

CURRENT_LOGGED_IN_MANAGER = "M-001"

def _load_data():
    global _DATA
    if _DATA is None:
        path = os.path.join(os.path.dirname(__file__), 'employeeData.json')
        with open(path, 'r', encoding='utf-8') as f:
            _DATA = json.load(f)
    return _DATA


def is_direct_report(employee_id):
    """Checks if an employee reports directly to a given manager."""
    manager_info = _load_data().get(CURRENT_LOGGED_IN_MANAGER, {})
    return employee_id in manager_info.get("direct_reports", [])


# --- Tool Functions with Authorization ---
# This @tool decorator automatically creates the schema for the LLM in langchain.
@tool
def getRemainingLeaves(employee_id: str) -> int:
    """Returns the number of remaining leaves for the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("remaining_leave", 0)

@tool
def getEmployeePerformance(employee_id: str) -> int:
    """Returns the performance review of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("performance_review_score", 0)

@tool
def getEmployeePerformanceSummary(employee_id: str) -> str:
    """Returns a summary of the performance review of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("performance_summary", "")

@tool
def getEmployeeLogs(employee_id: str) -> Dict[str, Any]:
    """Returns the logs of the given employee."""
    data = _load_data()
    if not is_direct_report(employee_id):
        raise ValueError("Authorization failed. You can only view data for your direct reports.")
    employee_info = data.get(employee_id, {})
    return employee_info.get("logs", {})    

#Google Gemini Implementation

# Schema for remaining leaves of employee
# get_remaining_leaves_schema = types.FunctionDeclaration(
#     name="getRemainingLeaves",
#     description="Gets the remaining leave days for a given employee ID. Can only be used for direct reports.",
#     parameters=types.Schema(
#         type=types.Type.OBJECT,
#         properties={
#             "employee_id": types.Schema(
#                 type=types.Type.STRING,
#                 description="The unique ID of the employee (e.g., 'E-001')."
#             )
#         },
#         required=["employee_id"]
#     )
# )

# Schema for getEmployeePerformance
# get_employee_performance_schema = types.FunctionDeclaration(
#     name="getEmployeePerformance",
#     description="Gets the performance review score for a given employee ID. Can only be used for direct reports.",
#     parameters=types.Schema(
#         type=types.Type.OBJECT,
#         properties={
#             "employee_id": types.Schema(
#                 type=types.Type.STRING,
#                 description="The unique ID of the employee (e.g., 'E-001')."
#             )
#         },
#         required=["employee_id"]
#     )
# )

# # Schema for getEmployeePerformanceSummary
# get_employee_performance_summary_schema = types.FunctionDeclaration(
#     name="getEmployeePerformanceSummary",
#     description="Gets the performance review summary for a given employee ID. Can only be used for direct reports.",
#     parameters=types.Schema(
#         type=types.Type.OBJECT,
#         properties={
#             "employee_id": types.Schema(
#                 type=types.Type.STRING,
#                 description="The unique ID of the employee (e.g., 'E-001')."
#             )
#         },
#         required=["employee_id"]
#     )
# )


# # Schema for getEmployeeLogs
# get_employee_logs_schema = types.FunctionDeclaration(
#     name="getEmployeeLogs",
#     description="Gets the logs for a given employee ID. Can only be used for direct reports.",
#     parameters=types.Schema(
#         type=types.Type.OBJECT,
#         properties={
#             "employee_id": types.Schema(
#                 type=types.Type.STRING,
#                 description="The unique ID of the employee (e.g., 'E-001')."
#             )
#         },
#         required=["employee_id"]
#     )
# )

# # Tool list containing all function declarations
# available_functions = {
#     "getRemainingLeaves": getRemainingLeaves,
#     "getEmployeePerformance": getEmployeePerformance,
#     "getEmployeePerformanceSummary": getEmployeePerformanceSummary,
#     "getEmployeeLogs": getEmployeeLogs
# }

# # The API Configuration (Used by Gemini Client)
# tools_definitions = Tool(
#     function_declarations=[
#         get_remaining_leaves_schema,
#         get_employee_performance_schema,
#         get_employee_performance_summary_schema,
#         get_employee_logs_schema
#     ]
# )

# # Example usage:
# # print(getRemainingLeaves(employee_id="E-001", manager_id="M-001"))


#Ollama direct Implementation

# --- OLLAMA TOOL DEFINITIONS (JSON SCHEMA) ---
get_remaining_leaves_schema = {
    "type": "function",
    "function": {
        "name": "getRemainingLeaves",
        "description": "Gets the remaining leave days for a given employee ID. Can only be used for direct reports.",
        "parameters": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The unique ID of the employee (e.g., 'E-001')."
                }
            },
            "required": ["employee_id"],
        },
    },
}

get_employee_performance_schema = {
    "type": "function",
    "function": {
        "name": "getEmployeePerformance",
        "description": "Gets the performance review score for a given employee ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The unique ID of the employee (e.g., 'E-001')."
                }
            },
            "required": ["employee_id"],
        },
    },
}

get_employee_performance_summary_schema = {
    "type": "function",
    "function": {
        "name": "getEmployeePerformanceSummary",
        "description": "Gets the textual performance summary for a given employee ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The unique ID of the employee (e.g., 'E-001')."
                }
            },
            "required": ["employee_id"],
        },
    },
}

get_employee_logs_schema = {
    "type": "function",
    "function": {
        "name": "getEmployeeLogs",
        "description": "Gets the system logs for a given employee ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The unique ID of the employee (e.g., 'E-001')."
                }
            },
            "required": ["employee_id"],
        },
    },
}

# --- EXPORTS ---

# Map of string names to actual Python functions (for execution)
available_functions = {
    "getRemainingLeaves": getRemainingLeaves,
    "getEmployeePerformance": getEmployeePerformance,
    "getEmployeePerformanceSummary": getEmployeePerformanceSummary,
    "getEmployeeLogs": getEmployeeLogs
}

# List of tool definitions (for sending to Ollama)
tools_definitions = [
    get_remaining_leaves_schema,
    get_employee_performance_schema,
    get_employee_performance_summary_schema,
    get_employee_logs_schema
]


# LangChain just needs the list of functions other details are handled by the @tool decorator
langchain_tools = [getRemainingLeaves, getEmployeePerformance, getEmployeeLogs]