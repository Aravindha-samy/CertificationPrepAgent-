"""
Study Plan Generator Agent
Converts curated learning paths into actionable study plans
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

class StudyPlanGeneratorAgent:
    """Agent responsible for generating personalized study plans"""

    def __init__(self):
        self.agent_name = os.environ["AGENT_NAME"]
        self.instructions = """
        You are a Study Plan Generator specialized in creating effective learning schedules.
        
        Your responsibilities:
        1. Analyze the learning paths curated for the student
        2. Create a realistic, achievable study schedule
        3. Break down the content into daily/weekly sessions
        4. Set milestones and checkpoints
        5. Account for student's available time and learning pace
        
        Principles:
        - Space out learning to avoid cognitive overload
        - Include review sessions before assessments
        - Build in flexibility for life events
        - Progress from easier to harder topics
        - Include practical application time
        
        Output Format:
        Return a study plan with:
        - Timeline with start and end dates
        - Daily/weekly study sessions
        - Milestones at regular intervals
        - Total estimated hours
        """

    async def execute(self, input_data):
        """Execute the study plan generation based on learning paths"""
        from datetime import datetime, timedelta
        from loguru import logger
        
        learning_paths = input_data.get("learning_paths", [])
        hours_per_week = input_data.get("hours_per_week", 10)
        
        logger.info(f"📅 Generating detailed study plan...")
        logger.debug(f"  → Learning paths: {len(learning_paths)}")
        logger.debug(f"  → Hours per week: {hours_per_week}")
        
        # Calculate total hours
        total_hours = sum(path.get("duration_hours", 10) for path in learning_paths)
        weeks_needed = int(total_hours / hours_per_week) + 1
        
        logger.info(f"  📊 Total study hours required: {total_hours}")
        logger.info(f"  📆 Estimated duration: {weeks_needed} weeks")
        
        # Calculate dates
        start_date = datetime.now()
        target_completion_date = start_date + timedelta(weeks=weeks_needed)
        
        # Create detailed sessions
        sessions = []
        current_date = start_date
        session_count = 0
        
        for path_idx, path in enumerate(learning_paths):
            path_hours = path.get("duration_hours", 10)
            modules = path.get("modules", [f"Module {i+1}" for i in range(4)])
            hours_per_module = path_hours / len(modules) if modules else path_hours
            
            logger.debug(f"  → Planning sessions for: {path['title']}")
            
            for module_idx, module in enumerate(modules):
                session_count += 1
                sessions.append({
                    "session_number": session_count,
                    "week": (session_count - 1) // 3 + 1,
                    "day": ((session_count - 1) % 3) * 2 + 1,
                    "date": (current_date + timedelta(days=((session_count - 1) % 3) * 2, weeks=(session_count - 1) // 3)).strftime("%Y-%m-%d"),
                    "learning_path": path["title"],
                    "module": module,
                    "topics": path["topics_covered"],
                    "duration_hours": round(hours_per_module, 1),
                    "resources": [
                        f"Microsoft Learn: {module}",
                        "Practice exercises",
                        "Knowledge check"
                    ],
                    "objectives": [
                        f"Understand {module} concepts",
                        "Complete hands-on exercises",
                        "Pass module assessment"
                    ],
                    "completed": False
                })
        
        logger.info(f"  ✓ Created {len(sessions)} detailed study sessions")
        
        # Create detailed milestones
        milestones = []
        for idx, path in enumerate(learning_paths):
            # Calculate week when this path should be completed
            sessions_before = sum(len(learning_paths[i].get("modules", ["Module 1"])) for i in range(idx))
            week = (sessions_before // 3) + len(path.get("modules", ["Module 1"])) // 3 + 1
            milestones.append({
                "week": week,
                "title": f"Complete {path['title']}",
                "description": f"Finish all modules and pass knowledge checks"
            })
        
        # Add final milestones
        milestones.append({
            "week": weeks_needed - 1,
            "title": "Final Review",
            "description": "Review all topics and complete practice assessments"
        })
        milestones.append({
            "week": weeks_needed,
            "title": "Certification Ready",
            "description": "Take final assessment and schedule certification exam"
        })
        
        logger.info(f"  ✓ Created {len(milestones)} milestones")
        
        # Create comprehensive study plan
        study_plan = {
            "learning_paths": learning_paths,
            "total_hours": total_hours,
            "weeks_needed": weeks_needed,
            "hours_per_week": hours_per_week,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "target_completion_date": target_completion_date.strftime("%Y-%m-%d"),
            "milestones": milestones,
            "sessions": sessions,
            "weekly_schedule": [
                {"day": "Monday", "focus": "New concepts and theory"},
                {"day": "Wednesday", "focus": "Hands-on practice"},
                {"day": "Friday", "focus": "Review and knowledge checks"}
            ],
            "study_tips": [
                "Take regular breaks during study sessions",
                "Practice hands-on exercises in Azure portal",
                "Join Microsoft Learn community for discussions",
                "Review your notes before each new session"
            ]
        }
        
        logger.info(f"✅ Study plan generated successfully")
        return {"study_plan": study_plan}
    
    def generate_study_plan(self, learning_paths, hours_per_week):
        definition = PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=self.instructions,
        )
        agent_version = project_client.agents.create_version(
            agent_name=self.agent_name,
            definition=definition,
        )
        print(f"Agent version created: {agent_version.version}")
        return f"Study plan generated for {len(learning_paths)} learning paths with {hours_per_week} hours per week."

# Example usage
if __name__ == "__main__":
    agent = StudyPlanGeneratorAgent()
    learning_paths = ["Azure Fundamentals", "AI-900"]
    hours_per_week = 10
    print("Generating study plan...")
    study_plan = agent.generate_study_plan(learning_paths, hours_per_week)
    print("Study Plan:", study_plan)
