# Workflows Directory

This directory contains workflow definitions for orchestrating multiple agents.

## Workflow Types

Microsoft Foundry supports three main workflow patterns:

1. **Sequential** - Agents execute in a predefined order
2. **Human-in-the-Loop** - Includes human approval/input steps  
3. **Group Chat** - Dynamic agent selection based on context

## Files

- `sequential_prep_workflow.yaml` - Main certification prep workflow
- `assessment_workflow.yaml` - Assessment generation and evaluation workflow
- `workflow_loader.py` - Python utilities for loading and running workflows

## Usage

### Via Foundry Portal (Low-Code)

1. Go to https://ai.azure.com
2. Navigate to Build > Workflows
3. Import YAML files from this directory
4. Configure agents and run

### Via SDK (Pro-Code)

```python
from workflows.workflow_loader import load_workflow, run_workflow

# Load workflow definition
workflow = load_workflow("sequential_prep_workflow.yaml")

# Run workflow
result = await run_workflow(workflow, inputs={"topics": ["Azure", "AI"]})
```

## Workflow Structure

Each workflow YAML contains:
- Nodes (agent invocations, logic, data transformations)
- Transitions (flow between nodes)
- Variables (data passed between nodes)
- Conditions (if/else branching logic)

## References

- [Build a workflow in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/workflow?view=foundry)
- [Workflow orchestration patterns](https://learn.microsoft.com/en-us/agent-framework/user-guide/workflows/orchestrations/overview)
