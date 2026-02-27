"""
Tools Package
Custom tools and MCP integrations
"""
from tools.tool_registry import register_tool, get_tool, list_tools
from tools.microsoft_learn_mcp import MicrosoftLearnTool

__all__ = [
    'register_tool',
    'get_tool',
    'list_tools',
    'MicrosoftLearnTool'
]
