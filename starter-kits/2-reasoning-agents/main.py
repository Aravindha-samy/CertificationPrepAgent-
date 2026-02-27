"""
Main entry point for the Certification Preparation Multi-Agent System
"""
import asyncio
from loguru import logger
import sys
from rich.console import Console
from orchestrator import CertificationPrepOrchestrator
from utils import (
    print_header,
    print_study_plan,
    print_assessment_summary,
    print_evaluation_results,
    print_certification_recommendation,
    save_workflow_results,
    interactive_assessment,
    get_user_confirmation
)

console = Console()

# Configure logger
logger.remove()  
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    rotation="1 day",
    retention="7 days",
    level="DEBUG"
)


async def run_demo():
    """Run a demonstration of the multi-agent system"""
    
    print_header("Microsoft Certification Preparation System")
    print_header("Multi-Agent AI Assistant")
    
    console.print("[bold green]Welcome to your AI-powered certification preparation assistant![/bold green]\n")
    
    # Get student information
    student_name = console.input("[bold]Enter your name:[/bold] ") or "Demo Student"
    student_email = console.input("[bold]Enter your email:[/bold] ") or "demo@example.com"
    
    # Get topics of interest
    console.print("\n[bold]What topics would you like to study?[/bold]")
    console.print("[dim](Enter topics separated by commas, e.g., 'Azure, AI, Cloud Computing')[/dim]")
    topics_input = console.input("[bold]Topics:[/bold] ") or "Azure, Artificial Intelligence"
    topics = [topic.strip() for topic in topics_input.split(",")]
    
    # Get study hours per week
    hours_input = console.input("\n[bold]How many hours per week can you study? (default: 10):[/bold] ") or "10"
    try:
        hours_per_week = int(hours_input)
    except ValueError:
        hours_per_week = 10
    
    console.print(f"\n[green]✓ Got it! Let's create your personalized study plan for: {', '.join(topics)}[/green]\n")
    
    # Initialize orchestrator
    orchestrator = CertificationPrepOrchestrator()
    
    # Phase 1: Preparation
    print_header("PHASE 1: STUDY PLAN CREATION")
    
    prep_results = await orchestrator.prepare_student(
        student_name=student_name,
        student_email=student_email,
        topics=topics,
        hours_per_week=hours_per_week
    )
    
    if prep_results["status"] != "success":
        console.print("[red]❌ Error creating study plan. Check logs for details.[/red]")
        return
    
    # Display study plan
    study_plan = prep_results["workflow_state"]["study_plan"]
    print_study_plan(study_plan)
    
    console.print("\n[green]✓ Your study plan is ready![/green]")
    console.print("[yellow]→ Follow the plan and return when you're ready for assessment[/yellow]\n")
    
    # Human-in-the-loop: Confirm readiness
    print_header("HUMAN-IN-THE-LOOP CHECKPOINT")
    
    ready = get_user_confirmation("\nAre you ready to take the assessment?")
    
    if not ready:
        console.print("\n[yellow]No problem! Come back when you're ready.[/yellow]")
        console.print("[dim]Your study plan has been saved.[/dim]")
        save_workflow_results(prep_results)
        return
    
    # Phase 2: Assessment
    print_header("PHASE 2: ASSESSMENT")
    
    # Ask how many questions the user wants
    console.print("[bold cyan]How many questions would you like in your assessment?[/bold cyan]")
    num_questions_input = console.input("[bold]Number of questions (default: 5):[/bold] ") or "5"
    try:
        num_questions = int(num_questions_input)
        if num_questions < 1:
            console.print("[yellow]⚠ Number must be at least 1. Using default (5).[/yellow]")
            num_questions = 5
        elif num_questions > 20:
            console.print("[yellow]⚠ Maximum 20 questions allowed. Using 20.[/yellow]")
            num_questions = 20
    except ValueError:
        console.print("[yellow]⚠ Invalid input. Using default (5 questions).[/yellow]")
        num_questions = 5
    
    console.print(f"\n[green]✓ Generating {num_questions} questions for your assessment...[/green]\n")
    
    assessment_results = await orchestrator.assess_student(topics=topics, num_questions=num_questions)
    
    if assessment_results["status"] != "success":
        console.print("[red]❌ Error generating assessment. Check logs for details.[/red]")
        return
    
    assessment = assessment_results["assessment"]
    print_assessment_summary(assessment)
    
    # Interactive assessment
    console.print("\n[bold]Let's begin the assessment![/bold]\n")
    student_answers = interactive_assessment(assessment)
    
    # Phase 3: Evaluation and Recommendation
    print_header("PHASE 3: EVALUATION & RECOMMENDATIONS")
    
    eval_results = await orchestrator.evaluate_and_recommend(
        assessment=assessment,
        student_answers=student_answers,
        topics=topics
    )
    
    if eval_results["status"] != "success":
        console.print("[red]❌ Error evaluating assessment. Check logs for details.[/red]")
        return
    
    # Display results
    result = eval_results["evaluation"]
    print_evaluation_results(result)
    
    # Display recommendations or next steps
    if eval_results["passed"]:
        console.print("\n")
        recommendations = eval_results.get("recommendations", [])
        
        if recommendations:
            primary = recommendations[0]
            print_certification_recommendation(primary)
            
            if len(recommendations) > 1:
                console.print("\n[bold]Other Recommended Certifications:[/bold]")
                for rec in recommendations[1:]:
                    console.print(f"  • {rec['certification_name']} ({rec['certification_code']})")
    else:
        console.print("\n[yellow]Keep studying! You're making progress.[/yellow]")
        console.print("[dim]Review the feedback above and try again when ready.[/dim]")
    
    # Save results
    print_header("SAVING RESULTS")
    
    complete_results = {
        "student": {
            "name": student_name,
            "email": student_email
        },
        "preparation": prep_results,
        "assessment": assessment_results,
        "evaluation": eval_results
    }
    
    save_workflow_results(complete_results)
    
    console.print("\n[bold green]✅ Session complete! Thank you for using the Certification Prep System.[/bold green]\n")


