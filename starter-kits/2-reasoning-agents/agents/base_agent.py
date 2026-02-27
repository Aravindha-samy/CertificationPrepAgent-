"""
Base Agent class for all agents in the system
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from config import config
from loguru import logger
import json


class BaseAgent(ABC):
    """Abstract base class for all agents"""
    
    def __init__(self, name: str, instructions: str):
        """
        Initialize the base agent
        
        Args:
            name: Agent name
            instructions: System instructions for the agent
        """
        self.name = name
        self.instructions = instructions
        self.client = None
        self._initialize_client()
        
    def _initialize_client(self):
        """Initialize Azure AI Project client"""
        try:
            # Official Foundry SDK 2.x pattern - use PROJECT_ENDPOINT
            if config.azure.project_endpoint:
                self.client = AIProjectClient(
                    endpoint=config.azure.project_endpoint,
                    credential=DefaultAzureCredential()
                )
                logger.info(f"Agent '{self.name}' initialized with project endpoint")
            else:
                logger.warning(f"Agent '{self.name}': No PROJECT_ENDPOINT found, using mock mode")
                self.client = None  # Will use mock/local mode
        except Exception as e:
            logger.error(f"Failed to initialize agent '{self.name}': {e}")
            self.client = None
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task
        
        Args:
            input_data: Input data for the agent
            
        Returns:
            Dictionary containing the agent's output
        """
        pass
    
    def _create_agent_config(self, tools: Optional[list] = None) -> Dict[str, Any]:
        """
        Create agent configuration for Azure AI
        
        Args:
            tools: Optional list of tools for the agent
            
        Returns:
            Agent configuration dictionary
        """
        config_dict = {
            "name": self.name,
            "instructions": self.instructions,
            "model": config.azure.model_deployment,
        }
        
        if tools:
            config_dict["tools"] = tools
            
        return config_dict
    
    async def _call_llm(self, prompt: str, context: Optional[Dict] = None) -> str:
        """
        Call the LLM with a prompt
        
        Args:
            prompt: The prompt to send
            context: Optional context data
            
        Returns:
            LLM response as string
        """
        # This is a simplified version - in production, use Azure AI SDK properly
        if not self.client:
            # Mock response for development
            logger.warning(f"Agent '{self.name}' using mock LLM response")
            return self._mock_response(prompt, context)
        
        try:
            # TODO: Implement actual Azure AI Foundry agent service call
            # For now, return a placeholder
            return self._mock_response(prompt, context)
        except Exception as e:
            logger.error(f"LLM call failed for agent '{self.name}': {e}")
            raise
    
    def _mock_response(self, prompt: str, context: Optional[Dict] = None) -> str:
        """Generate mock response for testing without Azure connection"""
        return json.dumps({
            "agent": self.name,
            "message": "Mock response - configure Azure credentials to get real responses",
            "prompt_received": prompt[:100] + "..." if len(prompt) > 100 else prompt
        })
    
    def log(self, message: str, level: str = "info"):
        """Log a message with agent context"""
        log_func = getattr(logger, level, logger.info)
        log_func(f"[{self.name}] {message}")
