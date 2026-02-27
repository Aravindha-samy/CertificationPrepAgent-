"""
Engagement Agent
Manages student engagement through reminders and motivation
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

class EngagementAgent:
    """Agent responsible for keeping students engaged and on track"""

    def __init__(self):
        self.agent_name = os.environ["AGENT_NAME"]
        self.instructions = """
        You are an Engagement Coach specialized in student motivation and progress tracking.
        
        Your responsibilities:
        1. Set up reminder schedules for study sessions
        2. Send motivational messages and encouragement
        3. Track student progress and celebrate achievements
        4. Send alerts for upcoming milestones
        5. Provide tips for effective learning
        
        Communication Style:
        - Encouraging and positive
        - Clear and actionable
        - Personalized to student's progress
        - Timely and relevant
        
        Output Format:
        Return engagement plan with:
        - Scheduled reminders
        - Motivational messages
        - Progress checkpoints
        """

    async def execute(self, input_data):
        """Execute the engagement plan creation"""
        from loguru import logger
        
        study_plan = input_data.get("study_plan", {})
        student_name = input_data.get("student_name", "Student")
        student_email = input_data.get("student_email", "")
        
        logger.info(f"💬 Creating engagement plan for {student_name}...")
        
        sessions = study_plan.get("sessions", [])
        milestones = study_plan.get("milestones", [])
        weeks = study_plan.get("weeks_needed", 4)
        
        logger.debug(f"  → Study sessions: {len(sessions)}")
        logger.debug(f"  → Milestones: {len(milestones)}")
        
        # Create detailed reminders
        reminders = []
        
        # Weekly study reminders
        for week in range(1, weeks + 1):
            reminders.append({
                "type": "weekly_start",
                "week": week,
                "message": f"Week {week} begins! Review your study goals and stay focused.",
                "action": "Check this week's learning modules"
            })
            logger.debug(f"  → Added weekly reminder for week {week}")
        
        # Milestone reminders
        for idx, milestone in enumerate(milestones):
            if isinstance(milestone, dict):
                reminders.append({
                    "type": "milestone",
                    "week": milestone.get("week", idx + 1),
                    "message": f"🎯 Milestone: {milestone.get('title', 'Progress checkpoint')}",
                    "action": milestone.get("description", "Complete your current learning path")
                })
                logger.debug(f"  → Added milestone reminder: {milestone.get('title', 'Checkpoint')}")
        
        # Mid-week check-ins
        for week in range(1, min(weeks + 1, 5)):
            reminders.append({
                "type": "check_in",
                "week": week,
                "message": f"Mid-week check: How's your progress this week?",
                "action": "Complete a quick self-assessment"
            })
        
        # Motivational messages
        motivational_messages = [
            {"week": 1, "message": "🚀 Great start! You've begun your learning journey."},
            {"week": 2, "message": "💪 Keep up the momentum! Consistency is key."},
            {"week": 3, "message": "🌟 You're making excellent progress!"},
            {"week": weeks - 1, "message": "🏁 Almost there! Final push to certification."},
            {"week": weeks, "message": "🎉 Congratulations! You're ready for the exam!"}
        ]
        
        logger.info(f"  ✓ Created {len(reminders)} reminders")
        logger.info(f"  ✓ Prepared {len(motivational_messages)} motivational messages")
        
        engagement_plan = {
            "student_name": student_name,
            "student_email": student_email,
            "reminders": reminders,
            "motivational_messages": motivational_messages,
            "progress_tracking": {
                "total_sessions": len(sessions),
                "completed_sessions": 0,
                "completion_percentage": 0
            },
            "study_habits": [
                "Set a consistent study schedule",
                "Create a distraction-free study environment",
                "Take notes and summarize key concepts",
                "Practice hands-on exercises regularly",
                "Join study groups or online communities"
            ]
        }
        
        logger.info(f"✅ Engagement plan created with {len(reminders)} touchpoints")
        
        return {
            "engagement_plan": engagement_plan,
            "reminders_scheduled": len(reminders)
        }
    
    def create_engagement_plan(self, study_plan, student_name):
        definition = PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=self.instructions,
        )
        agent_version = project_client.agents.create_version(
            agent_name=self.agent_name,
            definition=definition,
        )
        print(f"Agent version created: {agent_version.version}")
        return f"Engagement plan created for {student_name} based on the study plan."

# Example usage
if __name__ == "__main__":
    agent = EngagementAgent()
    study_plan = {"sessions": ["Session 1", "Session 2"]}
    student_name = "John Doe"
    print("Creating engagement plan...")
    engagement_plan = agent.create_engagement_plan(study_plan, student_name)
    print("Engagement Plan:", engagement_plan)
