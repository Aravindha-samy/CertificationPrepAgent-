"""
Assessment Agent
Generates and evaluates assessments to test student readiness
"""
from typing import Dict, Any, List
from datetime import datetime
from agents.base_agent import BaseAgent
from models import Assessment, AssessmentResult, Question, DifficultyLevel
import json
import random


class AssessmentAgent(BaseAgent):
    """Agent responsible for creating and evaluating assessments"""
    
    def __init__(self):
        instructions = """
        You are an Assessment Specialist for Microsoft certifications.
        
        Your responsibilities:
        1. Generate practice questions based on learning topics
        2. Create assessments that accurately test knowledge
        3. Evaluate student responses
        4. Provide detailed feedback and explanations
        5. Identify areas that need improvement
        
        Question Quality Standards:
        - Clear and unambiguous wording
        - Realistic scenarios matching certification exams
        - Mix of difficulty levels
        - Comprehensive coverage of topics
        - Detailed explanations for each answer
        
        Output Format:
        For generation: Return assessment with questions
        For evaluation: Return results with score, pass/fail, and feedback
        """
        super().__init__(name="AssessmentAgent", instructions=instructions)
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute assessment task (generate or evaluate)
        
        Args:
            input_data: {
                "action": "generate" or "evaluate",
                "topics": [str] (for generate),
                "num_questions": int (for generate),
                "assessment": Assessment (for evaluate),
                "student_answers": [int] (for evaluate)
            }
            
        Returns:
            For generate: {"assessment": Assessment}
            For evaluate: {"result": AssessmentResult}
        """
        action = input_data.get("action", "generate")
        
        if action == "generate":
            return await self._generate_assessment(input_data)
        elif action == "evaluate":
            return await self._evaluate_assessment(input_data)
        else:
            raise ValueError(f"Unknown action: {action}")
    
    async def _generate_assessment(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a new assessment"""
        
        self.log("Generating assessment")
        
        topics = input_data.get("topics", [])
        num_questions = input_data.get("num_questions", 10)
        
        # Extract topic strings
        if topics and isinstance(topics[0], dict):
            topic_names = [t.get("name", "") for t in topics]
        else:
            topic_names = [str(t) for t in topics]
        
        self.log(f"Creating {num_questions} questions for topics: {', '.join(topic_names)}")
        
        try:
            # Generate questions
            questions = await self._create_questions(topic_names, num_questions)
            
            assessment = Assessment(
                questions=questions,
                topic=", ".join(topic_names),
                passing_score=0.7,
                time_limit_minutes=num_questions * 2  # 2 minutes per question
            )
            
            self.log(f"Assessment generated with {len(questions)} questions")
            
            return {
                "assessment": assessment.model_dump(),
                "status": "success"
            }
            
        except Exception as e:
            self.log(f"Error generating assessment: {e}", level="error")
            raise
    
    async def _evaluate_assessment(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate student's assessment"""
        
        self.log("Evaluating assessment")
        
        assessment_data = input_data.get("assessment", {})
        student_answers = input_data.get("student_answers", [])
        
        # Parse assessment
        if isinstance(assessment_data, dict):
            assessment = Assessment(**assessment_data)
        else:
            assessment = assessment_data
        
        self.log(f"Evaluating {len(student_answers)} answers")
        
        try:
            # Calculate score
            correct_count = 0
            for i, answer in enumerate(student_answers):
                if i < len(assessment.questions):
                    if answer == assessment.questions[i].correct_answer_index:
                        correct_count += 1
            
            score = correct_count / len(assessment.questions)
            passed = score >= assessment.passing_score
            
            # Identify weak areas
            areas_to_improve = self._identify_weak_areas(
                assessment.questions,
                student_answers
            )
            
            # Generate feedback
            feedback = self._generate_feedback(score, passed, areas_to_improve)
            
            result = AssessmentResult(
                assessment=assessment,
                student_answers=student_answers,
                score=score,
                passed=passed,
                completed_at=datetime.now(),
                feedback=feedback,
                areas_to_improve=areas_to_improve
            )
            
            self.log(f"Evaluation complete: Score {score:.1%}, {'PASSED' if passed else 'FAILED'}")
            
            return {
                "result": result.model_dump(),
                "status": "success"
            }
            
        except Exception as e:
            self.log(f"Error evaluating assessment: {e}", level="error")
            raise
    
    async def _create_questions(self, topics: List[str], num_questions: int) -> List[Question]:
        """Create assessment questions"""
        
        # In production, use LLM to generate questions
        # For now, use template-based generation
        
        questions = []
        difficulties = [DifficultyLevel.BEGINNER, DifficultyLevel.INTERMEDIATE, DifficultyLevel.ADVANCED]
        
        for i in range(num_questions):
            topic = topics[i % len(topics)]
            difficulty = difficulties[i % len(difficulties)]
            
            # Generate question based on topic
            question = self._generate_sample_question(topic, difficulty, i)
            questions.append(question)
        
        return questions
    
    def _generate_sample_question(self, topic: str, difficulty: DifficultyLevel, index: int) -> Question:
        """Generate a sample question (replace with LLM-based generation)"""
        
        # Sample questions for demonstration
        sample_questions = {
            DifficultyLevel.BEGINNER: {
                "question": f"What is a key concept in {topic}?",
                "options": [
                    f"Core principle of {topic}",
                    f"Unrelated concept to {topic}",
                    f"Advanced feature beyond {topic}",
                    f"Deprecated approach in {topic}"
                ],
                "explanation": f"The first option represents the fundamental concept in {topic}."
            },
            DifficultyLevel.INTERMEDIATE: {
                "question": f"How would you implement {topic} in a real-world scenario?",
                "options": [
                    f"Follow best practices for {topic}",
                    f"Use deprecated methods",
                    f"Ignore {topic} guidelines",
                    f"Only use for testing"
                ],
                "explanation": f"Following best practices ensures proper implementation of {topic}."
            },
            DifficultyLevel.ADVANCED: {
                "question": f"What are the performance implications of {topic}?",
                "options": [
                    f"Optimized performance with proper {topic} configuration",
                    f"Always decreases performance",
                    f"No impact on performance",
                    f"Only affects development time"
                ],
                "explanation": f"Proper configuration of {topic} can optimize performance significantly."
            }
        }
        
        template = sample_questions.get(difficulty, sample_questions[DifficultyLevel.BEGINNER])
        
        return Question(
            question_text=template["question"],
            options=template["options"],
            correct_answer_index=0,  # First option is always correct in samples
            explanation=template["explanation"],
            topic=topic,
            difficulty=difficulty
        )
    
    def _identify_weak_areas(self, questions: List[Question], answers: List[int]) -> List[str]:
        """Identify topics where student needs improvement"""
        
        weak_areas = {}
        
        for i, question in enumerate(questions):
            if i >= len(answers):
                continue
                
            if answers[i] != question.correct_answer_index:
                topic = question.topic
                weak_areas[topic] = weak_areas.get(topic, 0) + 1
        
        # Return topics with 2+ incorrect answers
        return [topic for topic, count in weak_areas.items() if count >= 2]
    
    def _generate_feedback(self, score: float, passed: bool, weak_areas: List[str]) -> str:
        """Generate personalized feedback"""
        
        feedback_parts = []
        
        # Overall performance
        if passed:
            feedback_parts.append(f"🎉 Congratulations! You passed with a score of {score:.1%}.")
        else:
            feedback_parts.append(f"You scored {score:.1%}, which is below the passing threshold of 70%.")
            feedback_parts.append("Don't worry - with focused study, you'll improve!")
        
        # Specific areas
        if weak_areas:
            feedback_parts.append(f"\n📚 Areas to focus on:")
            for area in weak_areas:
                feedback_parts.append(f"  • {area}")
            feedback_parts.append("\nReview these topics and try the assessment again.")
        else:
            feedback_parts.append("\n✅ You demonstrated strong knowledge across all topics!")
        
        # Next steps
        if passed:
            feedback_parts.append("\n🎯 Next step: Schedule your certification exam!")
        else:
            feedback_parts.append("\n🎯 Next step: Review the recommended topics and retake the assessment.")
        
        return "\n".join(feedback_parts)
