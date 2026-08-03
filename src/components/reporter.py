"""Reporter that generates summary of changes made to the codebase"""

import json
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

from ..utils.logger import get_logger
from ..utils.display import (
    print_info, print_success, print_step, 
    print_header, print_table, print_markdown
)

class Reporter:
    """Generates reports and summaries of the agent's work."""
    
    def __init__(self, repo_path: str, output_dir: str = "output"):
        """
        Initialize the reporter.
        
        Args:
            repo_path: Path to the repository
            output_dir: Directory to save reports
        """
        self.repo_path = Path(repo_path).resolve()
        self.output_dir = Path(output_dir)
        self.logger = get_logger()
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print_info(f"Reporter initialized. Output will be saved to: {self.output_dir}")
    
    def generate_report(self, state: Dict) -> Dict:
        """
        Generate a comprehensive report of the agent's work.
        
        Args:
            state: Complete state from the agent pipeline
        
        Returns:
            Report data
        """
        print_step("Generating report...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'repository': str(self.repo_path),
            'summary': self._generate_summary(state),
            'details': self._generate_details(state),
            'files': self._generate_file_summary(state),
            'next_steps': self._generate_next_steps(state)
        }
        
        # Save report files
        self._save_report(report)
        self._save_summary_markdown(report)
        self._save_plan_json(state)
        
        # Display summary
        self._display_summary(report)
        
        print_success(f"Report generated and saved to: {self.output_dir}")
        
        return report
    
    def _generate_summary(self, state: Dict) -> Dict:
        """Generate a high-level summary."""
        plan = state.get('plan', {})
        results = state.get('results', {})
        analysis = state.get('analysis', {})
        
        return {
            'overview': plan.get('overview', 'No overview available'),
            'status': results.get('status', 'unknown'),
            'files_modified': len(results.get('files_modified', [])),
            'files_created': len(results.get('files_created', [])),
            'changes_applied': len(results.get('changes', [])),
            'framework': analysis.get('framework', 'Unknown'),
            'database': analysis.get('database', 'Unknown')
        }
    
    def _generate_details(self, state: Dict) -> Dict:
        """Generate detailed information about changes."""
        results = state.get('results', {})
        
        return {
            'changes': results.get('changes', []),
            'files_modified': results.get('files_modified', []),
            'files_created': results.get('files_created', []),
            'files_failed': results.get('files_failed', [])
        }
    
    def _generate_file_summary(self, state: Dict) -> List[Dict]:
        """Generate summary of each file changed."""
        results = state.get('results', {})
        file_summary = []
        
        for file_path in results.get('files_modified', []):
            full_path = self.repo_path / file_path
            if full_path.exists():
                file_summary.append({
                    'path': file_path,
                    'action': 'modified',
                    'size': full_path.stat().st_size,
                    'lines': len(full_path.read_text().splitlines())
                })
        
        for file_path in results.get('files_created', []):
            full_path = self.repo_path / file_path
            if full_path.exists():
                file_summary.append({
                    'path': file_path,
                    'action': 'created',
                    'size': full_path.stat().st_size,
                    'lines': len(full_path.read_text().splitlines())
                })
        
        return file_summary
    
    def _generate_next_steps(self, state: Dict) -> List[str]:
        """Generate recommendations for next steps."""
        steps = []
        
        # Suggest testing
        steps.append("Test the new endpoints:")
        steps.append("  - GET /notes?search=keyword")
        steps.append("  - GET /notes?tag=work")
        steps.append("  - GET /notes/tags")
        steps.append("  - POST /notes with 'tags' field")
        
        # Suggest validation
        steps.append("Validate the changes:")
        steps.append("  - Run the application: npm start")
        steps.append("  - Test CRUD operations still work")
        steps.append("  - Verify new features work as expected")
        
        # Suggest commit
        steps.append("Commit the changes:")
        steps.append("  - git add .")
        steps.append("  - git commit -m 'Add tags and search functionality'")
        
        return steps
    
    def _save_report(self, report: Dict):
        """Save report as JSON."""
        report_file = self.output_dir / 'report.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        self.logger.info(f"Report saved to: {report_file}")
    
    def _save_summary_markdown(self, report: Dict):
        """Save summary as Markdown."""
        summary_file = self.output_dir / 'summary.md'
        
        content = f"""# AI Coding Agent - Summary Report

**Generated:** {report['timestamp']}
**Repository:** {report['repository']}

## Overview

{report['summary']['overview']}

**Status:** {report['summary']['status']}
**Files Modified:** {report['summary']['files_modified']}
**Files Created:** {report['summary']['files_created']}
**Changes Applied:** {report['summary']['changes_applied']}

## Framework Details

- **Framework:** {report['summary']['framework']}
- **Database:** {report['summary']['database']}

## Files Modified/Created

"""
        
        for file_info in report['files']:
            content += f"- **{file_info['path']}** ({file_info['action']}) - {file_info['lines']} lines, {file_info['size']} bytes\n"
        
        content += "\n## Changes Made\n\n"
        
        for change in report['details']['changes']:
            content += f"### {change.get('action', 'unknown').title()}: {change.get('file', 'unknown')}\n"
            content += f"**Description:** {change.get('description', 'No description')}\n\n"
        
        content += "\n## Next Steps\n\n"
        
        for step in report['next_steps']:
            content += f"- {step}\n"
        
        content += "\n## Verification\n\n"
        content += "Please verify the changes by:\n"
        content += "1. Running the application\n"
        content += "2. Testing the new endpoints\n"
        content += "3. Checking that existing functionality still works\n"
        
        with open(summary_file, 'w') as f:
            f.write(content)
        
        self.logger.info(f"Summary saved to: {summary_file}")
    
    def _save_plan_json(self, state: Dict):
        """Save the execution plan as JSON."""
        plan = state.get('plan', {})
        plan_file = self.output_dir / 'plan.json'
        
        with open(plan_file, 'w') as f:
            json.dump(plan, f, indent=2)
        
        self.logger.info(f"Plan saved to: {plan_file}")
    
    def _display_summary(self, report: Dict):
        """Display summary in the console."""
        print_header("📊 Summary Report")
        
        print_info(f"Status: {report['summary']['status']}")
        print_info(f"Files Modified: {report['summary']['files_modified']}")
        print_info(f"Files Created: {report['summary']['files_created']}")
        print_info(f"Changes Applied: {report['summary']['changes_applied']}")
        
        print("\n📝 Changes:")
        for change in report['details']['changes'][:5]:
            print(f"  - {change.get('action')}: {change.get('file')}")
        
        if report['files']:
            print("\n📁 Files Affected:")
            for file_info in report['files'][:5]:
                print(f"  - {file_info['path']} ({file_info['action']})")
        
        print("\n📋 Next Steps:")
        for step in report['next_steps'][:3]:
            print(f"  - {step}")
        
        print(f"\n📄 Full report saved to: {self.output_dir}/summary.md")