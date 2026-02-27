"""
Configuration module for the Certification Exam Preparation Multi-Agent System
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Optional

# Load environment variables
load_dotenv()


class AzureConfig(BaseModel):
    """Azure AI Foundry configuration"""
    # Official Foundry SDK 2.x pattern - use PROJECT_ENDPOINT
    project_endpoint: Optional[str] = Field(
        default_factory=lambda: os.getenv("PROJECT_ENDPOINT")
    )
    model_deployment: str = Field(
        default_factory=lambda: os.getenv("MODEL_DEPLOYMENT_NAME", "gpt-4o")
    )
    agent_name: str = Field(
        default_factory=lambda: os.getenv("AGENT_NAME", "CertificationPrepAgent")
    )


class EmailConfig(BaseModel):
    """Email configuration for engagement agent"""
    smtp_server: str = Field(
        default_factory=lambda: os.getenv("SMTP_SERVER", "smtp.gmail.com")
    )
    smtp_port: int = Field(
        default_factory=lambda: int(os.getenv("SMTP_PORT", "587"))
    )
    username: Optional[str] = Field(
        default_factory=lambda: os.getenv("SMTP_USERNAME")
    )
    password: Optional[str] = Field(
        default_factory=lambda: os.getenv("SMTP_PASSWORD")
    )


class AppConfig(BaseModel):
    """Main application configuration"""
    azure: AzureConfig = Field(default_factory=AzureConfig)
    email: EmailConfig = Field(default_factory=EmailConfig)
    
    # Agent configuration
    max_retries: int = 3
    timeout: int = 60
    
    # Assessment configuration
    passing_score: float = 0.7  # 70% to pass
    num_questions: int = 10
    
    # Paths
    project_root: Path = Path(__file__).parent
    data_dir: Path = project_root / "data"
    logs_dir: Path = project_root / "logs"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)


# Global config instance
config = AppConfig()
