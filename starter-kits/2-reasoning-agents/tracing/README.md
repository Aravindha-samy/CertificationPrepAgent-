# Tracing and Observability

This directory contains tracing and observability utilities for monitoring agent performance.

## Overview

Microsoft Foundry provides built-in tracing capabilities using Azure Monitor and OpenTelemetry.

## Features

- **Application Insights Integration**: Automatic telemetry collection
- **Trace Visualization**: View agent interactions in Foundry portal
- **Performance Metrics**: Monitor latency, token usage, errors
- **Custom Spans**: Add custom instrumentation

## Usage

### Enable Tracing

```python
from foundry_client import foundry_client

# Enable tracing (done automatically in foundry_client.py)
foundry_client.enable_tracing("certification-prep")
```

### Add Custom Spans

```python
from tracing.tracer import trace_operation

@trace_operation("learning_path_curation")
async def curate_paths(topics):
    # Your code here
    pass
```

### View Traces

1. Go to https://ai.azure.com
2. Navigate to your project
3. Click on "Tracing" or "Monitoring"
4. View agent execution traces

## Metrics Tracked

- **Request Duration**: How long each agent call takes
- **Token Usage**: Input/output tokens per request
- **Error Rate**: Percentage of failed requests
- **Agent Handoffs**: Transitions between agents
- **User Interactions**: Human-in-the-loop events

## References

- [Enable app tracing](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/trace-application)
- [Monitor agents dashboard](https://learn.microsoft.com/en-us/azure/ai-foundry/observability/how-to/how-to-monitor-agents-dashboard)
