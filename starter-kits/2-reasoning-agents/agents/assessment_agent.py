"""
Assessment Agent
Generates and evaluates assessments to test student readiness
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

class AssessmentAgent:
    """Agent responsible for creating and evaluating assessments"""

    def __init__(self):
        self.agent_name = os.environ["AGENT_NAME"]
        self.instructions = """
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

    async def execute(self, input_data):
        """Execute the assessment agent based on action"""
        action = input_data.get("action", "generate")
        
        if action == "generate":
            # Generate assessment
            from loguru import logger
            topics = input_data.get("topics", [])
            num_questions = input_data.get("num_questions", 5)
            
            logger.info(f"📝 Generating assessment with {num_questions} questions...")
            
            # Enhanced question bank with realistic options
            question_templates = {
                "AI": [
                    {
                        "question_text": "What is the primary goal of supervised machine learning?",
                        "options": [
                            "To train models using labeled data to make predictions",
                            "To find patterns in unlabeled data without human input",
                            "To create rules manually for decision making",
                            "To generate synthetic training data automatically"
                        ],
                        "correct_answer": 0,
                        "explanation": "Supervised learning uses labeled training data where the correct outputs are known, allowing the model to learn the relationship between inputs and outputs."
                    },
                    {
                        "question_text": "Which Azure service is used for creating conversational AI experiences?",
                        "options": [
                            "Azure Machine Learning",
                            "Azure Bot Service",
                            "Azure Cognitive Search",
                            "Azure Data Factory"
                        ],
                        "correct_answer": 1,
                        "explanation": "Azure Bot Service provides tools and infrastructure for building intelligent conversational bots."
                    },
                    {
                        "question_text": "What type of AI workload is computer vision?",
                        "options": [
                            "Processing and analyzing images and video",
                            "Understanding and generating human language",
                            "Making predictions from structured data",
                            "Optimizing resource allocation"
                        ],
                        "correct_answer": 0,
                        "explanation": "Computer vision is a field of AI that enables computers to interpret and analyze visual information from images and videos."
                    }
                ],
                "Azure": [
                    {
                        "question_text": "What is the primary benefit of cloud computing?",
                        "options": [
                            "On-demand access to computing resources without upfront investment",
                            "Guaranteed 100% uptime for all applications",
                            "Elimination of all security concerns",
                            "Automatic application development"
                        ],
                        "correct_answer": 0,
                        "explanation": "Cloud computing provides scalable, on-demand access to computing resources with a pay-as-you-go model, reducing upfront capital expenses."
                    },
                    {
                        "question_text": "Which Azure service is best for hosting web applications?",
                        "options": [
                            "Azure Storage",
                            "Azure App Service",
                            "Azure Virtual Network",
                            "Azure Active Directory"
                        ],
                        "correct_answer": 1,
                        "explanation": "Azure App Service is a fully managed platform for building, deploying, and scaling web apps."
                    },
                    {
                        "question_text": "What does the Azure pricing calculator help you estimate?",
                        "options": [
                            "Application performance metrics",
                            "The cost of Azure services for your workload",
                            "Network latency between regions",
                            "User adoption rates"
                        ],
                        "correct_answer": 1,
                        "explanation": "The Azure pricing calculator helps estimate the cost of running your workload on Azure by selecting and configuring the services you plan to use."
                    }
                ],
                "Data": [
                    {
                        "question_text": "What is the key characteristic of relational databases?",
                        "options": [
                            "Data is stored in unstructured JSON documents",
                            "Data is organized in tables with relationships between them",
                            "Data is stored as key-value pairs only",
                            "Data has no predefined schema"
                        ],
                        "correct_answer": 1,
                        "explanation": "Relational databases organize data into tables (relations) with defined schemas and relationships between tables using foreign keys."
                    },
                    {
                        "question_text": "Which Azure service is used for big data analytics?",
                        "options": [
                            "Azure SQL Database",
                            "Azure Synapse Analytics",
                            "Azure Table Storage",
                            "Azure Cache for Redis"
                        ],
                        "correct_answer": 1,
                        "explanation": "Azure Synapse Analytics is a limitless analytics service that brings together data integration, enterprise data warehousing, and big data analytics."
                    },
                    {
                        "question_text": "What type of database is Azure Cosmos DB?",
                        "options": [
                            "Relational database only",
                            "NoSQL database with multiple APIs",
                            "File storage system",
                            "Data warehouse"
                        ],
                        "correct_answer": 1,
                        "explanation": "Azure Cosmos DB is a globally distributed, multi-model NoSQL database that supports multiple APIs including SQL, MongoDB, Cassandra, and more."
                    }
                ],
                "Security": [
                    {
                        "question_text": "What is the principle of least privilege?",
                        "options": [
                            "Give users full administrator access by default",
                            "Grant users only the minimum access needed to perform their job",
                            "Deny all access unless explicitly requested",
                            "Allow all access during business hours only"
                        ],
                        "correct_answer": 1,
                        "explanation": "The principle of least privilege means granting users, processes, or services only the minimum level of access required to perform their functions."
                    }
                ]
            }
            
            # Generate questions by rotating through topics
            questions = []
            topic_question_pools = {}
            
            # Build question pools for each topic
            for key, q_list in question_templates.items():
                for topic in topics:
                    if key.lower() in topic.lower():
                        if topic not in topic_question_pools:
                            topic_question_pools[topic] = []
                        topic_question_pools[topic].extend(q_list)
            
            # If no matching topics found, create generic pool
            if not topic_question_pools:
                for topic in topics:
                    topic_question_pools[topic] = []
            
            logger.debug(f"  → Question pools built for {len(topic_question_pools)} topics")
            
            # Generate requested number of questions
            topics_list = list(topics)
            for i in range(num_questions):
                topic_index = i % len(topics_list)
                current_topic = topics_list[topic_index]
                
                logger.debug(f"  → Generating question {i+1}/{num_questions} for: {current_topic}")
                
                # Get question pool for this topic
                topic_pool = topic_question_pools.get(current_topic, [])
                
                if topic_pool:
                    # Use questions from pool, cycling through them
                    question_index = (i // len(topics_list)) % len(topic_pool)
                    question = topic_pool[question_index].copy()
                    question["topic"] = current_topic
                    questions.append(question)
                    logger.debug(f"    ✓ Added realistic question from pool")
                else:
                    # Fallback generic question
                    questions.append({
                        "question_text": f"Which statement best describes {current_topic}?",
                        "options": [
                            f"A comprehensive approach to understanding {current_topic} concepts and implementations",
                            f"A simple scripting language for {current_topic} automation",
                            f"A legacy system that is no longer used",
                            f"A hardware component for physical servers"
                        ],
                        "correct_answer": 0,
                        "topic": current_topic,
                        "explanation": f"This question tests your conceptual understanding of {current_topic}."
                    })
                    logger.debug(f"    ℹ Added generic question")
            
            logger.info(f"✅ Generated {len(questions)} assessment questions")
            
            assessment = {
                "topic": ", ".join(topics),
                "questions": questions,
                "total_questions": len(questions),
                "passing_score": 0.7
            }
            
            return {"assessment": assessment}
            
        elif action == "evaluate":
            # Evaluate assessment
            assessment = input_data.get("assessment", {})
            student_answers = input_data.get("student_answers", [])
            
            questions = assessment.get("questions", [])
            total_questions = len(questions)
            correct_count = 0
            incorrect_topics = []
            
            for i, answer in enumerate(student_answers):
                if i < len(questions):
                    if answer == questions[i].get("correct_answer"):
                        correct_count += 1
                    else:
                        incorrect_topics.append(questions[i].get("topic", "Unknown"))
            
            score = correct_count / total_questions if total_questions > 0 else 0
            passing_score = assessment.get("passing_score", 0.7)
            passed = score >= passing_score
            
            # Generate detailed feedback
            if passed:
                if score == 1.0:
                    feedback = "Outstanding! You've demonstrated excellent mastery of the material."
                elif score >= 0.85:
                    feedback = "Great work! You have a strong understanding of the topics."
                else:
                    feedback = "Good job! You've passed and shown solid comprehension."
            else:
                if score >= 0.5:
                    feedback = "You're on the right track, but need more practice in some areas."
                else:
                    feedback = "Keep studying! Focus on understanding the core concepts better."
            
            # Identify areas to improve
            areas_to_improve = []
            if not passed and incorrect_topics:
                unique_topics = list(set(incorrect_topics))
                for topic in unique_topics:
                    areas_to_improve.append(f"Review concepts related to {topic}")
                areas_to_improve.append("Practice more questions to reinforce understanding")
                areas_to_improve.append("Review the Microsoft Learn documentation")
            
            result = {
                "score": score,
                "correct_answers": correct_count,
                "total_questions": total_questions,
                "passed": passed,
                "feedback": feedback,
                "areas_to_improve": areas_to_improve,
                "assessment": assessment,
                "incorrect_count": total_questions - correct_count
            }
            
            return {"result": result}
        
        return {}
    
    def create_assessment(self, topics):
        definition = PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            instructions=self.instructions,
        )
        agent_version = project_client.agents.create_version(
            agent_name=self.agent_name,
            definition=definition,
        )
        print(f"Agent version created: {agent_version.version}")
        return f"Assessment created for topics: {', '.join(topics)}"

    def evaluate_assessment(self, answers):
        # Placeholder for evaluation logic
        return f"Evaluation completed for answers: {answers}"

# Example usage
if __name__ == "__main__":
    agent = AssessmentAgent()
    topics = ["Azure Fundamentals", "AI-900"]
    print("Creating assessment...")
    assessment = agent.create_assessment(topics)
    print("Assessment:", assessment)

    answers = {"Q1": "A", "Q2": "B"}
    print("Evaluating assessment...")
    evaluation = agent.evaluate_assessment(answers)
    print("Evaluation:", evaluation)
