"""Prompt loader that reads prompts from .md files"""

from pathlib import Path
from typing import Dict, Any
import json


class PromptLoader:
    """Loads and renders prompts from .md files."""
    
    def __init__(self, prompts_dir: str = "prompts"):
        """Initialize the prompt loader."""
        self.prompts_dir = Path(prompts_dir)
        self.cache = {}
    
    def load(self, path: str) -> str:
        """
        Load a prompt template from a .md file.
        
        Args:
            path: Path to the .md file (relative to prompts_dir)
        
        Returns:
            The prompt template as a string
        """
        # Check cache first
        if path in self.cache:
            return self.cache[path]
        
        file_path = self.prompts_dir / path
        
        if not file_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {file_path}")
        
        with open(file_path, 'r') as f:
            template = f.read()
        
        self.cache[path] = template
        return template
    
    def render(self, path: str, **kwargs) -> str:
        """
        Load and render a prompt with variables.
        
        Args:
            path: Path to the .md file
            **kwargs: Variables to replace in the template
        
        Returns:
            The rendered prompt
        """
        template = self.load(path)
        
        # Replace variables
        result = template
        for key, value in kwargs.items():
            placeholder = "{{" + key + "}}"
            
            # Handle different value types
            if isinstance(value, dict):
                value_str = json.dumps(value, indent=2)
            elif isinstance(value, list):
                if key == 'changes':
                    # Special handling for changes list
                    value_str = '\n'.join(f'  - {c}' for c in value)
                else:
                    value_str = json.dumps(value, indent=2)
            else:
                value_str = str(value)
            
            result = result.replace(placeholder, value_str)
        
        return result


# Global prompt loader instance
_prompt_loader = None


def get_prompt_loader() -> PromptLoader:
    """Get the global prompt loader instance."""
    global _prompt_loader
    if _prompt_loader is None:
        _prompt_loader = PromptLoader()
    return _prompt_loader


# Convenience functions for each prompt
def get_architecture_prompt(file_contents: dict) -> str:
    """Get the architecture analysis prompt."""
    loader = get_prompt_loader()
    # Format file contents for display
    content_str = ""
    for name, content in file_contents.items():
        content_str += f"=== {name} ===\n"
        content_str += content[:2000]
        content_str += "\n\n"
    return loader.render(
        "analysis/architecture.md",
        file_contents=content_str
    )


def get_endpoint_prompt(file_contents: dict) -> str:
    """Get the endpoint extraction prompt."""
    loader = get_prompt_loader()
    routes = file_contents.get('routes', 'Not found')
    controllers = file_contents.get('controllers', 'Not found')
    return loader.render(
        "analysis/endpoints.md",
        routes_content=routes[:1500],
        controllers_content=controllers[:1500]
    )


def get_schema_prompt(file_contents: dict) -> str:
    """Get the schema analysis prompt."""
    loader = get_prompt_loader()
    models = file_contents.get('models', 'Not found')
    return loader.render(
        "analysis/schema.md",
        models_content=models
    )


def get_extension_prompt(file_contents: dict) -> str:
    """Get the extension points prompt."""
    loader = get_prompt_loader()
    return loader.render("analysis/extensions.md")


def get_planning_prompt(user_request: str, analysis: dict) -> str:
    """Get the planning prompt."""
    loader = get_prompt_loader()
    import json
    return loader.render(
        "planning/plan.md",
        user_request=user_request,
        analysis=json.dumps(analysis, indent=2)
    )


def get_modify_file_prompt(file_path: str, description: str, changes: list) -> str:
    """Get the file modification prompt."""
    loader = get_prompt_loader()
    return loader.render(
        "execution/modify_file.md",
        description=description,
        changes=changes
    )


def get_add_function_prompt(file_path: str, description: str, changes: list) -> str:
    """Get the add function prompt."""
    loader = get_prompt_loader()
    return loader.render(
        "execution/add_function.md",
        description=description,
        changes=changes
    )


def get_create_file_prompt(file_path: str, description: str, changes: list) -> str:
    """Get the create file prompt."""
    loader = get_prompt_loader()
    return loader.render(
        "execution/create_file.md",
        description=description,
        changes=changes
    )


def get_verify_changes_prompt(original_content: str, new_content: str) -> str:
    """Get the verification prompt."""
    loader = get_prompt_loader()
    return loader.render(
        "verification/verify_changes.md",
        original_content=original_content[:1000],
        new_content=new_content[:1000]
    )


def get_summary_prompt(plan: dict, results: dict) -> str:
    """Get the summary report prompt."""
    loader = get_prompt_loader()
    import json
    return loader.render(
        "reporting/summary.md",
        plan=json.dumps(plan, indent=2),
        results=json.dumps(results, indent=2)
    )
