"""
Foundry Client - Unified Azure AI Foundry project client
Following Microsoft Foundry SDK 2.x patterns
"""
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential
from config import config
from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize the AI Project Client
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

class FoundryClient:
    """
    Singleton wrapper for Azure AI Foundry Project Client
    Follows Microsoft Foundry SDK 2.x best practices
    """
    
    _instance: Optional['FoundryClient'] = None
    _project_client: Optional[AIProjectClient] = None
    _openai_client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Foundry clients"""
        if self._project_client is None:
            self._initialize_clients()
    
    def _initialize_clients(self):
        """Initialize Azure AI Project Client and OpenAI client"""
        try:
            # Official Foundry SDK 2.x pattern - use PROJECT_ENDPOINT
            if config.azure.project_endpoint:
                self._project_client = AIProjectClient(
                    endpoint=config.azure.project_endpoint,
                    credential=DefaultAzureCredential()
                )
                logger.info(f"✓ Foundry Project Client initialized: {config.azure.project_endpoint}")
            else:
                logger.warning("No PROJECT_ENDPOINT found - running in mock mode")
                logger.warning("Set PROJECT_ENDPOINT in .env for real Foundry access")
                logger.warning("Get it from: https://ai.azure.com → Project Settings → Project Properties")
                self._project_client = None
                
        except Exception as e:
            logger.error(f"Failed to initialize Foundry clients: {e}")
            logger.warning("Running in mock mode - configure Azure credentials for production")
            self._project_client = None
    
    @property
    def project_client(self) -> Optional[AIProjectClient]:
        """Get the Foundry project client"""
        return self._project_client
    
    def get_openai_client(self):
        """
        Get OpenAI-compatible client for Foundry
        Use this for agents, evaluations, and model calls
        """
        if not self._project_client:
            logger.warning("Cannot create OpenAI client - no project client available")
            return None
        
        try:
            # Get OpenAI client from project client
            # This provides access to agents, evaluations, and Foundry direct models
            self._openai_client = self._project_client.get_openai_client()
            return self._openai_client
        except Exception as e:
            logger.error(f"Failed to get OpenAI client: {e}")
            return None
    
    def get_project_properties(self) -> dict:
        """Get project properties and metadata"""
        if not self._project_client:
            return {"mode": "mock", "status": "no azure connection"}
        
        try:
            # Get project details
            props = self._project_client.get_project_properties()
            return {
                "project_name": props.get("name"),
                "resource_group": props.get("resource_group"),
                "location": props.get("location"),
                "mode": "production"
            }
        except Exception as e:
            logger.error(f"Failed to get project properties: {e}")
            return {"mode": "error", "error": str(e)}
    
    def list_connections(self) -> list:
        """List all connections in the project"""
        if not self._project_client:
            logger.warning("No project client - cannot list connections")
            return []
        
        try:
            connections = self._project_client.connections.list()
            return [conn for conn in connections]
        except Exception as e:
            logger.error(f"Failed to list connections: {e}")
            return []
    
    def enable_tracing(self, trace_name: str = "certification-prep"):
        """
        Enable tracing for observability
        Foundry-native operation for monitoring agents
        """
        if not self._project_client:
            logger.warning("Tracing not available - no project client")
            return False
        
        try:
            # Enable application insights tracing
            from azure.ai.projects.tracing import enable_tracing
            
            enable_tracing(
                project_client=self._project_client,
                trace_name=trace_name
            )
            logger.info(f"✓ Tracing enabled: {trace_name}")
            return True
        except Exception as e:
            logger.warning(f"Could not enable tracing: {e}")
            return False


# Global singleton instance
foundry_client = FoundryClient()

# Create a new agent version
def create_agent():
    agent = project_client.agents.create_version(
        agent_name=os.environ["AGENT_NAME"],
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions="You are a helpful assistant that answers general questions",
        ),
    )
    print(f"Agent created (id: {agent.id}, name: {agent.name}, version: {agent.version})")

# Interact with the agent
def interact_with_agent():
    agent_name = os.environ["AGENT_NAME"]
    openai_client = project_client.get_openai_client()

    # Optional: Create a conversation
    conversation = openai_client.conversations.create()
    print(f"Created conversation (id: {conversation.id})")

    # Chat with the agent
    response = openai_client.responses.create(
        conversation=conversation.id,  # Optional conversation context for multi-turn
        extra_body={"agent_reference": {"name": agent_name, "type": "agent_reference"}},
        input="What is the size of France in square miles?",
    )
    print(f"Response output: {response.output_text}")

    # Optional: Ask a follow-up question
    response = openai_client.responses.create(
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": agent_name, "type": "agent_reference"}},
        input="And what is the capital city?",
    )
    print(f"Response output: {response.output_text}")

# Example usage
if __name__ == "__main__":
    create_agent()
    interact_with_agent()
