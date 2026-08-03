"""Main agent orchestrator that coordinates all components"""

import sys
from pathlib import Path
from typing import Dict, Optional, Any

from .components import Explorer, Analyzer, Planner, Executor, Verifier, Reporter
from .utils.logger import setup_logger, get_logger
from .utils.display import (
    print_header, print_success, print_error, 
    print_info, print_step, print_warning
)
from .config import get_config

class Agent:
    """Main AI Coding Agent orchestrator."""
    
    def __init__(
        self, 
        repo_path: str, 
        user_request: Optional[str] = None,
        use_mock: bool = False,
        interactive: bool = True
    ):
        """
        Initialize the agent.
        
        Args:
            repo_path: Path to the repository
            user_request: User's request (optional for interactive mode)
            use_mock: Use mock mode for Gemini (for testing)
            interactive: Run in interactive mode
        """
        self.repo_path = Path(repo_path).resolve()
        self.user_request = user_request
        self.use_mock = use_mock
        self.interactive = interactive
        
        # Setup logging
        config = get_config()
        output_config = config.get_output_config()
        log_file = Path(output_config.get('dir', 'output')) / output_config.get('log_file', 'agent.log')
        setup_logger(log_file)
        self.logger = get_logger()
        
        # Components (initialized on demand)
        self.explorer = None
        self.analyzer = None
        self.planner = None
        self.executor = None
        self.verifier = None
        self.reporter = None
        
        # State
        self.state = {
            'repo_path': str(self.repo_path),
            'user_request': user_request,
            'use_mock': use_mock,
            'interactive': interactive,
            'explorer_data': None,
            'analysis': None,
            'plan': None,
            'results': None,
            'verification': None,
            'report': None
        }
        
        print_header("🤖 AI Coding Agent")
        print_info(f"Repository: {self.repo_path}")
        print_info(f"Mode: {'Mock' if use_mock else 'Live (Gemini)'}")
        print_info(f"Interactive: {'Yes' if interactive else 'No'}")
    
    def run(self) -> Dict:
        """
        Run the agent pipeline.
        
        Returns:
            Final state dictionary
        """
        try:
            # Step 1: Validate repository
            if not self._validate_repo():
                print_error("Invalid repository path")
                return self.state
            
            # Step 2: Explore
            self._explore()
            
            # Step 3: Analyze
            self._analyze()
            
            # Step 4: Plan
            self._plan()
            
            # Step 5: Confirm (if interactive)
            if self.interactive and not self._confirm_plan():
                print_info("Execution cancelled by user")
                return self.state
            
            # Step 6: Execute
            self._execute()
            
            # Step 7: Verify
            self._verify()
            
            # Step 8: Report
            self._report()
            
            print_success("✅ Agent pipeline completed successfully!")
            
        except KeyboardInterrupt:
            print_warning("Agent interrupted by user")
            self.logger.info("Agent interrupted by user")
            
        except Exception as e:
            print_error(f"Agent failed: {e}")
            self.logger.error(f"Agent failed: {e}", exc_info=True)
            
            # Offer rollback if execution started
            if self.state.get('results') and self.interactive:
                rollback = input("\nDo you want to rollback changes? (y/n): ").lower()
                if rollback == 'y' and self.executor:
                    self.executor.rollback()
        
        return self.state
    
    def _validate_repo(self) -> bool:
        """Validate the repository path."""
        print_step("Validating repository...")
        
        if not self.repo_path.exists():
            print_error(f"Repository path does not exist: {self.repo_path}")
            return False
        
        if not self.repo_path.is_dir():
            print_error(f"Path is not a directory: {self.repo_path}")
            return False
        
        # Check for package.json (Node.js project)
        package_json = self.repo_path / 'package.json'
        if not package_json.exists():
            print_warning("No package.json found. This may not be a Node.js project.")
        
        print_success(f"Repository validated: {self.repo_path}")
        return True
    
    def _explore(self):
        """Explore the repository."""
        print_step("Phase 1: Exploring repository...")
        
        self.explorer = Explorer(str(self.repo_path))
        self.state['explorer_data'] = self.explorer.scan()
        
        if not self.state['explorer_data']:
            print_error("Exploration failed")
            raise RuntimeError("Exploration failed")
        
        print_success(f"Found {len(self.state['explorer_data'].get('file_contents', {}))} key files")
        self.explorer.display_summary()
    
    def _analyze(self):
        """Analyze the codebase."""
        print_step("Phase 2: Analyzing codebase...")
        
        self.analyzer = Analyzer(use_mock=self.use_mock)
        self.state['analysis'] = self.analyzer.analyze(self.state['explorer_data'])
        
        if not self.state['analysis']:
            print_error("Analysis failed")
            raise RuntimeError("Analysis failed")
        
        print_success("Analysis complete")
        self.analyzer.display_summary(self.state['analysis'])
    
    def _plan(self):
        """Generate execution plan."""
        print_step("Phase 3: Generating execution plan...")
        
        # Get user request if not provided
        if not self.user_request:
            if self.interactive:
                self.user_request = input("\n💬 What would you like me to do?\n> ")
            else:
                self.user_request = "Improve the application so users can better organise and search their notes."
        
        self.state['user_request'] = self.user_request
        print_info(f"Request: {self.user_request}")
        
        self.planner = Planner(use_mock=self.use_mock)
        self.state['plan'] = self.planner.generate_plan(
            self.user_request,
            self.state['analysis']
        )
        
        if not self.state['plan']:
            print_error("Plan generation failed")
            raise RuntimeError("Plan generation failed")
        
        print_success("Plan generated")
        self.planner.display_plan(self.state['plan'])
    
    def _confirm_plan(self) -> bool:
        """Ask user to confirm the plan."""
        print_step("Confirming plan...")
        
        response = input("\nDo you want to proceed with these changes? (y/n): ").lower()
        return response == 'y'
    
    def _execute(self):
        """Execute the plan."""
        print_step("Phase 4: Executing plan...")
        
        self.executor = Executor(str(self.repo_path))
        self.state['results'] = self.executor.execute(self.state['plan'])
        
        if self.state['results'].get('status') == 'failed':
            print_error("Execution failed")
            raise RuntimeError("Execution failed")
        
        print_success("Execution complete")
        print_info(f"Files modified: {len(self.state['results'].get('files_modified', []))}")
        print_info(f"Files created: {len(self.state['results'].get('files_created', []))}")
    
    def _verify(self):
        """Verify the changes."""
        print_step("Phase 5: Verifying changes...")
        
        self.verifier = Verifier(str(self.repo_path))
        
        # Get original files for comparison
        original_files = {}
        for file_name in ['note.model.js', 'note.controller.js', 'note.routes.js']:
            file_path = self.repo_path / 'app' / 'models' / file_name
            if file_path.exists():
                original_files[file_name] = file_path.read_text()
        
        self.state['verification'] = self.verifier.verify(
            self.state['results'],
            original_files
        )
        
        print_success("Verification complete")
        print_info(f"Status: {self.state['verification'].get('status', 'unknown')}")
    
    def _report(self):
        """Generate report."""
        print_step("Phase 6: Generating report...")
        
        self.reporter = Reporter(str(self.repo_path))
        self.state['report'] = self.reporter.generate_report(self.state)
        
        print_success("Report generated")
    
    def rollback(self):
        """Rollback changes."""
        if self.executor:
            self.executor.rollback()
        else:
            print_warning("No executor found to rollback")


def run_agent():
    """CLI entry point for the agent."""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Coding Agent')
    parser.add_argument(
        '--repo-path',
        help='Path to the repository',
        default='.'
    )
    parser.add_argument(
        '--request',
        help='User request (if not provided, interactive mode will ask)'
    )
    parser.add_argument(
        '--mock',
        action='store_true',
        help='Use mock mode (no Gemini API calls)'
    )
    parser.add_argument(
        '--non-interactive',
        action='store_true',
        help='Run in non-interactive mode'
    )
    
    args = parser.parse_args()
    
    # Create and run agent
    agent = Agent(
        repo_path=args.repo_path,
        user_request=args.request,
        use_mock=args.mock,
        interactive=not args.non_interactive
    )
    
    agent.run()


if __name__ == "__main__":
    run_agent()