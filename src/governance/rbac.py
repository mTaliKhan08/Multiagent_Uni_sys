import yaml
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class RBACManager:
    """Role-Based Access Control manager for the MAS."""
    def __init__(self, config_path: str = "configs/rbac_permissions.yaml"):
        self.config_path = config_path
        self.permissions: Dict[str, Any] = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load RBAC config: {e}")
            return {"agents": {}}

    def apply_to_registry(self, tool_registry):
        """Applies the RBAC configuration to the global ToolRegistry."""
        agents_config = self.permissions.get("agents", {})
        
        # Build a mapping of tool_name -> list of allowed agents
        tool_access_map = {}
        
        for agent_name, config in agents_config.items():
            allowed_tools = config.get("allowed_tools", [])
            for tool in allowed_tools:
                if tool not in tool_access_map:
                    tool_access_map[tool] = []
                tool_access_map[tool].append(agent_name)
                
        # Update registry permissions directly
        for tool_name, allowed_agents in tool_access_map.items():
            tool_registry._permissions[tool_name] = allowed_agents
            logger.info(f"RBAC updated registry: Tool '{tool_name}' accessible by {allowed_agents}")

    def can_escalate(self, agent_name: str) -> bool:
        """Checks if the given agent has permission to escalate cases."""
        agents_config = self.permissions.get("agents", {})
        agent_config = agents_config.get(agent_name, {})
        return agent_config.get("can_escalate", False)

rbac_manager = RBACManager()
