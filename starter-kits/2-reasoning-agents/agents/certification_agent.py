"""
Certification Recommendation Agent
Recommends relevant Microsoft certifications based on student performance
"""
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models import CertificationRecommendation, AssessmentResult
import json


class CertificationAgent(BaseAgent):
    """Agent responsible for recommending appropriate certifications"""
    
    def __init__(self):
        instructions = """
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
        super().__init__(name="CertificationAgent", instructions=instructions)
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recommend certifications based on student's profile
        
        Args:
            input_data: {
                "topics": [str],
                "assessment_result": AssessmentResult (optional),
                "passed": bool
            }
            
        Returns:
            {
                "recommendations": [CertificationRecommendation],
                "primary_recommendation": CertificationRecommendation,
                "status": str
            }
        """
        self.log("Generating certification recommendations")
        
        topics = input_data.get("topics", [])
        passed = input_data.get("passed", False)
        assessment_result_data = input_data.get("assessment_result")
        
        # Parse assessment result if provided
        assessment_result = None
        if assessment_result_data:
            if isinstance(assessment_result_data, dict):
                assessment_result = AssessmentResult(**assessment_result_data)
            else:
                assessment_result = assessment_result_data
        
        # Extract topic names
        if topics and isinstance(topics[0], dict):
            topic_names = [t.get("name", "") for t in topics]
        else:
            topic_names = [str(t) for t in topics]
        
        self.log(f"Analyzing topics: {', '.join(topic_names)}")
        
        try:
            # Generate recommendations
            recommendations = self._generate_recommendations(
                topic_names,
                passed,
                assessment_result
            )
            
            primary = recommendations[0] if recommendations else None
            
            self.log(f"Generated {len(recommendations)} certification recommendations")
            
            return {
                "recommendations": [rec.model_dump() for rec in recommendations],
                "primary_recommendation": primary.model_dump() if primary else None,
                "status": "success",
                "message": f"Found {len(recommendations)} suitable certifications"
            }
            
        except Exception as e:
            self.log(f"Error generating recommendations: {e}", level="error")
            raise
    
    def _generate_recommendations(
        self,
        topics: List[str],
        passed: bool,
        assessment_result: AssessmentResult = None
    ) -> List[CertificationRecommendation]:
        """Generate certification recommendations"""
        
        # Map topics to certifications
        cert_mapping = self._get_certification_mapping()
        
        recommendations = []
        
        for topic in topics:
            topic_lower = topic.lower()
            
            # Find matching certifications
            for cert_info in cert_mapping:
                if any(keyword in topic_lower for keyword in cert_info["keywords"]):
                    # Adjust recommendation based on assessment
                    if assessment_result and not passed:
                        # Suggest foundational cert if student didn't pass
                        if "fundamental" in cert_info["certification_name"].lower():
                            recommendations.append(cert_info["recommendation"])
                    else:
                        recommendations.append(cert_info["recommendation"])
        
        # Remove duplicates
        unique_recommendations = []
        seen_codes = set()
        for rec in recommendations:
            if rec.certification_code not in seen_codes:
                unique_recommendations.append(rec)
                seen_codes.add(rec.certification_code)
        
        # Sort by level (fundamentals first)
        unique_recommendations.sort(
            key=lambda x: 0 if "fundamentals" in x.certification_name.lower() else 1
        )
        
        return unique_recommendations[:3]  # Return top 3
    
    def _get_certification_mapping(self) -> List[Dict[str, Any]]:
        """Get mapping of topics to certifications"""
        
        return [
            {
                "keywords": ["azure", "cloud", "fundamentals"],
                "recommendation": CertificationRecommendation(
                    certification_name="Microsoft Certified: Azure Fundamentals",
                    certification_code="AZ-900",
                    url="https://learn.microsoft.com/certifications/azure-fundamentals/",
                    prerequisites=[],
                    exam_cost=99.0,
                    recommended_preparation_hours=20.0,
                    next_steps=[
                        "Complete Azure Fundamentals learning path",
                        "Practice with official practice assessments",
                        "Schedule exam at Pearson VUE",
                        "Join Azure community for tips and support"
                    ]
                )
            },
            {
                "keywords": ["ai", "artificial intelligence", "machine learning"],
                "recommendation": CertificationRecommendation(
                    certification_name="Microsoft Certified: Azure AI Fundamentals",
                    certification_code="AI-900",
                    url="https://learn.microsoft.com/certifications/azure-ai-fundamentals/",
                    prerequisites=[],
                    exam_cost=99.0,
                    recommended_preparation_hours=24.0,
                    next_steps=[
                        "Complete Azure AI Fundamentals learning path",
                        "Explore Azure AI services hands-on",
                        "Practice with sample questions",
                        "Schedule exam when ready"
                    ]
                )
            },
            {
                "keywords": ["developer", "development", "app service", "functions"],
                "recommendation": CertificationRecommendation(
                    certification_name="Microsoft Certified: Azure Developer Associate",
                    certification_code="AZ-204",
                    url="https://learn.microsoft.com/certifications/azure-developer/",
                    prerequisites=["Basic Azure knowledge recommended"],
                    exam_cost=165.0,
                    recommended_preparation_hours=40.0,
                    next_steps=[
                        "Complete Azure Developer learning paths",
                        "Build sample applications on Azure",
                        "Review official study guide",
                        "Take practice exams",
                        "Schedule exam when consistently scoring 80%+"
                    ]
                )
            },
            {
                "keywords": ["data", "analytics", "database"],
                "recommendation": CertificationRecommendation(
                    certification_name="Microsoft Certified: Azure Data Fundamentals",
                    certification_code="DP-900",
                    url="https://learn.microsoft.com/certifications/azure-data-fundamentals/",
                    prerequisites=[],
                    exam_cost=99.0,
                    recommended_preparation_hours=20.0,
                    next_steps=[
                        "Complete Azure Data Fundamentals learning path",
                        "Explore data services in Azure",
                        "Practice with official assessments",
                        "Schedule certification exam"
                    ]
                )
            },
            {
                "keywords": ["security", "compliance", "identity"],
                "recommendation": CertificationRecommendation(
                    certification_name="Microsoft Certified: Security, Compliance, and Identity Fundamentals",
                    certification_code="SC-900",
                    url="https://learn.microsoft.com/certifications/security-compliance-and-identity-fundamentals/",
                    prerequisites=[],
                    exam_cost=99.0,
                    recommended_preparation_hours=18.0,
                    next_steps=[
                        "Complete Security Fundamentals learning path",
                        "Understand Microsoft security solutions",
                        "Practice scenario-based questions",
                        "Schedule exam"
                    ]
                )
            }
        ]
