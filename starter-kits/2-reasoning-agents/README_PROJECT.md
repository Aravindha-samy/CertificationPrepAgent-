# Microsoft Certification Prep - Multi-Agent System

A sophisticated multi-agent AI system built with **Microsoft Foundry** and the **Microsoft Agent Framework** to help students prepare for Microsoft certification exams.

## 🏗️ Architecture

This project implements a multi-agent reasoning system with the following agents:

```
┌─────────────────────────────────────────────────────────────┐
│                     Student Input (Topics)                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │  Learning Path Curator Agent  │
         │  (Finds relevant MS Learn paths)│
         └───────────────┬───────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │  Study Plan Generator Agent   │
         │  (Creates personalized schedule)│
         └───────────────┬───────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │    Engagement Agent           │
         │    (Sets up reminders)        │
         └───────────────┬───────────────┘
                         │
                         ▼
              [Human-in-the-loop]
              Student confirms readiness
                         │
                         ▼
         ┌───────────────────────────────┐
         │    Assessment Agent           │
         │    (Generates & evaluates test)│
         └───────────────┬───────────────┘
                         │
                    ┌────┴────┐
                    │         │
                 Passed    Failed
                    │         │
                    ▼         ▼
         ┌──────────────┐  ┌────────────┐
         │Certification │  │  Re-study  │
         │    Agent     │  │   Loop     │
         └──────────────┘  └────────────┘
```

## 🎯 Features

- **Learning Path Curation**: Automatically finds relevant Microsoft Learn paths based on topics
- **Personalized Study Plans**: Creates realistic, achievable study schedules with milestones
- **Engagement Management**: Sets up reminders and motivational touchpoints
- **Assessment Generation**: Creates practice exams aligned with certification content
- **Automated Evaluation**: Scores assessments and provides detailed feedback
- **Certification Recommendations**: Suggests appropriate Microsoft certifications
- **Human-in-the-Loop**: Includes checkpoints for student decisions
- **Full Observability**: Comprehensive logging and result tracking

## 📦 Project Structure

```
2-reasoning-agents/
├── agents/                     # Individual agent modules
│   ├── __init__.py
│   ├── base_agent.py          # Abstract base class for all agents
│   ├── learning_path_curator.py
│   ├── study_plan_generator.py
│   ├── engagement_agent.py
│   ├── assessment_agent.py
│   └── certification_agent.py
├── data/                       # Data storage (gitignored)
├── logs/                       # Application logs (gitignored)
├── config.py                   # Configuration management
├── models.py                   # Pydantic data models
├── orchestrator.py            # Multi-agent workflow orchestration
├── utils.py                    # Utility functions
├── main.py                     # Main entry point
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore
└── README_PROJECT.md          # This file
```

## 🚀 Quick Start

### 1. Set Up Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Azure Credentials

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Azure AI Project connection string
# Get this from https://ai.azure.com → Your Project → Settings
```

Example `.env`:
```env
AZURE_AI_PROJECT_CONNECTION_STRING=your-connection-string-here
AZURE_AI_MODEL_DEPLOYMENT=gpt-4o
```

### 3. Run the Application

**Interactive Mode** (recommended for first-time users):
```bash
python main.py
```

**Automated Demo Mode** (no user input required):
```bash
python main.py --auto
```

## 💡 Usage Examples

### Interactive Session

```python
# Run main.py and follow the prompts:
# 1. Enter your name and email
# 2. Specify topics (e.g., "Azure, AI, Cloud Computing")
# 3. Set study hours per week
# 4. Review generated study plan
# 5. Take the assessment
# 6. Get certification recommendations
```

### Programmatic Usage

```python
import asyncio
from orchestrator import CertificationPrepOrchestrator

async def main():
    orchestrator = CertificationPrepOrchestrator()
    
    # Create study plan
    results = await orchestrator.prepare_student(
        student_name="John Doe",
        student_email="john@example.com",
        topics=["Azure", "AI"],
        hours_per_week=10
    )
    
    print(results)

asyncio.run(main())
```

## 🧠 Agent Details

### 1. Learning Path Curator Agent
- **Purpose**: Find relevant Microsoft Learn paths
- **Input**: List of topics
- **Output**: Curated learning paths with URLs, durations, and difficulty levels

### 2. Study Plan Generator Agent
- **Purpose**: Create actionable study schedule
- **Input**: Learning paths, available hours/week
- **Output**: Detailed plan with sessions, timeline, and milestones

### 3. Engagement Agent
- **Purpose**: Keep students motivated and on track
- **Input**: Study plan, student contact info
- **Output**: Reminder schedule and engagement plan

### 4. Assessment Agent
- **Purpose**: Test student knowledge
- **Actions**: 
  - Generate practice questions
  - Evaluate student answers
  - Provide detailed feedback
- **Output**: Assessment results with scores and improvement areas

### 5. Certification Agent
- **Purpose**: Recommend appropriate certifications
- **Input**: Topics studied, assessment results
- **Output**: Certification recommendations with exam details

## 🔧 Configuration

All configuration is managed through `config.py` and environment variables:

```python
from config import config

