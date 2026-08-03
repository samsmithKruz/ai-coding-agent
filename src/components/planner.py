"""Execution planner using Gemini to generate step-by-step plans"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime

from ..llm import GeminiClient
from ..llm.prompt_loader import get_planning_prompt
from ..utils.logger import get_logger
from ..utils.display import print_info, print_success, print_step, print_error, print_plan

class Planner:
    """Generates execution plans for modifying the codebase."""
    
    def __init__(self, use_mock: bool = False):
        """
        Initialize the planner.
        
        Args:
            use_mock: If True, use mock responses instead of calling Gemini
        """
        self.logger = get_logger()
        self.use_mock = use_mock
        
        # Initialize Gemini client
        self.llm = None
        if not use_mock:
            try:
                self.llm = GeminiClient()
                print_success("Gemini client initialized for planning")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Gemini: {e}")
                self.logger.info("Falling back to mock mode")
                self.use_mock = True
    
    def generate_plan(self, user_request: str, analysis: Dict) -> Dict:
        """
        Generate an execution plan based on user request and analysis.
        
        Args:
            user_request: The user's request
            analysis: Analysis from the Analyzer component
        
        Returns:
            Execution plan with steps, files, and actions
        """
        print_step("Generating execution plan...")
        
        if self.use_mock:
            plan = self._mock_plan_generation(user_request, analysis)
        else:
            try:
                plan = self._llm_plan_generation(user_request, analysis)
            except Exception as e:
                self.logger.error(f"LLM plan generation failed: {e}")
                self.logger.info("Falling back to mock plan")
                plan = self._mock_plan_generation(user_request, analysis)
        
        # Validate the plan
        if self._validate_plan(plan):
            print_success("Plan generated successfully!")
            return plan
        else:
            print_error("Plan validation failed. Using mock plan.")
            return self._mock_plan_generation(user_request, analysis)
    
    def _llm_plan_generation(self, user_request: str, analysis: Dict) -> Dict:
        """Generate plan using Gemini."""
        prompt = get_planning_prompt(user_request, analysis)
        response = self.llm.generate(prompt)
        
        # Try to parse as JSON
        try:
            # Find JSON in response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                plan = json.loads(json_match.group(0))
                return plan
            else:
                raise ValueError("No JSON found in response")
        except Exception as e:
            self.logger.warning(f"Failed to parse LLM response as JSON: {e}")
            # Fallback to extracting structured data from text
            return self._extract_plan_from_text(response)
    
    def _extract_plan_from_text(self, response: str) -> Dict:
        """Extract plan structure from text response."""
        # Simple extraction - just create a basic structure
        plan = {
            "overview": "Implementation plan extracted from analysis",
            "steps": [],
            "new_files": [],
            "summary": "Plan generated from text response"
        }
        
        # Look for step indicators
        lines = response.split('\n')
        step_counter = 1
        for line in lines:
            if 'step' in line.lower() or 'file' in line.lower() or 'modify' in line.lower():
                plan["steps"].append({
                    "id": f"step-{step_counter}",
                    "file": "unknown",
                    "action": "modify",
                    "description": line.strip(),
                    "changes": ["Implementation to be determined"],
                    "dependencies": []
                })
                step_counter += 1
        
        return plan
    
    def _mock_plan_generation(self, user_request: str, analysis: Dict) -> Dict:
        """Generate a mock plan based on the user request and analysis."""
        
        # Check if request is about organization/search
        is_organization = 'organi' in user_request.lower()
        is_search = 'search' in user_request.lower()
        
        steps = []
        
        if is_organization or is_search:
            # Add tags field to schema
            steps.append({
                "id": "step-1",
                "file": "app/models/note.model.js",
                "action": "modify",
                "description": "Add tags field to note schema for organization",
                "changes": [
                    "Add 'tags' field of type [String] to NoteSchema",
                    "Add text index for search on title, content, and tags",
                    "Preserve existing fields and timestamps"
                ],
                "dependencies": []
            })
            
            # Enhance findAll endpoint for search/filter
            steps.append({
                "id": "step-2",
                "file": "app/controllers/note.controller.js",
                "action": "modify",
                "description": "Enhance findAll endpoint with search and filter capabilities",
                "changes": [
                    "Add query parameter support for 'search' (text search)",
                    "Add query parameter support for 'tag' (tag filtering)",
                    "Build dynamic query based on parameters",
                    "Preserve existing functionality when no parameters provided"
                ],
                "dependencies": ["step-1"]
            })
            
            # Add getTags endpoint
            steps.append({
                "id": "step-3",
                "file": "app/controllers/note.controller.js",
                "action": "add-function",
                "description": "Add getAllTags function to get all unique tags",
                "changes": [
                    "Add getAllTags function using distinct() on tags field",
                    "Handle errors and return empty array if no tags"
                ],
                "dependencies": ["step-1"]
            })
            
            # Update routes
            steps.append({
                "id": "step-4",
                "file": "app/routes/note.routes.js",
                "action": "modify",
                "description": "Add new route for tags endpoint",
                "changes": [
                    "Add GET /notes/tags route for getting all tags",
                    "Keep all existing routes intact"
                ],
                "dependencies": ["step-3"]
            })
            
            # Update create and update to handle tags
            steps.append({
                "id": "step-5",
                "file": "app/controllers/note.controller.js",
                "action": "modify",
                "description": "Update create and update functions to handle tags",
                "changes": [
                    "Add 'tags' to note creation with default empty array",
                    "Update note update to support tags",
                    "Maintain backward compatibility"
                ],
                "dependencies": ["step-1"]
            })
        
        plan = {
            "overview": f"Implement feature: {user_request}",
            "steps": steps,
            "new_files": [],
            "summary": f"Plan generated for: {user_request}. Will add tags and search capabilities to the notes API.",
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "feature_type": "organization_and_search" if (is_organization or is_search) else "general",
                "files_affected": len(set(s.get('file', '') for s in steps))
            }
        }
        
        return plan
    
    def _validate_plan(self, plan: Dict) -> bool:
        """Validate that the plan has the required structure."""
        if not isinstance(plan, dict):
            return False
        
        if 'steps' not in plan or not isinstance(plan['steps'], list):
            return False
        
        if len(plan['steps']) == 0:
            return False
        
        # Check each step has required fields
        for step in plan['steps']:
            if not all(key in step for key in ['file', 'action', 'description']):
                return False
        
        return True
    
    def display_plan(self, plan: Dict):
        """Display the plan in a readable format."""
        print_plan(plan)
        
        # Additional details
        print_info(f"📋 Total steps: {len(plan.get('steps', []))}")
        print_info(f"📁 Files affected: {len(set(s.get('file', '') for s in plan.get('steps', [])))}")
        
        if plan.get('new_files'):
            print_info(f"📄 New files to create: {len(plan.get('new_files', []))}")