# Custom Tools and MCP Servers

This directory contains custom tool implementations and Model Context Protocol (MCP) server integrations.

## Overview

Microsoft Foundry supports 1,400+ tools via:
- **Foundry Tool Catalog**: Public and private tool catalogs
- **MCP (Model Context Protocol)**: Standard protocol for tool integration
- **Custom Tools**: Your own tool implementations

## Files

- `microsoft_learn_mcp.py` - Microsoft Learn API integration
- `email_tool.py` - Email sending tool for engagement agent
- `tool_registry.py` - Tool registration and management

## Microsoft Learn MCP

The Microsoft Learn MCP server provides access to:
- Learning paths
- Modules and units
- Certifications
- Documentation

### Usage

```python
from tools.microsoft_learn_mcp import MicrosoftLearnTool

tool = MicrosoftLearnTool()

# Search learning paths
paths = await tool.search_learning_paths(query="Azure AI")

# Get certification details
cert = await tool.get_certification(code="AZ-900")
```

## Creating Custom Tools

### 1. Define Tool Schema

```python
from pydantic import BaseModel

class MyToolInput(BaseModel):
    query: str
    max_results: int = 10

class MyToolOutput(BaseModel):
    results: list
    count: int
```

### 2. Implement Tool Class

```python
from typing import Dict, Any

class MyCustomTool:
    def __init__(self):
        self.name = "my_custom_tool"
        self.description = "What this tool does"
    
    async def execute(self, input_data: MyToolInput) -> MyToolOutput:
        # Tool logic here
        return MyToolOutput(results=[], count=0)
```

### 3. Register Tool

```python
from tools.tool_registry import register_tool

register_tool(MyCustomTool())
```

### 4. Use in Agent

```python
from agents.base_agent import BaseAgent

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="MyAgent",
            instructions="...",
            tools=["my_custom_tool"]  # Reference by name
        )
```

## MCP Integration

### What is MCP?

Model Context Protocol (MCP) is a standard for connecting AI models to external tools and data sources.

### MCP Server Examples

1. **Microsoft Learn MCP**
   - Server: `https://github.com/microsoftdocs/mcp`
   - Provides: Learning content, certifications

2. **Custom MCP Server**
   - Define your own MCP server
   - Expose custom APIs to agents

### Connecting to MCP

```python
from tools.mcp_client import MCPClient

client = MCPClient(server_url="https://your-mcp-server.com")

# List available tools
tools = await client.list_tools()

# Call a tool
result = await client.call_tool("tool_name", params={...})
```

## Tool Best Practices

### ✅ Do

- Validate all inputs
- Handle errors gracefully
- Return structured outputs
- Document tool capabilities
- Test thoroughly
- Add rate limiting

### ❌ Don't

- Expose sensitive data
- Allow arbitrary code execution
- Skip input validation
- Return unstructured data
- Ignore timeout limits

## Tool Catalog

### Built-in Tools

Foundry provides these built-in tools:
- Code Interpreter
- Function Calling
- File Search
- Web Search

### Custom Tools in This Project

1. **Microsoft Learn Search**
   - Search learning paths
   - Get certification info
   - Find modules

2. **Email Notification**
   - Send study reminders
   - Delivery confirmations
   - Engagement tracking

3. **Assessment Generator**
   - Generate questions
   - Scoring logic
   - Feedback generation

## Testing Tools

```python
from tools.tool_registry import get_tool

# Get tool instance
tool = get_tool("microsoft_learn_mcp")

# Test with sample input
result = await tool.execute(input_data={
    "query": "Azure fundamentals",
    "max_results": 5
})

print(result)
```

## References

- [Foundry Tool Catalog](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/tool-catalog)
- [Tool Best Practices](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/tool-best-practice)
- [Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [MCP Protocol Spec](https://modelcontextprotocol.io/)
