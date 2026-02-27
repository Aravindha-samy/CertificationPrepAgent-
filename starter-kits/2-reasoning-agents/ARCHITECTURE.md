# Microsoft Foundry Architecture Guide

## Overview

This project follows **Microsoft Foundry (new)** architecture patterns and best practices for building production-ready multi-agent systems.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                   Microsoft Foundry Portal                       │
│                    (https://ai.azure.com)                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ Connection String / Endpoint
                         ▼
         ┌───────────────────────────────────────┐
         │     Foundry Project Client (SDK)      │
         │   - AIProjectClient                   │
         │   - OpenAI-compatible client          │
         │   - Tracing & Monitoring              │
         └───────────────┬───────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌──────────────────┐          ┌──────────────────┐
│  Agent Service   │          │  Workflows       │
│  - Agents        │          │  - Sequential    │
│  - Tools         │          │  - Group Chat    │
│  - Memory        │          │  - Human-in-loop │
└──────────────────┘          └──────────────────┘
         │                               │
         └───────────────┬───────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │    Multi-Agent Orchestrator    │
         │                                │
         │  ┌────────────────────────┐   │
         │  │ Learning Path Curator  │   │
         │  └───────────┬────────────┘   │
         │              ▼                 │
         │  ┌────────────────────────┐   │
         │  │ Study Plan Generator   │   │
         │  └───────────┬────────────┘   │
         │              ▼                 │
         │  ┌────────────────────────┐   │
         │  │  Engagement Agent      │   │  
         │  └───────────┬────────────┘   │
         │              ▼                 │
         │  [Human-in-the-Loop Checkpoint]│
         │              ▼                 │
         │  ┌────────────────────────┐   │
         │  │  Assessment Agent      │   │
         │  └───────────┬────────────┘   │
         │              ▼                 │
         │  ┌────────────────────────┐   │
         │  │ Certification Agent    │   │
         │  └────────────────────────┘   │
         └────────────────────────────────┘
```

## Directory Structure (Foundry-Aligned)

```
2-reasoning-agents/
├── agents/                      # Individual agent implementations
│   ├── base_agent.py           # Base class using Foundry SDK
│   ├── learning_path_curator.py
│   ├── study_plan_generator.py
│   ├── engagement_agent.py
│   ├── assessment_agent.py
│   └── certification_agent.py
│
├── workflows/                   # Workflow definitions (Foundry patterns)
│   ├── sequential_prep_workflow.yaml     # Main workflow
│   ├── workflow_loader.py                # Workflow utilities
│   └── README.md
│
├── evaluations/                 # Agent evaluation scripts
│   ├── run_evaluation.py       # Evaluation runner
│   └── README.md
│
├── tracing/                     # Observability & monitoring
│   ├── tracer.py               # Tracing utilities
│   └── README.md
│
├── tools/                       # Custom tools & MCP servers
│   ├── microsoft_learn_mcp.py  # MS Learn integration
│   └── README.md
│
├── data/                        # Data storage (gitignored)
├── logs/                        # Application logs (gitignored)
│
├── foundry_client.py           # Unified Foundry client (singleton)
├── config.py                   # Configuration management
├── models.py                   # Pydantic data models
├── orchestrator.py             # Multi-agent orchestration
├── utils.py                    # Utility functions
├── main.py                     # Main entry point
│
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
├── .gitignore
├── README.md                   # Challenge README
├── README_PROJECT.md          # Project documentation
└── ARCHITECTURE.md            # This file
```

## Core Components

### 1. Foundry Client (`foundry_client.py`)

**Purpose**: Singleton wrapper for Azure AI Foundry SDK

**Key Features**:
- Initializes `AIProjectClient` with connection string
- Provides access to OpenAI-compatible client
- Enables tracing and observability
- Manages project connections

**Usage**:
```python
from foundry_client import foundry_client

# Get project client
client = foundry_client.project_client

# Get OpenAI client for agents
openai_client = foundry_client.get_openai_client()

# Enable tracing
foundry_client.enable_tracing("my-app")
```

### 2. Agents (`agents/`)

**Architecture Pattern**: Foundry Agent Service

Each agent:
- Inherits from `BaseAgent`
- Uses Foundry SDK for LLM calls
- Implements `execute()` method
- Returns structured JSON outputs
- Supports tool calling

**Agent Types**:
1. **Learning Path Curator** - Finds Microsoft Learn paths
2. **Study Plan Generator** - Creates study schedules
3. **Engagement Agent** - Manages reminders & motivation
4. **Assessment Agent** - Generates & evaluates tests
5. **Certification Agent** - Recommends certifications

### 3. Workflows (`workflows/`)

**Architecture Pattern**: Foundry Workflow Orchestration

**Workflow Types**:
- **Sequential**: Linear agent execution
- **Human-in-the-Loop**: Human approval steps
- **Group Chat**: Dynamic agent selection

**Workflow Definition** (YAML):
```yaml
name: "my-workflow"
nodes:
  - id: "agent1"
    type: "agent"
    agent_reference: "learning-path-curator"
  - id: "human_check"
    type: "human_input"
  - id: "agent2"
    type: "agent"
```

**Execution**:
- **UI Mode**: Import YAML to Foundry portal
- **SDK Mode**: Use `workflow_loader.py`

### 4. Evaluations (`evaluations/`)

**Architecture Pattern**: Foundry Cloud Evaluations

**Metrics**:
- Relevance
- Groundedness  
- Coherence
- Custom metrics

**Usage**:
```python
from evaluations.run_evaluation import evaluate_agent

results = await evaluate_agent(
    agent_name="assessment-agent",
    test_cases=[...]
)
```

### 5. Tracing (`tracing/`)

**Architecture Pattern**: Azure Monitor + OpenTelemetry

**Capabilities**:
- Request/response tracing
- Performance metrics
- Error tracking
- Custom spans

**Usage**:
```python
from tracing.tracer import trace_operation

@trace_operation("my_operation")
async def my_function():
    pass
```

## SDK Usage Patterns

### Project Client (Foundry-specific operations)

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

client = AIProjectClient.from_connection_string(
    conn_str=config.connection_string,
    credential=DefaultAzureCredential()
)

# List connections
connections = client.connections.list()

# Get project properties
props = client.get_project_properties()
```

### OpenAI-Compatible Client (Agents, Models, Evaluations)

```python
# Get from project client
with client.get_openai_client() as openai_client:
    # Use for agents
    response = openai_client.responses.create(
        model="gpt-4o",
        input="Your prompt"
    )
    
    # Use for evaluations
    eval_result = openai_client.evaluations.create(...)
```

## Authentication

**Recommended**: `DefaultAzureCredential`

```python
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
```

**Credential Chain**:
1. Environment variables
2. Managed Identity (Azure)
3. Azure CLI (`az login`)
4. Visual Studio Code
5. Azure PowerShell

## Configuration

### Connection String (Recommended)

```env
AZURE_AI_PROJECT_CONNECTION_STRING=projects/<sub-id>/resourceGroups/<rg>/providers/Microsoft.AI/foundryResources/<name>/projects/<project>
```

Find in: Foundry Portal → Project Settings → Project Properties

### Alternative: Individual Settings

```env
AZURE_SUBSCRIPTION_ID=xxx
AZURE_RESOURCE_GROUP=xxx
AZURE_AI_PROJECT_NAME=xxx
```

## Deployment Options

### 1. Local Development
- Use foundry_client.py
- Test with mock responses
- Iterate quickly

### 2. Foundry Portal (Low-Code)
- Import workflow YAMLs
- Configure agents visually
- Run & monitor in UI

### 3. Foundry Agent Service (Pro-Code)
- Deploy via SDK
- Containerized agents
- Production-ready

### 4. Azure Container Apps
- Deploy full application
- Auto-scaling
- Managed infrastructure

## Best Practices

### ✅ Do

- Use `DefaultAzureCredential` for authentication
- Enable tracing for all production agents
- Run evaluations before deployment
- Use workflows for multi-step processes
- Store secrets in Azure Key Vault
- Implement human-in-the-loop checkpoints
- Version your workflow definitions

### ❌ Don't

- Hardcode API keys or secrets
- Skip evaluation testing
- Deploy without tracing
- Use deprecated SDK versions
- Mix SDK 1.x and 2.x patterns
- Ignore rate limits
- Run production without monitoring

## Monitoring & Observability

### Metrics to Track

1. **Performance**
   - Agent execution time
   - Token usage
   - API latency

2. **Quality**
   - Evaluation scores
   - User satisfaction
   - Success rate

3. **Reliability**
   - Error rate
   - Timeout frequency
   - Retry attempts

### Dashboards

Access in Foundry Portal:
- **Operate** tab → View all AI assets
- **Tracing** → Execution traces
- **Monitoring** → Metrics & alerts

## Security Considerations

### Data Protection

- Use Azure Key Vault for secrets
- Enable network security (VNet)
- Implement RBAC
- Audit access logs

### Responsible AI

- Content safety filters
- Input validation
- Output guardrails
- Bias detection

### Compliance

- GDPR compliance
- Data residency
- Audit trails
- Privacy controls

## Scaling Considerations

### Horizontal Scaling

- Deploy multiple agent instances
- Use Azure Container Apps
- Load balance requests

### Vertical Scaling

- Increase model quota
- Use larger VM sizes
- Optimize token usage

### Cost Optimization

- Monitor token consumption
- Use caching where appropriate
- Batch requests
- Choose appropriate model sizes

## References

- [Microsoft Foundry Documentation](https://learn.microsoft.com/azure/ai-foundry/)
- [Foundry SDK Overview](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/sdk-overview)
- [Build a workflow in Foundry](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/workflow)
- [Agent Framework Overview](https://learn.microsoft.com/agent-framework/)
- [Azure AI Best Practices](https://learn.microsoft.com/azure/architecture/ai-ml/)

---

**Last Updated**: February 26, 2026  
**Foundry Version**: 2.x (preview)  
**SDK Version**: azure-ai-projects>=2.0.0b1
