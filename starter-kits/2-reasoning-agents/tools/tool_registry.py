"""
Tool Registry for Multi-Agent System
Manages tool registration and retrieval
"""
from typing import Dict, Any, Optional
from loguru import logger


class ToolRegistry:
    """Central registry for all tools"""
    
    def __init__(self):
        """Initialize empty registry"""
        self._tools: Dict[str, Any] = {}
    
    def register(self, tool: Any) -> None:
        """
        Register a tool
        
        Args:
            tool: Tool instance with 'name' attribute
        """
        if not hasattr(tool, 'name'):
            raise ValueError("Tool must have a 'name' attribute")
        
        tool_name = tool.name
        if tool_name in self._tools:
            logger.warning(f"Tool '{tool_name}' already registered, overwriting")
        
        self._tools[tool_name] = tool
        logger.info(f"Registered tool: {tool_name}")
    
    def get(self, tool_name: str) -> Optional[Any]:
        """
        Get tool by name
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool instance or None if not found
        """
        return self._tools.get(tool_name)
    
    def list_tools(self) -> list:
        """
        List all registered tools
        
        Returns:
            List of tool names
        """
        return list(self._tools.keys())
    
    def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """
        Get tool schema for Foundry Agent Service
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool schema or None
        """
        tool = self.get(tool_name)
        if tool and hasattr(tool, 'get_schema'):
            return tool.get_schema()
        return None


# Global registry instance
_registry = ToolRegistry()


def register_tool(tool: Any) -> None:
    """
    Register a tool in the global registry
    
    Args:
        tool: Tool instance
    """
    _registry.register(tool)


def get_tool(tool_name: str) -> Optional[Any]:
    """
    Get a tool from the global registry
    
    Args:
        tool_name: Name of the tool
        
    Returns:
        Tool instance or None
    """
    return _registry.get(tool_name)


def list_tools() -> list:
    """
    List all registered tools
    
    Returns:
        List of tool names
    """
    return _registry.list_tools()


# Auto-register built-in tools
def register_builtin_tools():
    """Register all built-in tools"""
    try:
        from tools.microsoft_learn_mcp import MicrosoftLearnTool
        register_tool(MicrosoftLearnTool())
        logger.info("Built-in tools registered")
    except Exception as e:
        logger.error(f"Failed to register built-in tools: {e}")


# Initialize on import
register_builtin_tools()