async def run_automated_demo():
    """Run a fully automated demo (no user input)"""
    
    print_header("AUTOMATED DEMO MODE")
    
    console.print("[yellow]Running automated demonstration...[/yellow]\n")
    
    orchestrator = CertificationPrepOrchestrator()
    
    # Predefined demo data
    demo_data = {
        "student_name": "Alex Developer",
        "student_email": "alex@example.com",
        "topics": ["Azure", "Cloud Computing", "AI"],
        "hours_per_week": 12
    }
    
    console.print(f"[bold]Student:[/bold] {demo_data['student_name']}")
    console.print(f"[bold]Topics:[/bold] {', '.join(demo_data['topics'])}")
    console.print(f"[bold]Study Hours/Week:[/bold] {demo_data['hours_per_week']}\n")
    
    # Run complete workflow
    results = await orchestrator.run_complete_workflow(**demo_data)
    
    # Display results
    if results.get("preparation", {}).get("status") == "success":
        print_header("STUDY PLAN")
        study_plan = results["preparation"]["workflow_state"]["study_plan"]
        print_study_plan(study_plan)
    
    if results.get("evaluation", {}).get("status") == "success":
        print_header("EVALUATION RESULTS")
        print_evaluation_results(results["evaluation"]["evaluation"])
        
        if results["evaluation"].get("passed"):
            print_header("CERTIFICATION RECOMMENDATION")
            primary = results["evaluation"]["primary_recommendation"]
            if primary:
                print_certification_recommendation(primary)
    
    # Save results
    save_workflow_results(results, "automated_demo_results.json")
    
    console.print("\n[bold green]✅ Automated demo complete![/bold green]\n")


def main():
    """Main entry point"""
    
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        # Run automated demo
        asyncio.run(run_automated_demo())
    else:
        # Run interactive demo
        asyncio.run(run_demo())


if __name__ == "__main__":
    main()
