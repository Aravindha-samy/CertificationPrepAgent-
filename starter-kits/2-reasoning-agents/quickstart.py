#!/usr/bin/env python3
"""
Quick Start Setup Script
Automates initial setup for the Microsoft Certification Prep multi-agent system
"""
import os
import sys
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


def print_header():
    """Print welcome header"""
    console.print(Panel.fit(
        "[bold cyan]Microsoft Certification Prep - Multi-Agent System[/bold cyan]\n"
        "[dim]Powered by Microsoft Foundry & Azure AI[/dim]",
        border_style="cyan"
    ))


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        console.print("[red]❌ Python 3.10+ required[/red]")
        console.print(f"[yellow]Current: {version.major}.{version.minor}.{version.micro}[/yellow]")
        return False
    console.print(f"[green]✅ Python {version.major}.{version.minor}.{version.micro}[/green]")
    return True


def create_directories():
    """Create required directories"""
    dirs = ["data", "logs"]
    for dir_name in dirs:
        path = Path(dir_name)
        if not path.exists():
            path.mkdir(parents=True)
            console.print(f"[green]✅ Created {dir_name}/[/green]")
        else:
            console.print(f"[dim]✓ {dir_name}/ exists[/dim]")
    return True


def check_env_file():
    """Check if .env file exists"""
    env_path = Path(".env")
    example_path = Path(".env.example")
    
    if env_path.exists():
        console.print("[green]✅ .env file exists[/green]")
        return True
    else:
        console.print("[yellow]⚠️  .env file not found[/yellow]")
        
        if example_path.exists():
            console.print("[cyan]Creating .env from .env.example...[/cyan]")
            try:
                with open(example_path, "r") as src:
                    content = src.read()
                with open(env_path, "w") as dst:
                    dst.write(content)
                console.print("[green]✅ Created .env file[/green]")
                console.print("[yellow]⚠️  Please edit .env and add your Azure credentials[/yellow]")
                return True
            except Exception as e:
                console.print(f"[red]❌ Failed to create .env: {e}[/red]")
                return False
        else:
            console.print("[red]❌ .env.example not found[/red]")
            return False


def install_dependencies():
    """Install Python dependencies"""
    console.print("\n[cyan]Installing dependencies...[/cyan]")
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Installing packages...", total=None)
            
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                console.print("[green]✅ Dependencies installed[/green]")
                return True
            else:
                console.print(f"[red]❌ Installation failed:[/red]")
                console.print(result.stderr)
                return False
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        return False


def display_next_steps():
    """Display next steps for user"""
    console.print("\n")
    console.print(Panel(
        "[bold green]Setup Complete! 🎉[/bold green]\n\n"
        "[bold]Next Steps:[/bold]\n\n"
        "1. [cyan]Configure Azure Credentials[/cyan]\n"
        "   • Edit [yellow].env[/yellow] file\n"
        "   • Add your [yellow]AZURE_AI_PROJECT_CONNECTION_STRING[/yellow]\n"
        "   • Get it from: https://ai.azure.com → Project Settings\n\n"
        "2. [cyan]Verify Setup[/cyan]\n"
        "   • Run: [yellow]python setup_check.py[/yellow]\n\n"
        "3. [cyan]Test the System[/cyan]\n"
        "   • Mock mode: [yellow]python main.py --auto[/yellow]\n"
        "   • Interactive: [yellow]python main.py[/yellow]\n\n"
        "4. [cyan]Learn More[/cyan]\n"
        "   • Read: [yellow]README_PROJECT.md[/yellow]\n"
        "   • Architecture: [yellow]ARCHITECTURE.md[/yellow]",
        title="🚀 Ready to Go!",
        border_style="green"
    ))


def main():
    """Main setup function"""
    print_header()
    console.print("\n[bold]Running setup checks...[/bold]\n")
    
    # Run checks
    checks = [
        ("Python version", check_python_version),
        ("Directories", create_directories),
        ("Environment file", check_env_file),
    ]
    
    all_passed = True
    for name, check_func in checks:
        console.print(f"\n[bold]{name}:[/bold]")
        if not check_func():
            all_passed = False
    
    if not all_passed:
        console.print("\n[red]❌ Some checks failed. Please fix the issues above.[/red]")
        return 1
    
    # Ask about dependency installation
    console.print("\n")
    install = console.input("[bold]Install Python dependencies? (y/n): [/bold]").lower()
    
    if install == 'y':
        if not install_dependencies():
            console.print("\n[yellow]⚠️  Dependency installation failed, but you can try manually:[/yellow]")
            console.print("[cyan]pip install -r requirements.txt[/cyan]")
    
    # Show next steps
    display_next_steps()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
