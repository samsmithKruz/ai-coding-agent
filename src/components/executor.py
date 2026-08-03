"""Executor that applies changes to the codebase using Gemini"""

import shutil
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from ..llm import GeminiClient
from ..llm.prompt_loader import (
    get_modify_file_prompt,
    get_add_function_prompt,
    get_create_file_prompt
)
from ..utils.logger import get_logger
from ..utils.display import print_info, print_success, print_step, print_error, print_warning

class Executor:
    """Executes the plan by modifying files in the repository."""
    
    def __init__(self, repo_path: str):
        """
        Initialize the executor.
        
        Args:
            repo_path: Path to the repository
        """
        self.repo_path = Path(repo_path).resolve()
        self.logger = get_logger()
        self.backup_dir = self.repo_path / '.agent_backup'
        
        # Initialize Gemini client
        self.llm = GeminiClient()
        
        print_info(f"Executor initialized for: {self.repo_path}")
    
    def execute(self, plan: Dict) -> Dict:
        """
        Execute the plan by modifying files.
        
        Args:
            plan: The execution plan from Planner
        
        Returns:
            Execution results including files modified and status
        """
        print_step("Executing plan...")
        
        # Create backup
        self._create_backup()
        
        # Track changes
        results = {
            'status': 'success',
            'files_modified': [],
            'files_created': [],
            'files_failed': [],
            'changes': [],
            'timestamp': datetime.now().isoformat()
        }
        
        steps = plan.get('steps', [])
        
        for step in steps:
            file_path = step.get('file')
            action = step.get('action')
            description = step.get('description', '')
            changes = step.get('changes', [])
            
            if not file_path:
                self.logger.warning(f"Step missing file path: {step}")
                continue
            
            # Resolve full file path
            full_path = self.repo_path / file_path
            
            try:
                if action == 'modify':
                    self._modify_file(full_path, description, changes, results)
                elif action == 'add-function':
                    self._add_function(full_path, description, changes, results)
                elif action == 'create':
                    self._create_file(full_path, description, changes, results)
                else:
                    self.logger.warning(f"Unknown action: {action}")
            except Exception as e:
                self.logger.error(f"Failed to execute step {step.get('id')}: {e}")
                results['files_failed'].append(str(file_path))
                results['status'] = 'partial'
        
        if results['status'] == 'success':
            print_success("All changes applied successfully!")
        else:
            print_warning("Some changes failed. Check the logs.")
        
        return results
    
    def _create_backup(self):
        """Create a backup of files before making changes."""
        if self.backup_dir.exists():
            self.logger.info(f"Backup already exists: {self.backup_dir}")
            return
        
        print_step("Creating backup...")
        try:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Backup all files that might be modified
            files_to_backup = [
                'app/models/note.model.js',
                'app/controllers/note.controller.js',
                'app/routes/note.routes.js',
                'server.js',
                'config/database.config.js'
            ]
            
            for file_path in files_to_backup:
                src = self.repo_path / file_path
                if src.exists():
                    dst = self.backup_dir / file_path
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    self.logger.info(f"Backed up: {file_path}")
            
            print_success(f"Backup created at: {self.backup_dir}")
        except Exception as e:
            self.logger.error(f"Failed to create backup: {e}")
            raise
    
    def _modify_file(self, file_path: Path, description: str, changes: List[str], results: Dict):
        """Modify an existing file using Gemini."""
        if not file_path.exists():
            self.logger.warning(f"File not found: {file_path}")
            results['files_failed'].append(str(file_path))
            return
        
        self.logger.info(f"Modifying: {file_path}")
        
        # Read current content
        with open(file_path, 'r') as f:
            original_content = f.read()
        
        # Build instruction using prompt loader
        instruction = get_modify_file_prompt(str(file_path), description, changes)
        
        # Generate new content using Gemini
        new_content = self.llm.generate_code_modification(
            original_content,
            str(file_path),
            instruction
        )
        
        # Write new content
        with open(file_path, 'w') as f:
            f.write(new_content)
        
        results['files_modified'].append(str(file_path))
        results['changes'].append({
            'file': str(file_path),
            'action': 'modify',
            'description': description
        })
        
        print_success(f"Modified: {file_path}")
    
    def _add_function(self, file_path: Path, description: str, changes: List[str], results: Dict):
        """Add a new function to an existing file using Gemini."""
        if not file_path.exists():
            self.logger.warning(f"File not found: {file_path}")
            results['files_failed'].append(str(file_path))
            return
        
        self.logger.info(f"Adding function to: {file_path}")
        
        # Read current content
        with open(file_path, 'r') as f:
            original_content = f.read()
        
        # Build instruction using prompt loader
        instruction = get_add_function_prompt(str(file_path), description, changes)
        
        # Generate new content using Gemini
        new_content = self.llm.generate_code_modification(
            original_content,
            str(file_path),
            instruction
        )
        
        # Write new content
        with open(file_path, 'w') as f:
            f.write(new_content)
        
        results['files_modified'].append(str(file_path))
        results['changes'].append({
            'file': str(file_path),
            'action': 'add_function',
            'description': description
        })
        
        print_success(f"Added function to: {file_path}")
    
    def _create_file(self, file_path: Path, description: str, changes: List[str], results: Dict):
        """Create a new file using Gemini."""
        if file_path.exists():
            self.logger.warning(f"File already exists: {file_path}")
            return
        
        self.logger.info(f"Creating: {file_path}")
        
        # Build instruction using prompt loader
        instruction = get_create_file_prompt(str(file_path), description, changes)
        
        # Generate content using Gemini
        content = self.llm.generate(
            f"Create a Node.js/Express file: {instruction}\n\nReturn ONLY the file content, no other text."
        )
        
        # Write new file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)
        
        results['files_created'].append(str(file_path))
        results['changes'].append({
            'file': str(file_path),
            'action': 'create',
            'description': description
        })
        
        print_success(f"Created: {file_path}")
    
    def rollback(self):
        """Rollback changes from backup."""
        if not self.backup_dir.exists():
            print_warning("No backup found to rollback")
            return
        
        print_step("Rolling back changes...")
        
        try:
            # Copy files back from backup
            for file_path in self.backup_dir.rglob('*'):
                if file_path.is_file():
                    relative_path = file_path.relative_to(self.backup_dir)
                    target = self.repo_path / relative_path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file_path, target)
                    self.logger.info(f"Restored: {relative_path}")
            
            print_success("Rollback complete!")
        except Exception as e:
            self.logger.error(f"Rollback failed: {e}")
            print_error(f"Rollback failed: {e}")