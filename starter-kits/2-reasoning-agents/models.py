"""
Data models for the multi-agent certification preparation system
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum


class DifficultyLevel(str, Enum):
    """Question difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class StudyTopic(BaseModel):
    """A topic the student wants to study"""
    name: str
    description: Optional[str] = None
    priority: int = Field(default=1, ge=1, le=5)  # 1=low, 5=high


class LearningPath(BaseModel):
    """A Microsoft Learn learning path recommendation"""
    title: str
    url: str
    duration_hours: float
    topics_covered: List[str]
    difficulty: DifficultyLevel
    description: Optional[str] = None


class StudySession(BaseModel):
    """A scheduled study session"""
    date: date
    topics: List[str]
    duration_minutes: int
    completed: bool = False


class StudyPlan(BaseModel):
    """A complete study plan for the student"""
    learning_paths: List[LearningPath]
    sessions: List[StudySession]
    start_date: date
    target_completion_date: date
    total_hours: float
    milestones: List[str] = Field(default_factory=list)


class Question(BaseModel):
    """An assessment question"""
    question_text: str
    options: List[str]
    correct_answer_index: int
    explanation: str
    topic: str
    difficulty: DifficultyLevel


class Assessment(BaseModel):
    """A complete assessment"""
    questions: List[Question]
    topic: str
    passing_score: float = 0.7
    time_limit_minutes: Optional[int] = None


class AssessmentResult(BaseModel):
    """Results from taking an assessment"""
    assessment: Assessment
    student_answers: List[int]
    score: float
    passed: bool
    completed_at: datetime
    feedback: str
    areas_to_improve: List[str] = Field(default_factory=list)


class CertificationRecommendation(BaseModel):
    """A Microsoft certification recommendation"""
    certification_name: str
    certification_code: str
    url: str
    prerequisites: List[str] = Field(default_factory=list)
    exam_cost: Optional[float] = None
    recommended_preparation_hours: Optional[float] = None
    next_steps: List[str] = Field(default_factory=list)


class StudentProfile(BaseModel):
    """Student profile to track progress"""
    name: str
    email: str
    topics_of_interest: List[StudyTopic]
    current_plan: Optional[StudyPlan] = None
    assessments_taken: List[AssessmentResult] = Field(default_factory=list)
    certifications_recommended: List[CertificationRecommendation] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)