# Azure settings
config.azure.connection_string
config.azure.model_deployment

# Assessment settings
config.passing_score  # Default: 0.7 (70%)
config.num_questions  # Default: 10

# Paths
config.data_dir  # Where results are saved
config.logs_dir  # Where logs are stored
```

## 📊 Data Models

The system uses Pydantic models for type safety and validation:

- `StudentProfile`: Student information and progress tracking
- `StudyTopic`: Topics to study with priority
- `LearningPath`: Microsoft Learn path details
- `StudyPlan`: Complete study schedule
- `StudySession`: Individual study sessions
- `Assessment`: Practice exam with questions
- `Question`: Individual assessment question
- `AssessmentResult`: Evaluation results
- `CertificationRecommendation`: Certification details

## 🔍 Monitoring & Logging

The system provides comprehensive logging:

```python
# Logs are written to:
# - Console (INFO level)
# - logs/app_YYYY-MM-DD.log (DEBUG level)

# Each agent logs its activities:
# [LearningPathCurator] Starting learning path curation
# [StudyPlanGenerator] Creating plan for 3 paths, 10 hrs/week
# [AssessmentAgent] Assessment evaluated: Score 80.0% - PASSED
```

## 📝 Results Storage

All workflow results are saved to JSON files in the `data/` directory:

```json
{
  "student": {
    "name": "Alex Developer",
    "email": "alex@example.com"
  },
  "preparation": { ... },
  "assessment": { ... },
  "evaluation": { ... }
}
```

## 🧪 Testing

The project includes mock responses for development without Azure credentials:

```python
# Agents will use mock responses if Azure is not configured
# This allows you to:
# 1. Test the workflow logic
# 2. Develop new features
# 3. Debug issues
# 4. Run demos

# To test with real Azure AI:
# - Configure .env with valid credentials
# - Agents will automatically use Azure AI services
```

## 🎨 UI/UX Features

- **Rich Console Output**: Colorful, formatted terminal output
- **Interactive Assessment**: Step-by-step question interface
- **Progress Tracking**: Visual feedback during workflow execution
- **Human-in-the-Loop**: Confirmation prompts at key decision points

## 🔐 Security Best Practices

✅ **Implemented**:
- Environment variables for secrets
- `.gitignore` for sensitive files
- No hardcoded credentials
- Secure Azure credential handling

❌ **Never commit**:
- `.env` files
- API keys or connection strings
- Student data
- Test results with PII

## 🚧 Extending the System

### Add a New Agent

```python
from agents.base_agent import BaseAgent

class MyCustomAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="MyAgent",
            instructions="Your system prompt here"
        )
    
    async def execute(self, input_data):
        # Your agent logic
        return {"result": "..."}
```

### Integrate with MCP

```python
# Add MCP server integration
# Example: Microsoft Learn MCP
# See: https://github.com/microsoftdocs/mcp

from mcp_client import MCPClient

class EnhancedCurator(LearningPathCuratorAgent):
    def __init__(self):
        super().__init__()
        self.mcp_client = MCPClient(
            server_url="https://mcp.microsoft.com/learn"
        )
```

## 📚 Resources

- [Microsoft Foundry Documentation](https://learn.microsoft.com/azure/ai-foundry/)
- [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/)
- [Azure AI Python SDK](https://learn.microsoft.com/python/api/overview/azure/ai)
- [Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)

## 🐛 Troubleshooting

### Common Issues

**"ModuleNotFoundError"**
```bash
# Make sure virtual environment is activated
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

**"Azure authentication failed"**
```bash
# Check your .env file has correct connection string
# Verify you're logged into Azure
az login

# Test connection
az account show
```

**"Agent using mock responses"**
- This is expected if Azure credentials are not configured
- Configure `.env` with valid credentials to use real Azure AI
- Mock mode is useful for development and testing

## 🤝 Contributing

This is a competition submission, but you're welcome to fork and extend it:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly  
5. Submit a pull request

## 📄 License

MIT License - See LICENSE file for details

## 🏆 Agents League Competition

This project is submitted for the **Agents League - Battle #2: Reasoning Agents** track.

**Authors**: [Your Name]  
**Date**: February 2026  
**Version**: 1.0.0

---

**Questions?** Join the [Discord community](https://aka.ms/agentsleague/discord) #agentsleague channel
