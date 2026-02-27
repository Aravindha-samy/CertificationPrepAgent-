"""
Utility functions for the certification preparation system
"""
import json
from typing import Any, Dict
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress
from models import StudyPlan, Assessment, AssessmentResult, CertificationRecommendation

console = Console()


def print_header(title: str):
    """Print a formatted header"""
    console.print(f"\n[bold cyan]{'='*60}[/bold cyan]")
    console.print(f"[bold cyan]{title.center(60)}[/bold cyan]")
    console.print(f"[bold cyan]{'='*60}[/bold cyan]\n")


def print_study_plan(study_plan: Dict[str, Any]):
    """Print study plan in a formatted way"""
    console.print(Panel.fit(
        "[bold green]📚 Your Personalized Study Plan[/bold green]",
        border_style="green"
    ))
    
    # Timeline
    start = study_plan["start_date"]
    end = study_plan["target_completion_date"]
    total_hours = study_plan["total_hours"]
    
    console.print(f"\n[bold]Timeline:[/bold] {start} → {end}")
    console.print(f"[bold]Total Study Hours:[/bold] {total_hours:.1f} hours")
    console.print(f"[bold]Number of Sessions:[/bold] {len(study_plan['sessions'])}")
    
    # Learning Paths
    console.print("\n[bold]📖 Learning Paths:[/bold]")
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Path", style="cyan")
    table.add_column("Duration", justify="right")
    table.add_column("Difficulty", justify="center")
    
    for path in study_plan["learning_paths"]:
        table.add_row(
            path["title"],
            f"{path['duration_hours']:.1f}h",
            path["difficulty"]
        )
    
    console.print(table)
    
    # Milestones
    console.print("\n[bold]🎯 Milestones:[/bold]")
    for i, milestone in enumerate(study_plan["milestones"], 1):
        console.print(f"  {i}. {milestone}")


def print_assessment_summary(assessment: Dict[str, Any]):
    """Print assessment summary"""
    console.print(Panel.fit(
        "[bold blue]📝 Assessment Ready[/bold blue]",
        border_style="blue"
    ))
    
    console.print(f"\n[bold]Topic:[/bold] {assessment['topic']}")
    console.print(f"[bold]Questions:[/bold] {len(assessment['questions'])}")
    console.print(f"[bold]Time Limit:[/bold] {assessment.get('time_limit_minutes', 'N/A')} minutes")
    console.print(f"[bold]Passing Score:[/bold] {assessment['passing_score']*100:.0f}%")


def print_evaluation_results(result: Dict[str, Any]):
    """Print evaluation results with formatting"""
    score = result["score"]
    passed = result["passed"]
    
    # Header
    if passed:
        console.print(Panel.fit(
            "[bold green]🎉 Congratulations - You Passed![/bold green]",
            border_style="green"
        ))
    else:
        console.print(Panel.fit(
            "[bold yellow]📚 More Study Needed[/bold yellow]",
            border_style="yellow"
        ))
    
    # Score
    console.print(f"\n[bold]Your Score:[/bold] {score*100:.1f}%")
    console.print(f"[bold]Required:[/bold] {result['assessment']['passing_score']*100:.0f}%")
    console.print(f"[bold]Status:[/bold] {'✅ PASSED' if passed else '❌ NOT PASSED'}")
    
    # Feedback
    console.print(f"\n[bold]Feedback:[/bold]")
    console.print(result["feedback"])
    
    # Areas to improve
    if result.get("areas_to_improve"):
        console.print("\n[bold red]Areas to improve:[/bold red]")
        for area in result["areas_to_improve"]:
            console.print(f"  • {area}")


def print_certification_recommendation(recommendation: Dict[str, Any]):
    """Print certification recommendation"""
    console.print(Panel.fit(
        "[bold green]🏆 Certification Recommendation[/bold green]",
        border_style="green"
    ))
    
    console.print(f"\n[bold cyan]{recommendation['certification_name']}[/bold cyan]")
    console.print(f"[bold]Code:[/bold] {recommendation['certification_code']}")
    console.print(f"[bold]URL:[/bold] {recommendation['url']}")
    
    if recommendation.get("exam_cost"):
        console.print(f"[bold]Exam Cost:[/bold] ${recommendation['exam_cost']:.2f}")
    
    if recommendation.get("recommended_preparation_hours"):
        console.print(f"[bold]Prep Time:[/bold] {recommendation['recommended_preparation_hours']:.0f} hours")
    
    # Prerequisites
    if recommendation.get("prerequisites"):
        console.print("\n[bold]Prerequisites:[/bold]")
        for prereq in recommendation["prerequisites"]:
            console.print(f"  • {prereq}")
    
    # Next steps
    console.print("\n[bold]Next Steps:[/bold]")
    for step in recommendation["next_steps"]:
        console.print(f"  {step}")


def save_workflow_results(results: Dict[str, Any], filename: str = None):
    """Save workflow results to JSON file"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"workflow_results_{timestamp}.json"
    
    # Ensure data directory exists
    from config import config
    output_path = config.data_dir / filename
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str)
    
    console.print(f"\n[green]✓ Results saved to: {output_path}[/green]")
    return output_path


def load_workflow_results(filename: str) -> Dict[str, Any]:
    """Load workflow results from JSON file"""
    from config import config
    input_path = config.data_dir / filename
    
    with open(input_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def interactive_assessment(assessment: Dict[str, Any]) -> list[int]:
    """Run interactive assessment in terminal"""
    console.print("\n[bold cyan]Starting Assessment...[/bold cyan]\n")
    
    student_answers = []
    questions = assessment["questions"]
    
    for i, question in enumerate(questions, 1):
        console.print(f"[bold]Question {i}/{len(questions)}:[/bold]")
        console.print(f"{question['question_text']}\n")
        
        for j, option in enumerate(question["options"]):
            console.print(f"  {j + 1}. {option}")
        
        # Get answer
        while True:
            try:
                answer = console.input("\n[bold]Your answer (1-4):[/bold] ")
                answer_idx = int(answer) - 1
                if 0 <= answer_idx < len(question["options"]):
                    student_answers.append(answer_idx)
                    break
                else:
                    console.print("[red]Invalid choice. Please enter 1-4.[/red]")
            except ValueError:
                console.print("[red]Invalid input. Please enter a number.[/red]")
        
        console.print()
    
    return student_answers


def get_user_confirmation(prompt: str) -> bool:
    """Get yes/no confirmation from user"""
    while True:
        response = console.input(f"[bold]{prompt} (y/n):[/bold] ").lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            console.print("[red]Please enter 'y' or 'n'[/red]")
