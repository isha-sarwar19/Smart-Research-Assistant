"""
Main Application - FREE Version
Run this to start the research assistant!
"""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from app.core.orchestrator import AgentOrchestrator
from app.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)

def print_banner():
    """Print welcome banner"""
    banner = """
╔═══════════════════════════════════════════╗
║   🤖 Smart Research Assistant             ║
║                                           ║
║   Powered by:                             ║
║   • Groq                                  ║
║   • Wikipedia Search                     ║
║   • Local Embeddings                      ║
║                                           ║
║   Commands:                               ║
║   • Type your question                    ║
║   • 'exit' to quit                        ║
║   • 'clear' to clear screen               ║
╚═══════════════════════════════════════════╝
    """
    console.print(banner, style="bold blue")

def main():
    """Main application loop"""
    
    print_banner()
    
    # Initialize agent
    console.print("\n[yellow]Initializing agent (first time takes 30 seconds)...[/yellow]")
    
    try:
        agent = AgentOrchestrator()
        console.print("[green]✅ Agent ready! Ask me anything![/green]\n")
    except Exception as e:
        console.print(f"[red]❌ Initialization failed: {str(e)}[/red]")
        console.print("\n[yellow]Make sure you've set GROQ_API_KEY in .env file![/yellow]")
        return
    
    # Main loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold green]You[/bold green]").strip()
            
            # Handle commands
            if user_input.lower() in ['exit', 'quit', 'bye']:
                console.print("[yellow]👋 Goodbye![/yellow]")
                break
            
            if user_input.lower() == 'clear':
                console.clear
                print_banner()
                continue
            
            if not user_input:
                continue
            
            # Process query
            with console.status("[bold cyan]🔍 Researching...", spinner="dots"):
                response = agent.run(user_input)
            
            # Display response
            console.print("\n[bold blue]Assistant:[/bold blue]")
            console.print(Markdown(response))
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Use 'exit' to quit[/yellow]")
        except Exception as e:
            logger.error(f"Error: {str(e)}", exc_info=True)
            console.print(f"[red]Error: {str(e)}[/red]")

if __name__ == "__main__":
    main() 
    