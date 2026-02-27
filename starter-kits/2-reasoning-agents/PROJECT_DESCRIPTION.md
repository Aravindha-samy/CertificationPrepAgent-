# Project Description

## Certification Exam Preparation Multi-Agent System

A multi-agent AI system built with **Microsoft Foundry (Azure AI)** that helps students prepare for Microsoft certifications through intelligent, coordinated AI agents.

---

## Overview

This is a **Battle #2 - Reasoning Agents** starter kit for the Agents League hackathon. It demonstrates how to build production-ready multi-agent systems using Azure AI Foundry SDK patterns.

---

## What It Does

The system orchestrates 5 specialized AI agents in a sequential workflow:

| Agent | Role |
|-------|------|
| **Learning Path Curator** | Discovers and recommends relevant Microsoft Learn modules and paths |
| **Study Plan Generator** | Creates personalized, time-boxed study schedules |
| **Engagement Agent** | Sets up reminders, tracks progress, and provides motivation |
| **Assessment Agent** | Generates practice tests and evaluates student responses |
| **Certification Agent** | Recommends appropriate certifications based on readiness scores |

---

## Workflow

```
Student Topics → Learning Paths → Study Plan → Engagement Setup
                                                    ↓
                         ← Retry (if failed)    Assessment
                                                    ↓
                                            Certification Recommendation (if passed)
```

---

## Key Features

- **Sequential workflow orchestration** with retry loops
- **Human-in-the-loop checkpoints** for student confirmation
- **YAML-based workflow definitions** (importable to Foundry portal)
- **Microsoft Learn MCP integration** for real learning content
- **Built-in evaluation framework** for agent quality metrics
- **Tracing & observability** for debugging and monitoring

---

## Key Technologies Used

| Technology | Purpose |
|------------|---------|
| **Azure AI Foundry SDK** | `AIProjectClient` for connecting to Azure AI projects and orchestrating agents |
| **Azure OpenAI** | GPT-4o model for LLM reasoning and natural language processing |
| **Python 3.10+** | Core programming language |
| **Pydantic** | Data validation and structured model definitions |
| **Loguru** | Structured logging and debugging |
| **YAML** | Workflow definitions (sequential, human-in-the-loop patterns) |
| **MCP (Model Context Protocol)** | Microsoft Learn integration for fetching real learning content |
| **Azure Identity** | `DefaultAzureCredential` for secure authentication |
| **dotenv** | Environment variable management |
| **asyncio** | Asynchronous agent execution |

---

## Quick Setup Summary

```bash
# 1. Clone and navigate
git clone https://github.com/YOUR-USERNAME/agentsleague.git
cd agentsleague/starter-kits/2-reasoning-agents

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
# Create .env file with:
PROJECT_ENDPOINT=your-foundry-project-endpoint
MODEL_DEPLOYMENT_NAME=gpt-4o

# 5. Run the app
python main.py
```

---

## Technical Highlights

- **Modular Agent Architecture** – Each agent inherits from `BaseAgent` with a clean `execute()` interface
- **Singleton Foundry Client** – Centralized `AIProjectClient` management for efficient resource usage
- **Structured Outputs** – All agents return validated Pydantic models (JSON-serializable)
- **Async-First Design** – Full async/await support for concurrent agent operations
- **Retry Logic with Feedback Loop** – Failed assessments trigger re-learning with focused topics
- **Human-in-the-Loop Checkpoints** – Workflow pauses for student confirmation before assessments
- **MCP Tool Integration** – Real-time Microsoft Learn content fetching via Model Context Protocol
- **YAML Workflow Definitions** – Declarative workflows portable to Azure AI Foundry portal

---

## Challenges & Learnings

| Challenge | Solution/Learning |
|-----------|-------------------|
| **Azure Free Tier Limits** | Implemented mock mode fallback when quota exceeded |
| **Agent Coordination** | Used orchestrator pattern with clear input/output contracts |
| **Structured LLM Outputs** | Enforced JSON schema in prompts + Pydantic validation |
| **Error Handling** | Added graceful degradation with Loguru logging |
| **Workflow Complexity** | Separated YAML definitions from Python execution logic |
| **Testing Agents** | Built evaluation framework with relevance/coherence metrics |

---

## App Name

**CertificationPrepAgent**
