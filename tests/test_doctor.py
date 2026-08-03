"""Doctor - Health check for the AI Coding Agent"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.display import (
    print_header, print_success, print_error, 
    print_warning, print_info, console
)
from src.config import get_config
from src.llm import GeminiClient


class Doctor:
    """Health check utility - like 'flutter doctor' for the AI agent."""
    
    def __init__(self):
        self.checks = []
        self.results = {
            'passed': 0,
            'failed': 0,
            'warnings': 0,
            'details': []
        }
    
    def run(self):
        """Run all health checks."""
        print_header("🏥 AI Coding Agent - Health Check")
        print_info("Running diagnostics...\n")
        
        # Run all checks
        self._check_python_version()
        self._check_dependencies()
        self._check_directory_structure()
        self._check_config()
        self._check_env_file()
        self._check_gemini_api()
        self._check_prompts_directory()
        self._check_output_directory()
        self._check_repository_access()
        
        # Print summary
        self._print_summary()
        
        return self.results
    
    def _check(self, name: str, passed: bool, message: str, is_warning: bool = False):
        """Record a check result."""
        self.results['details'].append({
            'name': name,
            'passed': passed,
            'message': message,
            'is_warning': is_warning
        })
        
        if is_warning:
            self.results['warnings'] += 1
            print_warning(f"⚠️  {name}: {message}")
        elif passed:
            self.results['passed'] += 1
            print_success(f"✅ {name}: {message}")
        else:
            self.results['failed'] += 1
            print_error(f"❌ {name}: {message}")
    
    def _check_python_version(self):
        """Check Python version."""
        version = sys.version_info
        passed = version.major >= 3 and version.minor >= 11
        self._check(
            "Python Version",
            passed,
            f"Python {version.major}.{version.minor}.{version.micro} {'✅' if passed else '❌'} (requires 3.11+)"
        )
    
    def _check_dependencies(self):
        """Check required packages."""
        required = [
            'google.generativeai',
            'rich',
            'yaml',
            'dotenv'
        ]
        
        missing = []
        for pkg in required:
            try:
                __import__(pkg)
            except ImportError:
                missing.append(pkg)
        
        passed = len(missing) == 0
        msg = f"All required packages {'✅' if passed else '❌'}"
        if missing:
            msg += f" - Missing: {', '.join(missing)}"
            msg += "\n    Run: pip install -r requirements.txt"
        
        self._check("Dependencies", passed, msg)
    
    def _check_directory_structure(self):
        """Check required directories exist."""
        required_dirs = [
            'src',
            'src/components',
            'src/llm',
            'src/utils',
            'prompts',
            'prompts/analysis',
            'prompts/execution',
            'prompts/planning',
            'prompts/reporting',
            'prompts/verification'
        ]
        
        missing = []
        for d in required_dirs:
            if not Path(d).exists():
                missing.append(d)
        
        passed = len(missing) == 0
        msg = f"Directory structure {'✅' if passed else '❌'}"
        if missing:
            msg += f" - Missing: {', '.join(missing)}"
        
        self._check("Directory Structure", passed, msg)
    
    def _check_config(self):
        """Check config file exists and is valid."""
        config_file = Path('config.yaml')
        
        if not config_file.exists():
            self._check("Config File", False, "config.yaml not found")
            return
        
        try:
            import yaml
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
            
            passed = True
            msg = "config.yaml loaded successfully"
            
            # Check required keys
            required_keys = ['llm', 'ignore_patterns', 'output']
            for key in required_keys:
                if key not in config:
                    passed = False
                    msg += f" - Missing key: {key}"
                    break
            
            self._check("Config File", passed, msg)
        except Exception as e:
            self._check("Config File", False, f"Failed to parse config.yaml: {e}")
    
    def _check_env_file(self):
        """Check .env file exists and has API key."""
        env_file = Path('.env')
        
        if not env_file.exists():
            self._check(
                "Environment File",
                False,
                ".env file not found. Create from .env.example"
            )
            return
        
        try:
            from dotenv import load_dotenv
            load_dotenv()
            
            api_key = os.getenv('GEMINI_API_KEY')
            
            if api_key and api_key != 'your-api-key-here':
                self._check(
                    "API Key",
                    True,
                    f"GEMINI_API_KEY found ({api_key[:10]}...)"
                )
            else:
                self._check(
                    "API Key",
                    False,
                    "GEMINI_API_KEY not set or still has placeholder value"
                )
        except Exception as e:
            self._check("Environment File", False, f"Error loading .env: {e}")
    
    def _check_gemini_api(self):
        """Test Gemini API connection."""
        try:
            from dotenv import load_dotenv
            load_dotenv()
            
            api_key = os.getenv('GEMINI_API_KEY')
            
            if not api_key or api_key == 'your-api-key-here':
                self._check(
                    "Gemini API",
                    False,
                    "API key not configured. Skipping connection test.",
                    is_warning=True
                )
                return
            
            # Try a simple connection
            client = GeminiClient()
            response = client.generate("Say 'Connection successful' in 3 words.")
            
            if response and len(response) > 0:
                self._check(
                    "Gemini API",
                    True,
                    f"Connected successfully. Response: '{response[:50]}...'"
                )
            else:
                self._check("Gemini API", False, "API returned empty response")
                
        except Exception as e:
            error_msg = str(e)
            if 'quota' in error_msg.lower() or '429' in error_msg:
                self._check(
                    "Gemini API",
                    False,
                    f"Quota exceeded: {error_msg[:100]}...",
                    is_warning=True
                )
            else:
                self._check("Gemini API", False, f"Connection failed: {error_msg[:100]}")
    
    def _check_prompts_directory(self):
        """Check all prompt files exist."""
        required_prompts = [
            'prompts/analysis/architecture.md',
            'prompts/analysis/endpoints.md',
            'prompts/analysis/schema.md',
            'prompts/analysis/extensions.md',
            'prompts/execution/modify_file.md',
            'prompts/execution/add_function.md',
            'prompts/execution/create_file.md',
            'prompts/planning/plan.md',
            'prompts/reporting/summary.md',
            'prompts/verification/verify_changes.md'
        ]
        
        missing = []
        for prompt_file in required_prompts:
            if not Path(prompt_file).exists():
                missing.append(prompt_file)
        
        passed = len(missing) == 0
        msg = f"All prompt files {'✅' if passed else '❌'}"
        if missing:
            msg += f" - Missing: {', '.join(missing)}"
        
        self._check("Prompt Files", passed, msg)
    
    def _check_output_directory(self):
        """Check output directory is writable."""
        output_dir = Path('output')
        
        try:
            output_dir.mkdir(exist_ok=True)
            test_file = output_dir / '.test'
            test_file.write_text('test')
            test_file.unlink()
            
            self._check("Output Directory", True, "output/ is writable")
        except Exception as e:
            self._check("Output Directory", False, f"Cannot write to output/: {e}")
    
    def _check_repository_access(self):
        """Check if we can access a target repository."""
        test_paths = [
            '../note-assessment',
            '../node-easy-notes-app',
            './node-easy-notes-app'
        ]
        
        found = None
        for path in test_paths:
            if Path(path).exists():
                found = path
                break
        
        if found:
            self._check(
                "Repository Access",
                True,
                f"Found test repository at: {found}"
            )
        else:
            self._check(
                "Repository Access",
                True,
                "No test repository found. Provide path when running the agent.",
                is_warning=True
            )
    
    def _print_summary(self):
        """Print the health check summary."""
        print_header("📊 Health Check Summary")
        
        total = self.results['passed'] + self.results['failed'] + self.results['warnings']
        
        console.print(f"  [bold]Total checks:[/bold] {total}")
        console.print(f"  [bold green]Passed:[/bold green] {self.results['passed']}")
        console.print(f"  [bold red]Failed:[/bold red] {self.results['failed']}")
        console.print(f"  [bold yellow]Warnings:[/bold yellow] {self.results['warnings']}")
        
        console.print()
        
        if self.results['failed'] == 0:
            print_success("✅ All checks passed! Your system is ready.")
            console.print("\n  Run: [bold]python main.py --repo-path /path/to/repo[/bold]")
        else:
            print_error("❌ Some checks failed. Please fix the issues above.")
            console.print("\n  Common fixes:")
            console.print("  1. Run: [bold]pip install -r requirements.txt[/bold]")
            console.print("  2. Create .env file with your GEMINI_API_KEY")
            console.print("  3. Create the missing directories")
        
        console.print()


def run_doctor():
    """Run the doctor from command line."""
    doctor = Doctor()
    doctor.run()


if __name__ == "__main__":
    run_doctor()
