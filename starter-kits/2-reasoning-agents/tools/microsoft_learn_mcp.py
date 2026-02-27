"""
Microsoft Learn MCP Integration
Provides access to Microsoft Learn content via MCP
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from loguru import logger
import aiohttp


class LearningPathSearchInput(BaseModel):
    """Input for learning path search"""
    query: str = Field(description="Search query for learning paths")
    max_results: int = Field(default=5, ge=1, le=20)
    level: Optional[str] = Field(default=None, description="Difficulty level filter")


class LearningPathResult(BaseModel):
    """A single learning path result"""
    title: str
    url: str
    duration_hours: float
    level: str
    description: str
    modules_count: int


class MicrosoftLearnTool:
    """
    Tool for searching Microsoft Learn content
    
    Note: This is a mock implementation for demonstration.
    In production, integrate with actual Microsoft Learn MCP server:
    https://github.com/microsoftdocs/mcp
    """
    
    def __init__(self):
        """Initialize Microsoft Learn MCP client"""
        self.name = "microsoft_learn_search"
        self.description = "Search Microsoft Learn for learning paths and certifications"
        self.mcp_server_url = "https://learn.microsoft.com/api"  # Mock URL
    
    async def search_learning_paths(
        self,
        query: str,
        max_results: int = 5,
        level: Optional[str] = None
    ) -> List[LearningPathResult]:
        """
        Search for learning paths
        
        Args:
            query: Search query
            max_results: Maximum number of results
            level: Filter by difficulty level
            
        Returns:
            List of learning path results
        """
        logger.info(f"Searching Microsoft Learn: '{query}'")
        
        # Mock implementation
        # In production, call actual MS Learn MCP server
        
        mock_results = [
            LearningPathResult(
                title=f"Azure Fundamentals for {query}",
                url="https://learn.microsoft.com/training/paths/azure-fundamentals/",
                duration_hours=10.5,
                level="beginner",
                description=f"Learn the fundamentals of {query}",
                modules_count=12
            ),
            LearningPathResult(
                title=f"Advanced {query} Concepts",
                url="https://learn.microsoft.com/training/paths/advanced-concepts/",
                duration_hours=15.0,
                level="intermediate",
                description=f"Deep dive into {query}",
                modules_count=18
            ),
        ]
        
        # Apply level filter
        if level:
            mock_results = [r for r in mock_results if r.level == level]
        
        return mock_results[:max_results]
    
    async def get_certification(self, certification_code: str) -> Dict[str, Any]:
        """
        Get certification details
        
        Args:
            certification_code: Certification code (e.g., "AZ-900")
            
        Returns:
            Certification details
        """
        logger.info(f"Fetching certification: {certification_code}")
        
        # Mock implementation
        certifications = {
            "AZ-900": {
                "name": "Microsoft Certified: Azure Fundamentals",
                "code": "AZ-900",
                "url": "https://learn.microsoft.com/certifications/azure-fundamentals/",
                "level": "fundamental",
                "exam_cost": 99.0,
                "prerequisites": [],
                "skills_measured": [
                    "Cloud concepts",
                    "Core Azure services",
                    "Security and compliance",
                    "Pricing and support"
                ]
            },
            "AI-900": {
                "name": "Microsoft Certified: Azure AI Fundamentals",
                "code": "AI-900",
                "url": "https://learn.microsoft.com/certifications/azure-ai-fundamentals/",
                "level": "fundamental",
                "exam_cost": 99.0,
                "prerequisites": [],
                "skills_measured": [
                    "AI workloads",
                    "Machine learning",
                    "Computer vision",
                    "Natural language processing"
                ]
            }
        }
        
        return certifications.get(certification_code.upper(), {
            "error": "Certification not found"
        })
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute tool based on input
        
        Args:
            input_data: Tool input parameters
            
        Returns:
            Tool execution results
        """
        action = input_data.get("action", "search")
        
        if action == "search":
            results = await self.search_learning_paths(
                query=input_data.get("query", ""),
                max_results=input_data.get("max_results", 5),
                level=input_data.get("level")
            )
            return {
                "results": [r.model_dump() for r in results],
                "count": len(results)
            }
        elif action == "get_certification":
            cert = await self.get_certification(input_data.get("code", ""))
            return cert
        else:
            return {"error": f"Unknown action: {action}"}


# Tool schema for Foundry Agent Service
TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "microsoft_learn_search",
        "description": "Search Microsoft Learn for learning paths and certification information",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["search", "get_certification"],
                    "description": "Action to perform"
                },
                "query": {
                    "type": "string",
                    "description": "Search query for learning paths"
                },
                "code": {
                    "type": "string",
                    "description": "Certification code (e.g., AZ-900)"
                },
                "max_results": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 20,
                    "default": 5
                },
                "level": {
                    "type": "string",
                    "enum": ["beginner", "intermediate", "advanced"],
                    "description": "Filter by difficulty level"
                }
            },
            "required": ["action"]
        }
    }
}
