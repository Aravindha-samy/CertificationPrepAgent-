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
    
    console.print(f"\n[bold cyan]Timeline:[/bold cyan] {start} → {end}")
    console.print(f"[bold cyan]Total Study Hours:[/bold cyan] {total_hours:.1f} hours")
    console.print(f"[bold cyan]Study Sessions:[/bold cyan] {len(study_plan.get('sessions', []))}")
    console.print(f"[bold cyan]Weekly Time Commitment:[/bold cyan] {study_plan.get('hours_per_week', 10)} hours\n")
    
    # Learning Paths with more details
    console.print("[bold]📖 Learning Paths:[/bold]")
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Path", style="cyan", width=40)
    table.add_column("Duration", justify="right")
    table.add_column("Modules", justify="center")
    table.add_column("Difficulty", justify="center")
    
    for path in study_plan["learning_paths"]:
        modules = path.get("modules", [])
        table.add_row(
            path["title"],
            f"{path['duration_hours']:.1f}h",
            str(len(modules)),
            path["difficulty"]
        )
    
    console.print(table)
    
    # Study Sessions preview
    sessions = study_plan.get("sessions", [])
    if sessions:
        console.print(f"\n[bold]📅 Study Sessions (showing first 6 of {len(sessions)}):[/bold]")
        sessions_table = Table(show_header=True, header_style="bold magenta")
        sessions_table.add_column("#", style="cyan", width=3)
        sessions_table.add_column("Week", style="yellow", width=4)
        sessions_table.add_column("Date", style="green", width=10)
        sessions_table.add_column("Module", style="blue", width=40)
        sessions_table.add_column("Hours", style="magenta", width=5)
        
        for session in sessions[:6]:
            sessions_table.add_row(
                str(session.get("session_number", "")),
                str(session.get("week", "")),
                session.get("date", ""),
                session.get("module", "N/A"),
                f"{session.get('duration_hours', 0)}h"
            )
        
        console.print(sessions_table)
    
    # Weekly schedule
    weekly_schedule = study_plan.get("weekly_schedule", [])
    if weekly_schedule:
        console.print("\n[bold]📆 Weekly Study Schedule:[/bold]")
        for day_info in weekly_schedule:
            console.print(f"  [cyan]{day_info['day']}:[/cyan] {day_info['focus']}")
    
    # Milestones with more detail
    console.print("\n[bold]🎯 Milestones:[/bold]")
    for i, milestone in enumerate(study_plan["milestones"], 1):
        if isinstance(milestone, dict):
            console.print(f"  [yellow]{i}.[/yellow] Week {milestone.get('week', 'N/A')}: {milestone.get('title', '')}")
            console.print(f"      [dim]{milestone.get('description', '')}[/dim]")
        else:
            console.print(f"  [yellow]{i}.[/yellow] {milestone}")
    
    # Study tips
    study_tips = study_plan.get("study_tips", [])
    if study_tips:
        console.print("\n[bold]💡 Study Tips:[/bold]")
        for tip in study_tips[:4]:
            console.print(f"  • {tip}")
    
    console.print("\n[green]✓ Your study plan is ready![/green]")
    console.print("[dim]→ Follow the plan and return when you're ready for assessment[/dim]\n")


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
    
    # Score details
    correct = result.get("correct_answers", 0)
    total = result.get("total_questions", 0)
    passing_score = result.get("assessment", {}).get("passing_score", 0.7)
    
    console.print(f"\n[bold]Your Score:[/bold] {score*100:.1f}%")
    console.print(f"[bold]Correct Answers:[/bold] {correct}/{total}")
    console.print(f"[bold]Passing Score:[/bold] {passing_score*100:.0f}%")
    console.print(f"[bold]Status:[/bold] {'✅ PASSED' if passed else '❌ NOT PASSED'}")
    
    # Feedback
    console.print(f"\n[bold]Feedback:[/bold]")
    console.print(f"[italic]{result.get('feedback', 'Assessment complete.')}[/italic]")
    
    # Areas to improve
    if result.get("areas_to_improve"):
        console.print("\n[bold yellow]📚 Areas to Improve:[/bold yellow]")
        for area in result["areas_to_improve"]:
            console.print(f"  • {area}")
    
    # Show what they got right
    if passed:
        console.print(f"\n[green]✨ You answered {correct} out of {total} questions correctly![/green]")


def print_certification_recommendation(recommendation: Dict[str, Any]):
    """Print certification recommendation"""
    if not recommendation:
        return
        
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
