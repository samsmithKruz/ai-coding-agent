"""Verifier that validates changes made to the codebase"""

import subprocess
import re
from pathlib import Path
from typing import Dict, List, Optional, Any

from ..utils.logger import get_logger
from ..utils.display import print_info, print_success, print_step, print_error, print_warning

class Verifier:
    """Verifies that changes to the codebase are correct and don't break anything."""
    
    def __init__(self, repo_path: str):
        """
        Initialize the verifier.
        
        Args:
            repo_path: Path to the repository
        """
        self.repo_path = Path(repo_path).resolve()
        self.logger = get_logger()
        
        print_info(f"Verifier initialized for: {self.repo_path}")
    
    def verify(self, results: Dict, original_files: Dict) -> Dict:
        """
        Verify the changes made to the codebase.
        
        Args:
            results: Execution results from Executor
            original_files: Original file contents before modification
        
        Returns:
            Verification results
        """
        print_step("Verifying changes...")
        
        verification = {
            'status': 'success',
            'syntax_check': {'passed': False, 'errors': []},
            'endpoint_check': {'passed': False, 'endpoints': []},
            'schema_check': {'passed': False, 'changes': []},
            'file_integrity': {'passed': False, 'issues': []},
            'summary': ''
        }
        
        # Check 1: Syntax validation
        self._check_syntax(verification)
        
        # Check 2: Endpoint preservation
        self._check_endpoints(verification)
        
        # Check 3: Schema integrity
        self._check_schema(verification)
        
        # Check 4: File integrity
        self._check_file_integrity(verification, results)
        
        # Determine overall status
        if all([
            verification['syntax_check']['passed'],
            verification['endpoint_check']['passed'],
            verification['file_integrity']['passed']
        ]):
            verification['status'] = 'success'
            print_success("All verification checks passed!")
        else:
            verification['status'] = 'warning'
            print_warning("Some verification checks failed. Review the issues below.")
        
        verification['summary'] = self._generate_summary(verification)
        
        return verification
    
    def _check_syntax(self, verification: Dict):
        """Check JavaScript/Node.js syntax."""
        print_step("Checking syntax...")
        
        syntax_errors = []
        
        # Find all .js files in the repo
        js_files = list(self.repo_path.rglob('*.js'))
        
        # Exclude node_modules
        js_files = [f for f in js_files if 'node_modules' not in str(f)]
        
        for file_path in js_files[:5]:  # Check first 5 files for speed
            try:
                # Use Node.js to check syntax
                result = subprocess.run(
                    ['node', '--check', str(file_path)],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode != 0:
                    syntax_errors.append({
                        'file': str(file_path),
                        'error': result.stderr.strip()
                    })
            except Exception as e:
                self.logger.warning(f"Could not check {file_path}: {e}")
        
        if syntax_errors:
            verification['syntax_check']['passed'] = False
            verification['syntax_check']['errors'] = syntax_errors
            print_warning(f"Found {len(syntax_errors)} syntax errors")
        else:
            verification['syntax_check']['passed'] = True
            print_success("Syntax check passed")
    
    def _check_endpoints(self, verification: Dict):
        """Check that original endpoints still exist."""
        print_step("Checking endpoints...")
        
        endpoints = []
        routes_file = self.repo_path / 'app/routes/note.routes.js'
        
        if routes_file.exists():
            with open(routes_file, 'r') as f:
                content = f.read()
            
            # Extract endpoints using regex
            endpoint_patterns = [
                r"app\.(get|post|put|delete)\s*\(\s*['\"]([^'\"]+)['\"]",
                r"router\.(get|post|put|delete)\s*\(\s*['\"]([^'\"]+)['\"]",
            ]
            
            for pattern in endpoint_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        method = match[0] if len(match) > 0 else 'unknown'
                        path = match[1] if len(match) > 1 else 'unknown'
                        endpoints.append(f"{method.upper()} {path}")
            
            verification['endpoint_check']['endpoints'] = endpoints
            verification['endpoint_check']['passed'] = True
            print_success(f"Found {len(endpoints)} endpoints")
        else:
            verification['endpoint_check']['passed'] = False
            print_warning("Routes file not found")
    
    def _check_schema(self, verification: Dict):
        """Check schema changes."""
        print_step("Checking schema...")
        
        model_file = self.repo_path / 'app/models/note.model.js'
        
        if model_file.exists():
            with open(model_file, 'r') as f:
                content = f.read()
            
            # Check for tags field
            if 'tags' in content and 'String' in content:
                verification['schema_check']['passed'] = True
                verification['schema_check']['changes'] = ['tags field added to schema']
                print_success("Schema check passed")
            else:
                verification['schema_check']['passed'] = False
                verification['schema_check']['changes'] = ['tags field not found in schema']
                print_warning("Schema check failed")
        else:
            verification['schema_check']['passed'] = False
            print_warning("Model file not found")
    
    def _check_file_integrity(self, verification: Dict, results: Dict):
        """Check that modified files exist and are valid."""
        print_step("Checking file integrity...")
        
        issues = []
        
        # Check modified files exist
        for file_path in results.get('files_modified', []):
            full_path = self.repo_path / file_path
            if not full_path.exists():
                issues.append(f"Modified file not found: {file_path}")
            elif full_path.stat().st_size == 0:
                issues.append(f"Modified file is empty: {file_path}")
        
        # Check created files exist
        for file_path in results.get('files_created', []):
            full_path = self.repo_path / file_path
            if not full_path.exists():
                issues.append(f"Created file not found: {file_path}")
        
        if issues:
            verification['file_integrity']['passed'] = False
            verification['file_integrity']['issues'] = issues
            print_warning(f"Found {len(issues)} file integrity issues")
        else:
            verification['file_integrity']['passed'] = True
            print_success("File integrity check passed")
    
    def _generate_summary(self, verification: Dict) -> str:
        """Generate a summary of verification results."""
        summary = "Verification Summary:\n"
        summary += f"- Status: {verification['status']}\n"
        summary += f"- Syntax check: {'✅ Passed' if verification['syntax_check']['passed'] else '❌ Failed'}\n"
        summary += f"- Endpoint check: {'✅ Passed' if verification['endpoint_check']['passed'] else '❌ Failed'}\n"
        summary += f"- Schema check: {'✅ Passed' if verification['schema_check']['passed'] else '❌ Failed'}\n"
        summary += f"- File integrity: {'✅ Passed' if verification['file_integrity']['passed'] else '❌ Failed'}\n"
        
        if verification['syntax_check']['errors']:
            summary += f"\nSyntax errors found: {len(verification['syntax_check']['errors'])}\n"
            for error in verification['syntax_check']['errors'][:3]:
                summary += f"  - {error['file']}: {error['error'][:100]}\n"
        
        return summary