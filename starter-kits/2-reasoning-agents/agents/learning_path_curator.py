"""
Learning Path Curator Agent
Suggests relevant Microsoft Learn paths based on student topics
"""
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

load_dotenv()

# Initialize the AI Project Client
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

class LearningPathCuratorAgent:
    """Agent responsible for curating learning paths from Microsoft Learn"""

    def __init__(self):
        self.agent_name = os.environ["AGENT_NAME"]
        self.instructions = """
        You are a Learning Path Curator specialized in Microsoft certifications and training.
        
        Your responsibilities:
        1. Analyze the topics provided by the student
        2. Search for relevant Microsoft Learn learning paths
        3. Recommend paths that best match the student's goals
        4. Prioritize official Microsoft certification preparation materials
        5. Consider difficulty progression (beginner → intermediate → advanced)
        
        Output Format:
        Return a JSON array of learning paths, each containing:
        - title: Learning path title
        - url: Microsoft Learn URL
        - duration_hours: Estimated completion time
        - topics_covered: List of topics covered
        - difficulty: "beginner", "intermediate", or "advanced"
        - description: Brief description
        """

    async def execute(self, input_data):
        """Execute the learning path curation based on input topics"""
        from loguru import logger
        
        topics = input_data.get("topics", [])
        topic_names = [t.get("name", "") if isinstance(t, dict) else str(t) for t in topics]
        
        logger.info(f"🔍 Curating learning paths for {len(topic_names)} topics...")
        
        # Enhanced learning path catalog
        catalog = {
            "AI": {
                "title": "Microsoft Azure AI Fundamentals",
                "url": "https://learn.microsoft.com/training/paths/get-started-with-artificial-intelligence-on-azure/",
                "duration_hours": 12,
                "topics_covered": ["AI Concepts", "Machine Learning", "Computer Vision", "Natural Language Processing", "Conversational AI"],
                "difficulty": "beginner",
                "description": "Learn AI concepts, machine learning, computer vision, and natural language processing on Azure",
                "modules": [
                    "Introduction to AI",
                    "Machine Learning fundamentals",
                    "Computer Vision concepts",
                    "Natural Language Processing",
                    "Conversational AI and bots"
                ]
            },
            "Azure": {
                "title": "Microsoft Azure Fundamentals",
                "url": "https://learn.microsoft.com/training/paths/azure-fundamentals/",
                "duration_hours": 14,
                "topics_covered": ["Cloud Concepts", "Azure Services", "Security", "Privacy", "Pricing", "Support"],
                "difficulty": "beginner",
                "description": "Learn cloud computing basics and core Azure services, security, pricing, and support",
                "modules": [
                    "Cloud computing fundamentals",
                    "Core Azure services",
                    "Azure security and compliance",
                    "Azure pricing and support"
                ]
            },
            "Data": {
                "title": "Microsoft Azure Data Fundamentals",
                "url": "https://learn.microsoft.com/training/paths/azure-data-fundamentals-explore-core-data-concepts/",
                "duration_hours": 11,
                "topics_covered": ["Core Data Concepts", "Relational Data", "Non-relational Data", "Analytics Workloads"],
                "difficulty": "beginner",
                "description": "Learn core data concepts, relational and non-relational data on Azure, and analytics workloads",
                "modules": [
                    "Core data concepts",
                    "Relational data on Azure",
                    "Non-relational data on Azure",
                    "Analytics workloads on Azure"
                ]
            },
            "Security": {
                "title": "Microsoft Security, Compliance, and Identity Fundamentals",
                "url": "https://learn.microsoft.com/training/paths/describe-concepts-of-security-compliance-identity/",
                "duration_hours": 10,
                "topics_covered": ["Security Concepts", "Identity Concepts", "Compliance Management", "Information Protection"],
                "difficulty": "beginner",
                "description": "Learn security, compliance, and identity concepts and solutions",
                "modules": [
                    "Security and compliance concepts",
                    "Identity concepts",
                    "Microsoft Entra capabilities",
                    "Microsoft security solutions"
                ]
            }
        }
        
        learning_paths = []
        for topic in topic_names:
            logger.debug(f"  → Processing topic: {topic}")
            
            # Match topic to catalog
            matched = False
            for key, path_data in catalog.items():
                if key.lower() in topic.lower():
                    learning_paths.append(path_data)
                    logger.info(f"  ✓ Matched '{topic}' to '{path_data['title']}'")
                    matched = True
                    break
            
            if not matched:
                # Create generic path if no match
                learning_paths.append({
                    "title": f"Microsoft Learn: {topic}",
                    "url": "https://learn.microsoft.com/training/",
                    "duration_hours": 10,
                    "topics_covered": [topic],
                    "difficulty": "beginner",
                    "description": f"Comprehensive learning path for {topic}",
                    "modules": [f"{topic} fundamentals", f"Advanced {topic} concepts"]
                })
                logger.info(f"  ℹ Created generic path for '{topic}'")
        
        logger.info(f"✅ Curated {len(learning_paths)} learning paths")
        return {"learning_paths": learning_paths}
    
    def curate_learning_paths(self, topics):
        definition = PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=self.instructions,
        )
        agent_version = project_client.agents.create_version(
            agent_name=self.agent_name,
            definition=definition,
        )
        print(f"Agent version created: {agent_version.version}")
        return f"Learning paths curated for topics: {', '.join(topics)}"

# Example usage
if __name__ == "__main__":
    agent = LearningPathCuratorAgent()
    topics = ["Azure Fundamentals", "AI-900"]
    print("Curating learning paths...")
    learning_paths = agent.curate_learning_paths(topics)
    print("Learning Paths:", learning_paths)
