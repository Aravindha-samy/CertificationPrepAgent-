"""
Study Plan Generator Agent
Converts curated learning paths into actionable study plans
"""
from typing import Dict, Any, List
from datetime import date, timedelta
from agents.base_agent import BaseAgent
from models import StudyPlan, StudySession, LearningPath
import json


class StudyPlanGeneratorAgent(BaseAgent):
    """Agent responsible for generating personalized study plans"""
    
    def __init__(self):
        instructions = """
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
        super().__init__(name="StudyPlanGenerator", instructions=instructions)
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate study plan from learning paths
        
        Args:
            input_data: {
                "learning_paths": [LearningPath],
                "hours_per_week": int (default: 10),
                "start_date": str (ISO format, optional)
            }
            
        Returns:
            {"study_plan": StudyPlan}
        """
        self.log("Generating study plan")
        
        learning_paths_data = input_data.get("learning_paths", [])
        hours_per_week = input_data.get("hours_per_week", 10)
        start_date_str = input_data.get("start_date")
        
        # Parse learning paths
        learning_paths = []
        for path_data in learning_paths_data:
            if isinstance(path_data, dict):
                learning_paths.append(LearningPath(**path_data))
            else:
                learning_paths.append(path_data)
        
        # Calculate start date
        start_date = date.fromisoformat(start_date_str) if start_date_str else date.today()
        
        self.log(f"Creating plan for {len(learning_paths)} paths, {hours_per_week} hrs/week")
        
        try:
            # Generate the study plan
            study_plan = self._generate_plan(learning_paths, hours_per_week, start_date)
            
            self.log(f"Plan created: {len(study_plan.sessions)} sessions over {(study_plan.target_completion_date - study_plan.start_date).days} days")
            
            return {
                "study_plan": study_plan.model_dump(),
                "status": "success"
            }
            
        except Exception as e:
            self.log(f"Error generating plan: {e}", level="error")
            raise
    
    def _generate_plan(
        self,
        learning_paths: List[LearningPath],
        hours_per_week: int,
        start_date: date
    ) -> StudyPlan:
        """Generate detailed study plan"""
        
        # Calculate total hours needed
        total_hours = sum(path.duration_hours for path in learning_paths)
        
        # Calculate number of weeks needed
        weeks_needed = int(total_hours / hours_per_week) + 1
        
        # Add buffer (20% extra time for review and practice)
        weeks_with_buffer = int(weeks_needed * 1.2)
        
        # Calculate target completion date
        target_date = start_date + timedelta(weeks=weeks_with_buffer)
        
        # Generate study sessions
        sessions = self._create_sessions(
            learning_paths,
            start_date,
            hours_per_week,
            weeks_with_buffer
        )
        
        # Create milestones
        milestones = self._create_milestones(learning_paths, weeks_with_buffer)
        
        return StudyPlan(
            learning_paths=learning_paths,
            sessions=sessions,
            start_date=start_date,
            target_completion_date=target_date,
            total_hours=total_hours,
            milestones=milestones
        )
    
    def _create_sessions(
        self,
        learning_paths: List[LearningPath],
        start_date: date,
        hours_per_week: int,
        num_weeks: int
    ) -> List[StudySession]:
        """Create individual study sessions"""
        
        sessions = []
        sessions_per_week = 3  # Mon, Wed, Fri
        minutes_per_session = int((hours_per_week / sessions_per_week) * 60)
        
        current_date = start_date
        path_index = 0
        
        for week in range(num_weeks):
            if path_index >= len(learning_paths):
                break
                
            current_path = learning_paths[path_index]
            
            # Create sessions for this week
            for session_num in range(sessions_per_week):
                session_date = current_date + timedelta(days=session_num * 2)
                
                session = StudySession(
                    date=session_date,
                    topics=[current_path.title],
                    duration_minutes=minutes_per_session,
                    completed=False
                )
                sessions.append(session)
            
            # Move to next week
            current_date += timedelta(weeks=1)
            
            # Determine if we should move to next path
            # Simple heuristic: one path per 2-3 weeks depending on duration
            if week > 0 and week % 2 == 0:
                path_index += 1
        
        return sessions
    
    def _create_milestones(self, learning_paths: List[LearningPath], num_weeks: int) -> List[str]:
        """Create milestone descriptions"""
        
        milestones = []
        
        # Create milestone for each learning path completion
        weeks_per_path = num_weeks // len(learning_paths) if learning_paths else 1
        
        for i, path in enumerate(learning_paths):
            week_num = (i + 1) * weeks_per_path
            milestones.append(
                f"Week {week_num}: Complete '{path.title}' learning path"
            )
        
        # Add review milestone
        milestones.append(f"Week {num_weeks - 1}: Final review and practice assessment")
        
        # Add certification milestone
        milestones.append(f"Week {num_weeks}: Ready for certification exam")
        
        return milestones
