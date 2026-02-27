"""
Certification Recommendation Agent
Recommends relevant Microsoft certifications based on student performance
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

class CertificationAgent:
    """Agent responsible for recommending appropriate certifications"""

    def __init__(self):
        self.agent_name = os.environ["AGENT_NAME"]
        self.instructions = """
        You are a Microsoft Certification Advisor.
        
        Your responsibilities:
        1. Analyze student's learning path and assessment results
        2. Recommend appropriate Microsoft certifications
        3. Provide guidance on exam preparation
        4. Suggest next steps for certification
        5. Explain prerequisites and requirements
        
        Recommendation Criteria:
        - Match to student's demonstrated knowledge
        - Consider assessment performance
        - Account for topics studied
        - Suggest logical progression path
        - Provide realistic timeline
        
        Output Format:
        Return certification recommendations with:
        - Certification name and code
        - Exam details and URLs
        - Prerequisites
        - Recommended preparation hours
        - Next steps
        """

    async def execute(self, input_data):
        """Execute certification recommendations"""
        topics = input_data.get("topics", [])
        passed = input_data.get("passed", False)
        
        if passed:
            # Generate certification recommendations
            # Generate relevant certification recommendations based on topics
            cert_mapping = {
                "AI": ("Microsoft Certified: Azure AI Fundamentals", "AI-900"),
                "Azure": ("Microsoft Certified: Azure Fundamentals", "AZ-900"),
                "Data": ("Microsoft Certified: Azure Data Fundamentals", "DP-900"),
                "Security": ("Microsoft Certified: Security, Compliance, and Identity Fundamentals", "SC-900"),
                "Power Platform": ("Microsoft Certified: Power Platform Fundamentals", "PL-900"),
            }
            
            recommendations = []
            for topic in topics[:3]:
                cert_name, exam_code = cert_mapping.get(topic, (f"Microsoft Certified: {topic} Fundamentals", "MS-XXX"))
                # Check if topic contains any key from mapping
                for key, (name, code) in cert_mapping.items():
                    if key.lower() in topic.lower():
                        cert_name, exam_code = name, code
                        break
                
                recommendations.append({
                    "certification_name": cert_name,
                    "certification_code": exam_code,
                    "url": f"https://learn.microsoft.com/certifications/exams/{exam_code.lower()}",
                    "description": f"Demonstrate foundational knowledge of {topic} concepts and services",
                    "preparation_hours": 20,
                    "difficulty": "Fundamentals",
                    "next_steps": [
                        "Review the exam study guide",
                        "Complete Microsoft Learn training modules",
                        "Take practice assessments",
                        "Schedule your exam"
                    ]
                })
            
            primary_recommendation = recommendations[0] if recommendations else None
            
            return {
                "recommendations": recommendations,
                "primary_recommendation": primary_recommendation
            }
        else:
            return {
                "recommendations": [],
                "primary_recommendation": None,
                "message": "Complete the study plan and retake the assessment"
            }
    
    def recommend_certifications(self, topics):
        definition = PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=self.instructions,
        )
        agent_version = project_client.agents.create_version(
            agent_name=self.agent_name,
            definition=definition,
        )
        print(f"Agent version created: {agent_version.version}")
        return f"Certifications recommended for topics: {', '.join(topics)}"

# Example usage
if __name__ == "__main__":
    agent = CertificationAgent()
    topics = ["Azure Fundamentals", "AI-900"]
    print("Recommending certifications...")
    recommendations = agent.recommend_certifications(topics)
    print("Recommendations:", recommendations)
