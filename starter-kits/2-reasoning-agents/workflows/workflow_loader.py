"""
Workflow Loader and Runner
Utilities for loading and executing Foundry workflows
"""
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from loguru import logger
from foundry_client import foundry_client


class WorkflowLoader:
    """Load and parse workflow YAML files"""
    
    def __init__(self, workflows_dir: Path = None):
        """
        Initialize workflow loader
        
        Args:
            workflows_dir: Directory containing workflow YAML files
        """
        if workflows_dir is None:
            workflows_dir = Path(__file__).parent
        self.workflows_dir = Path(workflows_dir)
    
    def load_workflow(self, workflow_name: str) -> Dict[str, Any]:
        """
        Load a workflow definition from YAML
        
        Args:
            workflow_name: Name of the workflow file (with or without .yaml extension)
            
        Returns:
            Workflow definition dictionary
        """
        # Add .yaml extension if not present
        if not workflow_name.endswith('.yaml'):
            workflow_name = f"{workflow_name}.yaml"
        
        workflow_path = self.workflows_dir / workflow_name
        
        if not workflow_path.exists():
            raise FileNotFoundError(f"Workflow not found: {workflow_path}")
        
        logger.info(f"Loading workflow: {workflow_path}")
        
        with open(workflow_path, 'r', encoding='utf-8') as f:
            workflow_def = yaml.safe_load(f)
        
        logger.info(f"✓ Loaded workflow: {workflow_def.get('name', 'unnamed')}")
        return workflow_def
    
    def list_workflows(self) -> list:
        """List all available workflows"""
        workflow_files = list(self.workflows_dir.glob("*.yaml"))
        return [f.stem for f in workflow_files if f.stem != "README"]


class WorkflowRunner:
    """
    Execute workflows programmatically
    Note: For production, use Foundry Agent Service via SDK
    """
    
    def __init__(self):
        """Initialize workflow runner"""
        self.client = foundry_client
    
    async def run_workflow(
        self,
        workflow_def: Dict[str, Any],
        inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Run a workflow definition
        
        Args:
            workflow_def: Workflow definition from YAML
            inputs: Input variables for the workflow
            
        Returns:
            Workflow execution results
        """
        logger.info(f"Starting workflow: {workflow_def.get('name')}")
        
        # Validate inputs
        required_inputs = self._get_required_inputs(workflow_def)
        missing = [inp for inp in required_inputs if inp not in inputs]
        if missing:
            raise ValueError(f"Missing required inputs: {missing}")
        
        # Execute workflow nodes sequentially
        # In production, use Foundry Agent Service for proper workflow execution
        results = {
            "workflow_name": workflow_def.get("name"),
            "status": "completed",
            "inputs": inputs,
            "outputs": {},
            "execution_trace": []
        }
        
        # Note: This is a simplified runner
        # For production workflows, use the Foundry portal or Agent Service SDK
        logger.info("Note: This is a simplified runner for demonstration")
        logger.info("For production, use Foundry Agent Service via:")
        logger.info("  1. Foundry Portal UI (https://ai.azure.com)")
        logger.info("  2. Foundry Agent Service SDK with workflow definitions")
        
        # Store workflow context
        context = {"inputs": inputs, "variables": {}}
        
        # Process nodes
        nodes = workflow_def.get("nodes", [])
        for node in nodes:
            node_result = await self._execute_node(node, context)
            results["execution_trace"].append(node_result)
            
            # Update context with node outputs
            if "save_output_as" in node and node_result.get("output"):
                context["variables"][node["save_output_as"]] = node_result["output"]
        
        logger.info(f"✓ Workflow completed: {workflow_def.get('name')}")
        return results
    
    async def _execute_node(self, node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single workflow node"""
        node_id = node.get("id")
        node_type = node.get("type")
        
        logger.debug(f"Executing node: {node_id} (type: {node_type})")
        
        # This is a simplified execution
        # Real implementation would call Foundry Agent Service
        
        result = {
            "node_id": node_id,
            "node_type": node_type,
            "status": "completed"
        }
        
        if node_type == "agent":
            # Agent invocation would happen here via Foundry Agent Service
            result["output"] = {"message": f"Agent {node.get('agent_reference')} executed"}
        elif node_type == "condition":
            # Evaluate condition
            result["output"] = {"condition_met": True}
        elif node_type == "human_input":
            # Would wait for human input in production
            result["output"] = {"input_received": "simulated"}
        
        return result
    
    def _get_required_inputs(self, workflow_def: Dict[str, Any]) -> list:
        """Get list of required input variable names"""
        inputs_def = workflow_def.get("inputs", {})
        return [
            name for name, spec in inputs_def.items()
            if spec.get("required", False)
        ]


# Convenience functions
def load_workflow(workflow_name: str) -> Dict[str, Any]:
    """Load a workflow definition"""
    loader = WorkflowLoader()
    return loader.load_workflow(workflow_name)


async def run_workflow(workflow_def: Dict[str, Any], inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Run a workflow"""
    runner = WorkflowRunner()
    return await runner.run_workflow(workflow_def, inputs)
