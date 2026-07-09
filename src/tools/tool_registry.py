import logging
from typing import Callable, Dict, List, Any

logger = logging.getLogger(__name__)

class ToolRegistry:
    """
    MCP-style permission gate.
    Validates agent has access before a tool call is executed.
    """
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._permissions: Dict[str, List[str]] = {}

    def register_tool(self, tool_name: str, tool_fn: Callable, allowed_agents: List[str]):
        """Registers a tool and the agents allowed to use it."""
        self._tools[tool_name] = tool_fn
        self._permissions[tool_name] = allowed_agents
        logger.info(f"Registered tool '{tool_name}' for agents: {allowed_agents}")

    def execute(self, agent_name: str, tool_name: str, **kwargs) -> Any:
        """Executes a tool if the agent has permission."""
        if tool_name not in self._tools:
            logger.error(f"Tool '{tool_name}' not found in registry.")
            raise ValueError(f"Tool '{tool_name}' not found.")

        allowed = self._permissions.get(tool_name, [])
        if agent_name not in allowed and "*" not in allowed:
            logger.error(f"Permission denied: Agent '{agent_name}' attempted to access '{tool_name}'")
            raise PermissionError(f"Agent '{agent_name}' is not authorized to use tool '{tool_name}'")

        logger.info(f"Executing tool '{tool_name}' for agent '{agent_name}'")
        try:
            return self._tools[tool_name](**kwargs)
        except Exception as e:
            logger.error(f"Error executing tool '{tool_name}': {e}")
            raise

registry = ToolRegistry()
