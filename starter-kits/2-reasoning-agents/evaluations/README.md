# Evaluations Directory

This directory contains evaluation scripts and metrics for assessing agent performance.

## Overview

Microsoft Foundry provides built-in evaluation capabilities to measure:
- **Quality**: Relevance, coherence, groundedness
- **Safety**: Harmful content detection
- **Performance**: Latency, token usage, cost

## Files

- `evaluation_config.yaml` - Evaluation configuration
- `evaluators.py` - Custom evaluator implementations
- `run_evaluation.py` - Script to run evaluations

## Running Evaluations

### Via Foundry SDK

```python
from evaluations.run_evaluation import evaluate_agent

# Evaluate an agent
results = await evaluate_agent(
    agent_id="learning-path-curator",
    test_cases=[
        {"input": "Azure fundamentals", "expected_topics": ["Azure", "Cloud"]}
    ]
)
```

### Via Foundry Portal

1. Go to https://ai.azure.com
2. Navigate to Evaluate
3. Create evaluation
4. Select agent and test dataset
5. Run evaluation

## Evaluation Metrics

Our system tracks:
- **Accuracy**: Correctness of learning path recommendations
- **Relevance**: How well study plans match student needs
- **Engagement**: Student interaction rates
- **Success Rate**: Percentage of students passing assessments

## References

- [Evaluate generative AI models](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/evaluate-generative-ai-app)
- [Cloud evaluations with Foundry SDK](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/cloud-evaluation)
