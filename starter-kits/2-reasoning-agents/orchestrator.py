"""
Multi-Agent Orchestrator
Coordinates the workflow of multiple agents for certification preparation
"""
from typing import Dict, Any, List, Optional
from agents import (
    LearningPathCuratorAgent,
    StudyPlanGeneratorAgent,
    EngagementAgent,
    AssessmentAgent,
    CertificationAgent
)
from models import StudentProfile, StudyTopic, AssessmentResult
from loguru import logger
import json
from datetime import datetime


class CertificationPrepOrchestrator:
    """
    Orchestrates the multi-agent workflow for certification preparation
    
    Workflow:
    1. Student provides topics → Learning Path Curator
    2. Curated paths → Study Plan Generator
    3. Study plan → Engagement Agent (sets up reminders)
    4. [Human-in-the-loop: Student confirms readiness]
    5. Assessment Agent → generates and evaluates test
    6. If passed → Certification Agent recommends certification
    7. If failed → loop back to step 1 with focused topics
    """
    
    def __init__(self):
        """Initialize all agents"""
        logger.info("Initializing CertificationPrepOrchestrator")
        
        self.learning_curator = LearningPathCuratorAgent()
        self.plan_generator = StudyPlanGeneratorAgent()
        self.engagement_agent = EngagementAgent()
        self.assessment_agent = AssessmentAgent()
        self.certification_agent = CertificationAgent()
        
        logger.info("All agents initialized successfully")
    
    async def prepare_student(
        self,
        student_name: str,
        student_email: str,
        topics: List[str],
        hours_per_week: int = 10
    ) -> Dict[str, Any]:
        """
        Execute the preparation workflow (Phase 1: Learning)
        
        Args:
            student_name: Student's name
            student_email: Student's email
            topics: List of topics to study
            hours_per_week: Available study hours per week
            
        Returns:
            Dict containing the study plan and engagement plan
        """
        logger.info(f"Starting preparation workflow for {student_name}")
        logger.info(f"Topics: {', '.join(topics)}")
        
        workflow_state = {
            "student_name": student_name,
            "student_email": student_email,
            "topics": topics,
            "phase": "preparation"
        }
        
        try:
            # Step 1: Learning Path Curation
            logger.info("Phase 1: Curating learning paths...")
            logger.debug(f"→ Delegating to LearningPathCuratorAgent...")
            learning_input = {
                "topics": [{"name": topic} for topic in topics]
            }
            learning_output = await self.learning_curator.execute(learning_input)
            workflow_state["learning_paths"] = learning_output["learning_paths"]
            logger.info(f"✓ Curated {len(learning_output['learning_paths'])} learning paths")
            
            # Step 2: Study Plan Generation
            logger.info("Phase 2: Generating study plan...")
            logger.debug(f"→ Delegating to StudyPlanGeneratorAgent...")
            plan_input = {
                "learning_paths": learning_output["learning_paths"],
                "hours_per_week": hours_per_week
            }
            plan_output = await self.plan_generator.execute(plan_input)
            workflow_state["study_plan"] = plan_output["study_plan"]
            study_plan = plan_output["study_plan"]
            logger.info("✓ Study plan generated")
            logger.debug(f"  → Total hours: {study_plan.get('total_hours', 0)}")
            logger.debug(f"  → Sessions: {len(study_plan.get('sessions', []))}")
            logger.debug(f"  → Duration: {study_plan.get('weeks_needed', 0)} weeks")
            
            # Step 3: Engagement Setup
            logger.info("Phase 3: Setting up engagement plan...")
            logger.debug(f"→ Delegating to EngagementAgent...")
            engagement_input = {
                "study_plan": plan_output["study_plan"],
                "student_email": student_email,
                "student_name": student_name
            }
            engagement_output = await self.engagement_agent.execute(engagement_input)
            workflow_state["engagement_plan"] = engagement_output["engagement_plan"]
            logger.info(f"✓ Engagement plan created with {engagement_output['reminders_scheduled']} touchpoints")
            
            logger.info("✅ Preparation workflow complete!")
            logger.info("→ Next: Student should follow the study plan and return when ready for assessment")
            
            return {
                "status": "success",
                "phase": "preparation_complete",
                "workflow_state": workflow_state,
                "next_action": "wait_for_student_readiness"
            }
            
        except Exception as e:
            logger.error(f"Error in preparation workflow: {e}")
            return {
                "status": "error",
                "error": str(e),
                "workflow_state": workflow_state
            }
    
    async def assess_student(
        self,
        topics: List[str],
        num_questions: int = 10
    ) -> Dict[str, Any]:
        """
        Generate an assessment for the student (Phase 2: Assessment)
        
        Args:
            topics: Topics to assess
            num_questions: Number of questions
            
        Returns:
            Dict containing the assessment
        """
        logger.info(f"Generating assessment for topics: {', '.join(topics)}")
        
        try:
            logger.debug(f"→ Delegating to AssessmentAgent (action: generate)...")
            assessment_input = {
                "action": "generate",
                "topics": topics,
                "num_questions": num_questions
            }
            
            assessment_output = await self.assessment_agent.execute(assessment_input)
            
            questions = assessment_output["assessment"].get("questions", [])
            logger.info(f"✅ Assessment generated with {len(questions)} questions")
            
            return {
                "status": "success",
                "assessment": assessment_output["assessment"],
                "next_action": "student_takes_assessment"
            }
            
        except Exception as e:
            logger.error(f"Error generating assessment: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def evaluate_and_recommend(
        self,
        assessment: Dict[str, Any],
        student_answers: List[int],
        topics: List[str]
    ) -> Dict[str, Any]:
        """
        Evaluate assessment and recommend certification (Phase 3: Evaluation)
        
        Args:
            assessment: The assessment that was taken
            student_answers: Student's answers (indices)
            topics: Original topics studied
            
        Returns:
            Dict containing evaluation results and recommendations
        """
        logger.info("Evaluating assessment and generating recommendations...")
        
        try:
            # Step 1: Evaluate the assessment
            logger.debug(f"→ Delegating to AssessmentAgent (action: evaluate)...")
            evaluation_input = {
                "action": "evaluate",
                "assessment": assessment,
                "student_answers": student_answers
            }
            
            evaluation_output = await self.assessment_agent.execute(evaluation_input)
            result = evaluation_output["result"]
            
            passed = result["passed"]
            score = result["score"]
            
            logger.info(f"Assessment evaluated: Score {score:.1%} - {'PASSED' if passed else 'FAILED'}")
            
            # Step 2: Get certification recommendation or improvement plan
            if passed:
                logger.info("Student passed! Generating certification recommendations...")
                logger.debug(f"→ Delegating to CertificationAgent...")
                cert_input = {
                    "topics": topics,
                    "passed": True,
                    "assessment_result": result
                }
                cert_output = await self.certification_agent.execute(cert_input)
                
                logger.info(f"✅ Generated {len(cert_output.get('recommendations', []))} certification recommendations")
                
                return {
                    "status": "success",
                    "passed": True,
                    "evaluation": result,
                    "assessment": assessment,
                    "recommendations": cert_output["recommendations"],
                    "primary_recommendation": cert_output["primary_recommendation"],
                    "next_action": "schedule_certification_exam"
                }
            else:
                logger.info("Student needs more preparation. Identifying areas to improve...")
                
                areas_to_improve = result.get("areas_to_improve", [])
                
                if areas_to_improve:
                    logger.info(f"Areas to improve: {', '.join(areas_to_improve)}")
                else:
                    logger.info("General review needed across all topics")
                
                return {
                    "status": "success",
                    "passed": False,
                    "evaluation": result,
                    "areas_to_improve": areas_to_improve,
                    "next_action": "continue_studying",
                    "recommendation": "Review the weak areas and retake the assessment"
                }
                
        except Exception as e:
            logger.error(f"Error in evaluation workflow: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def run_complete_workflow(
        self,
        student_name: str,
        student_email: str,
        topics: List[str],
        hours_per_week: int = 10,
        student_answers: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Run the complete certification preparation workflow
        
        Args:
            student_name: Student's name
            student_email: Student's email
            topics: Topics to study
            hours_per_week: Study hours per week
            student_answers: Optional answers for assessment (for demo)
            
        Returns:
            Complete workflow results
        """
        logger.info("="*60)
        logger.info("STARTING COMPLETE CERTIFICATION PREPARATION WORKFLOW")
        logger.info("="*60)
        
        complete_results = {}
        
        # Phase 1: Preparation
        prep_results = await self.prepare_student(
            student_name, student_email, topics, hours_per_week
        )
        complete_results["preparation"] = prep_results
        
        if prep_results["status"] != "success":
            return complete_results
        
        # Phase 2: Assessment
        logger.info("\n" + "="*60)
        logger.info("ASSESSMENT PHASE (Human-in-the-loop: Student confirms readiness)")
        logger.info("="*60)
        
        assessment_results = await self.assess_student(topics)
        complete_results["assessment_generation"] = assessment_results
        
        if assessment_results["status"] != "success":
            return complete_results
        
        # Phase 3: Evaluation (simulate or use provided answers)
        if student_answers is None:
            # Generate random answers for demo
            import random
            num_questions = len(assessment_results["assessment"]["questions"])
            student_answers = [random.randint(0, 3) for _ in range(num_questions)]
            logger.info("(Demo mode: Generated random student answers)")
        
        logger.info("\n" + "="*60)
        logger.info("EVALUATION AND RECOMMENDATION PHASE")
        logger.info("="*60)
        
        eval_results = await self.evaluate_and_recommend(
            assessment_results["assessment"],
            student_answers,
            topics
        )
        complete_results["evaluation"] = eval_results
        
        logger.info("\n" + "="*60)
        logger.info("WORKFLOW COMPLETE")
        logger.info("="*60)
        
        return complete_results
