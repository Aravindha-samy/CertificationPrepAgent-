"""
Engagement Agent
Manages student engagement through reminders and motivation
"""
from typing import Dict, Any, List
from datetime import datetime, timedelta
from agents.base_agent import BaseAgent
from models import StudyPlan, StudySession
import json


class EngagementAgent(BaseAgent):
    """Agent responsible for keeping students engaged and on track"""
    
    def __init__(self):
        instructions = """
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
        super().__init__(name="EngagementAgent", instructions=instructions)
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Set up engagement activities for the study plan
        
        Args:
            input_data: {
                "study_plan": StudyPlan,
                "student_email": str,
                "student_name": str
            }
            
        Returns:
            {
                "reminders_scheduled": int,
                "engagement_plan": {...},
                "status": str
            }
        """
        self.log("Setting up engagement plan")
        
        study_plan_data = input_data.get("study_plan", {})
        student_email = input_data.get("student_email", "student@example.com")
        student_name = input_data.get("student_name", "Student")
        
        # Parse study plan
        if isinstance(study_plan_data, dict):
            study_plan = StudyPlan(**study_plan_data)
        else:
            study_plan = study_plan_data
        
        self.log(f"Creating engagement plan for {student_name}")
        
        try:
            # Create engagement schedule
            engagement_plan = self._create_engagement_plan(
                study_plan,
                student_name,
                student_email
            )
            
            # Schedule reminders (in production, this would integrate with email/SMS)
            reminders_count = len(engagement_plan["reminders"])
            
            self.log(f"Scheduled {reminders_count} reminders")
            
            return {
                "reminders_scheduled": reminders_count,
                "engagement_plan": engagement_plan,
                "status": "success",
                "message": f"Engagement plan created with {reminders_count} touchpoints"
            }
            
        except Exception as e:
            self.log(f"Error creating engagement plan: {e}", level="error")
            raise
    
    def _create_engagement_plan(
        self,
        study_plan: StudyPlan,
        student_name: str,
        student_email: str
    ) -> Dict[str, Any]:
        """Create comprehensive engagement plan"""
        
        reminders = []
        motivational_messages = []
        progress_checkpoints = []
        
        # Create session reminders
        for session in study_plan.sessions:
            # Reminder 1 day before each session
            reminder_time = datetime.combine(session.date, datetime.min.time()) - timedelta(days=1)
            
            reminders.append({
                "type": "session_reminder",
                "scheduled_for": reminder_time.isoformat(),
                "recipient": student_email,
                "subject": f"Study Session Tomorrow: {', '.join(session.topics)}",
                "message": self._create_session_reminder(student_name, session)
            })
        
        # Create milestone reminders
        for i, milestone in enumerate(study_plan.milestones):
            # Estimate milestone date based on sessions
            milestone_index = int((i / len(study_plan.milestones)) * len(study_plan.sessions))
            if milestone_index < len(study_plan.sessions):
                milestone_date = study_plan.sessions[milestone_index].date
                
                progress_checkpoints.append({
                    "type": "milestone",
                    "date": milestone_date.isoformat(),
                    "description": milestone,
                    "message": f"Great progress, {student_name}! You're approaching: {milestone}"
                })
        
        # Create weekly motivational messages
        current_date = study_plan.start_date
        week_num = 1
        while current_date < study_plan.target_completion_date:
            motivational_messages.append({
                "type": "weekly_motivation",
                "week": week_num,
                "date": current_date.isoformat(),
                "message": self._create_motivational_message(student_name, week_num)
            })
            current_date += timedelta(weeks=1)
            week_num += 1
        
        return {
            "student_name": student_name,
            "student_email": student_email,
            "reminders": reminders,
            "motivational_messages": motivational_messages,
            "progress_checkpoints": progress_checkpoints,
            "total_touchpoints": len(reminders) + len(motivational_messages) + len(progress_checkpoints)
        }
    
    def _create_session_reminder(self, student_name: str, session: StudySession) -> str:
        """Create a session reminder message"""
        return f"""
Hi {student_name},

Just a friendly reminder that you have a study session tomorrow!

📅 Date: {session.date}
⏱️ Duration: {session.duration_minutes} minutes
📚 Topics: {', '.join(session.topics)}

Tips for a productive session:
• Find a quiet, distraction-free space
• Have all materials ready beforehand
• Take short breaks every 25-30 minutes
• Review what you learned at the end

You've got this! 💪

Best regards,
Your Study Companion
        """.strip()
    
    def _create_motivational_message(self, student_name: str, week_num: int) -> str:
        """Create a weekly motivational message"""
        
        messages = [
            f"Hi {student_name}! Week {week_num} - you're making great progress! Remember, consistency is key to success. Keep going! 🌟",
            f"Hey {student_name}! Another week of growth! Week {week_num} complete. Every hour of study brings you closer to your certification goal. 📚",
            f"Great work, {student_name}! Week {week_num} done! Remember to review what you've learned and celebrate your progress. You're doing amazing! 🎉",
            f"Hi {student_name}! Week {week_num} in the books! Stay focused on your goal. Small steps lead to big achievements. Keep it up! 🚀",
        ]
        
        return messages[week_num % len(messages)]
    
    async def send_reminder(self, reminder: Dict[str, Any]):
        """
        Send a reminder (email/SMS/notification)
        In production, integrate with actual email service
        """
        self.log(f"Sending reminder: {reminder['subject']}")
        
        # TODO: Implement actual email sending using SMTP or Azure Communication Services
        # For now, just log the reminder
        
        self.log(f"Reminder would be sent to: {reminder['recipient']}")
        return {"sent": True, "reminder_id": reminder.get("type")}
