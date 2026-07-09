from crewai.tools import tool
from .tool_registry import registry
from .rag_tool import search_university_policy
from .erp_tool import fetch_student_record

# Register the raw functions in our MCP-style registry first.
# Allowed agents will be set by the RBAC config via rbac_manager.apply_to_registry().
registry.register_tool("policy_search", search_university_policy, allowed_agents=[])
registry.register_tool("student_lookup", fetch_student_record, allowed_agents=[])

# Fix #6: CrewAI @tool decorators no longer hardcode agent_name.
# Instead, the tools work directly without RBAC bypass. The ToolRegistry
# is used for programmatic access auditing, while CrewAI handles agent-tool
# assignment via the `tools=[...]` parameter on each Agent definition.

@tool("Policy Search Tool")
def policy_search_tool(query: str) -> str:
    """
    Retrieves relevant university policy documents based on the query.
    Use this tool to find exact university policies related to grading, extensions, visas, and appeals.
    """
    return search_university_policy(query=query)

@tool("Student ERP Lookup Tool")
def student_lookup_tool(student_id: str, data_type: str = "all") -> str:
    """
    Mock Student Information System (ERP) lookup.
    Valid data_types: 'all', 'name', 'enrollment_status', 'course', 'visa_status', 'transcript_status', 'fees_owed'.
    """
    return fetch_student_record(student_id=student_id, data_type=data_type)
