# 🚀 Getting Started Guide

Complete walkthrough for setting up and running the Microsoft Certification Prep multi-agent system.

## Table of Contents

1. [Quick Start (5 minutes)](#quick-start)
2. [Detailed Setup](#detailed-setup)
3. [Configuration](#configuration)
4. [Running the System](#running-the-system)
5. [Development Workflow](#development-workflow)
6. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# 1. Run the quick start script
python quickstart.py

# 2. Follow the prompts to install dependencies

# 3. Edit .env file with your Azure credentials
# (Open .env in VS Code and add your connection string)

# 4. Verify setup
python setup_check.py

# 5. Run demo
python main.py --auto
```

### Option 2: Manual Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env from template
cp .env.example .env

# 3. Edit .env and add credentials
code .env

# 4. Verify setup
python setup_check.py

# 5. Run application
python main.py
```

---

## Detailed Setup

### Step 1: Prerequisites

✅ **Python 3.10+**
```bash
python --version
# Should show: Python 3.10.x or higher
```

✅ **Azure Account**
- Sign up: https://azure.microsoft.com/free
- Get $200 free credit

✅ **Visual Studio Code** (recommended)
- Download: https://code.visualstudio.com

### Step 2: Create Azure AI Foundry Project

1. **Go to Azure AI Foundry Portal**
   - Navigate to: https://ai.azure.com
   - Sign in with your Azure account

2. **Create a New Project**
   - Click "New Project"
   - Project name: `cert-prep-agents`
   - Region: Choose nearest (e.g., `eastus2`)
   - Click "Create"

3. **Get Connection String**
   - In your project, click "Settings" (⚙️ icon)
   - Go to "Project Properties"
   - Copy the **Connection String**
   - It looks like:
     ```
     projects/<subscription-id>/resourceGroups/<rg-name>/providers/Microsoft.AI/foundryResources/<resource-name>/projects/<project-name>
     ```

4. **Deploy a Model**
   - Go to "Deployments" tab
   - Click "Deploy model"
   - Choose `gpt-4o` or `gpt-4o-mini`
   - Deployment name: `gpt-4o`
   - Click "Deploy"
   - Copy the **deployment name**

### Step 3: Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

**Expected packages:**
- `azure-ai-projects>=2.0.0b1` - Foundry SDK
- `azure-identity` - Authentication
- `pydantic` - Data validation
- `rich` - Terminal UI
- `loguru` - Logging
- `opentelemetry-*` - Tracing
- `azure-ai-evaluation` - Evaluations

### Step 4: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env file
code .env  # or use any text editor
```

**Required settings:**
```env
# Azure AI Foundry Connection String (from Step 2.3)
AZURE_AI_PROJECT_CONNECTION_STRING=projects/<your-connection-string>

# Model Deployment Name (from Step 2.4)
AZURE_AI_MODEL_DEPLOYMENT=gpt-4o
```

**Optional settings:**
```env
# Email (for engagement agent reminders)
EMAIL_ENABLED=false
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Step 5: Verify Setup

```bash
python setup_check.py
```

**Expected output:**
```
✓ Python 3.10+
✓ data/ directory exists
✓ logs/ directory exists
✓ .env file exists
✓ AZURE_AI_PROJECT_CONNECTION_STRING configured
✓ Dependencies installed
✓ Azure credentials valid

🎉 Setup complete! Ready to run.
```

---

## Configuration

### Environment Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `AZURE_AI_PROJECT_CONNECTION_STRING` | Yes | Foundry project connection | `projects/xxx/...` |
| `AZURE_AI_MODEL_DEPLOYMENT` | Yes | Model deployment name | `gpt-4o` |
| `EMAIL_ENABLED` | No | Enable email notifications | `false` |
| `SMTP_SERVER` | No* | Email server | `smtp.gmail.com` |
| `SMTP_PORT` | No* | Email port | `587` |
| `SMTP_USERNAME` | No* | Email username | `user@gmail.com` |
| `SMTP_PASSWORD` | No* | Email app password | `****` |

\* Required only if `EMAIL_ENABLED=true`

### Alternative: Individual Settings

Instead of connection string, you can use:

```env
AZURE_SUBSCRIPTION_ID=your-subscription-id
AZURE_RESOURCE_GROUP=your-resource-group
AZURE_AI_PROJECT_NAME=your-project-name
AZURE_AI_MODEL_DEPLOYMENT=gpt-4o
```

### Authentication Methods

The system uses `DefaultAzureCredential`, which tries:

1. **Environment variables** (if using individual settings)
2. **Managed Identity** (when deployed to Azure)
3. **Azure CLI** - Run `az login` first
4. **Visual Studio Code** - Sign in to Azure extension
5. **Azure PowerShell**

**Recommended for local development:**
```bash
# Install Azure CLI
# https://learn.microsoft.com/cli/azure/install-azure-cli

# Login
az login

# Set subscription (if you have multiple)
az account set --subscription <subscription-id>
```

---

## Running the System

### Mode 1: Interactive Mode (Default)

Ask questions and interact with the system:

```bash
python main.py
```

**Example interaction:**
```
Welcome to Microsoft Certification Prep!

What topics would you like to study? 
> Azure AI, Machine Learning

How many hours per week can you dedicate?
> 10

(System generates personalized study plan...)
```

### Mode 2: Automated Demo

Runs with pre-configured inputs (no user interaction):

```bash
python main.py --auto
```

**Good for:**
- Testing the system
- Demonstrating functionality
- CI/CD validation

### Running Specific Components

**Test a single agent:**
```bash
python -c "
from agents.learning_path_curator import LearningPathCurator
from models import StudyTopic

agent = LearningPathCurator()
result = agent.execute([
    StudyTopic(topic='Azure AI', priority='high')
])
print(result)
"
```

**Run workflow:**
```bash
python -c "
from workflows import load_workflow, run_workflow

workflow = load_workflow('workflows/sequential_prep_workflow.yaml')
result = run_workflow(workflow, {'topics': ['Azure AI']})
print(result)
"
```

**Run evaluation:**
```bash
python evaluations/run_evaluation.py
```

---

## Development Workflow

### Project Structure
```
2-reasoning-agents/
├── agents/                 # Agent implementations
├── workflows/              # Workflow definitions
├── evaluations/            # Evaluation scripts
├── tracing/                # Observability
├── tools/                  # Custom tools & MCP
├── data/                   # Data storage (gitignored)
├── logs/                   # Application logs (gitignored)
├── foundry_client.py       # Foundry SDK client
├── config.py              # Configuration
├── models.py              # Data models
├── orchestrator.py        # Multi-agent orchestration
├── main.py                # Entry point
└── utils.py               # Utilities
```

### Development Cycle

1. **Make changes** to agents, workflows, or config
2. **Test locally** with mock data
   ```bash
   python main.py --auto
   ```
3. **Run evaluations**
   ```bash
   python evaluations/run_evaluation.py
   ```
4. **Check errors**
   ```bash
   python setup_check.py
   ```
5. **Deploy to Foundry** (optional)
   - Import workflow YAML to Foundry portal
   - Or deploy via SDK

### Adding a New Agent

1. **Create agent file**: `agents/my_agent.py`
   ```python
   from agents.base_agent import BaseAgent
   from models import StudyPlan
   
   class MyAgent(BaseAgent):
       def __init__(self):
           super().__init__(
               name="my-agent",
               instructions="What this agent does..."
           )
       
       def execute(self, input_data):
           # Agent logic
           return result
   ```

2. **Register in orchestrator**: `orchestrator.py`
   ```python
   from agents.my_agent import MyAgent
   
   self.my_agent = MyAgent()
   ```

3. **Add to workflow**: `workflows/sequential_prep_workflow.yaml`
   ```yaml
   - id: my_agent_node
     type: agent
     agent_reference: my-agent
   ```

4. **Test**
   ```bash
   python main.py --auto
   ```

### Debugging

**Enable verbose logging:**
```python
# In config.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**View traces:**
- Enable tracing in `foundry_client.py`
- View in Azure Portal → Application Insights
- Or Foundry Portal → Tracing tab

**Check logs:**
```bash
# Logs are in logs/ directory
tail -f logs/app.log
```

---

## Troubleshooting

### Issue: "Module not found" error

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install specific package
pip install azure-ai-projects
```

### Issue: "Azure credentials not configured"

**Solutions:**

1. **Check .env file exists**
   ```bash
   ls -la .env
   ```

2. **Verify connection string**
   - Should start with `projects/`
   - No quotes or spaces
   - No newlines

3. **Authenticate with Azure CLI**
   ```bash
   az login
   az account show
   ```

### Issue: "Model deployment not found"

**Solution:**
1. Go to Foundry portal (https://ai.azure.com)
2. Check "Deployments" tab
3. Verify deployment name matches `.env`
4. Deploy model if missing

### Issue: System runs in "mock mode"

**This is normal** if:
- No Azure credentials configured
- Testing functionality
- Developing offline

**To use real Azure:**
1. Configure `.env` with connection string
2. Verify: `python setup_check.py`
3. Run: `python main.py`

### Issue: "Rate limit exceeded"

**Solution:**
1. Check quota in Foundry portal
2. Request quota increase
3. Add retry logic
4. Use smaller model (e.g., `gpt-4o-mini`)

### Issue: Workflow fails

**Debug steps:**
1. Check logs in `logs/`
2. Verify agent names match workflow
3. Test individual agents
4. Enable tracing

### Getting Help

- **Documentation**: [README_PROJECT.md](README_PROJECT.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Discord**: https://aka.ms/agentsleague/discord
- **GitHub Issues**: Create issue in repository

---

## Next Steps

✅ **Setup complete!** Now you can:

1. **Explore the code**
   - Read [README_PROJECT.md](README_PROJECT.md)
   - Study [ARCHITECTURE.md](ARCHITECTURE.md)
   - Review agent implementations

2. **Customize for your needs**
   - Add custom agents
   - Modify workflows
   - Integrate your data

3. **Deploy to production**
   - Import workflows to Foundry portal
   - Enable monitoring
   - Scale with Container Apps

4. **Submit to Agents League**
   - Follow submission guidelines
   - Document your solution
   - Share on Discord

**Happy building! 🚀**
