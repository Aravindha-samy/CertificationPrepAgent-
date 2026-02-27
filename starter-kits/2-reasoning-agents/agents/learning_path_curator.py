"""
Learning Path Curator Agent
Suggests relevant Microsoft Learn paths based on student topics
"""
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models import LearningPath, DifficultyLevel
import json


class LearningPathCuratorAgent(BaseAgent):
    """Agent responsible for curating learning paths from Microsoft Learn"""
    
    def __init__(self):
        instructions = """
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
        super().__init__(name="LearningPathCurator", instructions=instructions)
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Curate learning paths based on input topics
        
        Args:
            input_data: {"topics": [{"name": str, "priority": int}, ...]}
            
        Returns:
            {"learning_paths": [LearningPath, ...]}
        """
        self.log("Starting learning path curation")
        
        topics = input_data.get("topics", [])
        topic_names = [t.get("name", "") if isinstance(t, dict) else str(t) for t in topics]
        
        self.log(f"Curating paths for topics: {', '.join(topic_names)}")
        
        # Create prompt for LLM
        prompt = f"""
        Find and recommend Microsoft Learn learning paths for these topics:
        {json.dumps(topic_names, indent=2)}
        
        Search for official Microsoft Learn paths and provide detailed recommendations.
        Include paths that cover fundamentals, implementation, and advanced concepts.
        """
        
        try:
            # Call LLM to get learning path recommendations
            response = await self._call_llm(prompt, {"topics": topics})
            
            # Parse response and create LearningPath objects
            learning_paths = self._parse_learning_paths(response, topic_names)
            
            self.log(f"Curated {len(learning_paths)} learning paths")
            
            return {
                "learning_paths": [path.model_dump() for path in learning_paths],
                "status": "success"
            }
            
        except Exception as e:
            self.log(f"Error during curation: {e}", level="error")
            # Return default paths as fallback
            return {
                "learning_paths": [path.model_dump() for path in self._get_default_paths(topic_names)],
                "status": "fallback"
            }
    
    def _parse_learning_paths(self, response: str, topics: List[str]) -> List[LearningPath]:
        """Parse LLM response into LearningPath objects"""
        try:
            # Try to parse JSON response
            data = json.loads(response)
            if isinstance(data, dict) and "learning_paths" in data:
                paths_data = data["learning_paths"]
            elif isinstance(data, list):
                paths_data = data
            else:
                # If parsing fails, return default paths
                return self._get_default_paths(topics)
            
            paths = []
            for path_data in paths_data:
                try:
                    path = LearningPath(**path_data)
                    paths.append(path)
                except Exception:
                    continue
            
            return paths if paths else self._get_default_paths(topics)
            
        except Exception:
            return self._get_default_paths(topics)
    
    def _get_default_paths(self, topics: List[str]) -> List[LearningPath]:
        """Return default learning paths for common topics"""
        # These are example paths - replace with actual Microsoft Learn paths
        default_paths = [
            LearningPath(
                title="Azure Fundamentals",
                url="https://learn.microsoft.com/training/paths/azure-fundamentals/",
                duration_hours=10.5,
                topics_covered=["Cloud Concepts", "Azure Services", "Security", "Pricing"],
                difficulty=DifficultyLevel.BEGINNER,
                description="Learn cloud computing basics and core Azure services"
            ),
            LearningPath(
                title="Azure AI Fundamentals",
                url="https://learn.microsoft.com/training/paths/get-started-with-artificial-intelligence-on-azure/",
                duration_hours=8.0,
                topics_covered=["AI Concepts", "Machine Learning", "Computer Vision", "NLP"],
                difficulty=DifficultyLevel.BEGINNER,
                description="Introduction to AI and machine learning on Azure"
            ),
            LearningPath(
                title="Azure Developer",
                url="https://learn.microsoft.com/training/paths/azure-developer/",
                duration_hours=15.0,
                topics_covered=["App Service", "Functions", "Storage", "Security"],
                difficulty=DifficultyLevel.INTERMEDIATE,
                description="Build and deploy applications on Azure"
            ),
        ]
        
        # Filter paths based on topic keywords
        relevant_paths = []
        for path in default_paths:
            for topic in topics:
                if any(keyword.lower() in topic.lower() 
                       for keyword in path.topics_covered + [path.title]):
                    relevant_paths.append(path)
                    break
        
        return relevant_paths if relevant_paths else default_paths[:2]
