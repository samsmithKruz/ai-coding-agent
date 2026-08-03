"""Display utilities for beautiful console output"""

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.tree import Tree
from typing import List, Dict, Any

# Global console instance
console = Console()

def print_header(text: str):
    """Print a header with separator."""
    console.print()
    console.print(f"[bold cyan]═" * 50)
    console.print(f"[bold cyan]  {text}")
    console.print(f"[bold cyan]═" * 50)
    console.print()

def print_success(text: str):
    """Print a success message."""
    console.print(f"[bold green]✅ {text}[/bold green]")

def print_error(text: str):
    """Print an error message."""
    console.print(f"[bold red]❌ {text}[/bold red]")

def print_warning(text: str):
    """Print a warning message."""
    console.print(f"[bold yellow]⚠️  {text}[/bold yellow]")

def print_info(text: str):
    """Print an info message."""
    console.print(f"[bold blue]ℹ️  {text}[/bold blue]")

def print_step(text: str):
    """Print a step in the process."""
    console.print(f"[bold]🔹 {text}[/bold]")

def print_file_tree(structure: Dict):
    """Display file tree structure."""
    tree = Tree("[bold cyan]📁 Repository Structure[/bold cyan]")
    
    def add_to_tree(tree_node, path, data):
        for name, info in data.items():
            if info.get('is_file', False):
                branch = tree_node.add(f"[dim]{name}[/dim]")
            else:
                branch = tree_node.add(f"[bold]{name}/[/bold]")
                if 'children' in info:
                    add_to_tree(branch, path + name + '/', info['children'])
    
    # Assuming structure is a dict
    # Add top-level items
    for name, info in structure.items():
        if info.get('is_file', False):
            tree.add(f"[dim]{name}[/dim]")
        else:
            branch = tree.add(f"[bold]{name}/[/bold]")
            if 'children' in info:
                add_to_tree(branch, name + '/', info['children'])
    
    console.print(tree)

def print_code_block(code: str, language: str = "javascript"):
    """Display a code block with syntax highlighting."""
    syntax = Syntax(code, language, theme="monokai", line_numbers=True)
    console.print(syntax)

def print_table(headers: List[str], rows: List[List[Any]]):
    """Display a table."""
    table = Table(show_header=True, header_style="bold cyan")
    
    for header in headers:
        table.add_column(header)
    
    for row in rows:
        table.add_row(*[str(cell) for cell in row])
    
    console.print(table)

def print_plan(plan: Dict):
    """Display the execution plan."""
    print_header("📋 Execution Plan")
    
    console.print(f"[bold]Overview:[/bold] {plan.get('overview', 'N/A')}")
    console.print()
    
    steps = plan.get('steps', [])
    for i, step in enumerate(steps, 1):
        console.print(f"[bold yellow]{i}.[/bold yellow] [bold]{step.get('action', '')}[/bold]")
        console.print(f"   📁 [dim]{step.get('file', 'Unknown')}[/dim]")
        if 'description' in step:
            console.print(f"   📝 {step['description']}")
        console.print()

def print_summary(summary: Dict):
    """Display the final summary."""
    print_header("📊 Summary of Changes")
    
    # Files modified
    files = summary.get('files_modified', [])
    if files:
        console.print("[bold]Files Modified:[/bold]")
        for f in files:
            console.print(f"  • {f}")
        console.print()
    
    # New features
    features = summary.get('new_features', [])
    if features:
        console.print("[bold]✨ New Features Added:[/bold]")
        for f in features:
            console.print(f"  • {f}")
        console.print()
    
    # Testing instructions
    tests = summary.get('testing', [])
    if tests:
        console.print("[bold]🧪 Testing Instructions:[/bold]")
        for t in tests:
            console.print(f"  • {t}")

def progress_spinner(message: str):
    """Create a progress spinner."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    )

def print_markdown(text: str):
    """Display markdown content."""
    md = Markdown(text)
    console.print(md)