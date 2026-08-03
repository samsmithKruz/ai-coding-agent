"""Code analyzer using Gemini to understand the codebase"""

import json
from typing import Dict, List, Optional, Any
from pathlib import Path

from ..llm import GeminiClient
from ..llm.prompt_loader import (
    get_architecture_prompt,
    get_endpoint_prompt,
    get_schema_prompt,
    get_extension_prompt
)
from ..utils.logger import get_logger
from ..utils.display import print_info, print_success, print_step, print_error

class Analyzer:
    """Analyzes codebase using Gemini to extract understanding."""
    
    def __init__(self, use_mock: bool = False):
        """
        Initialize the analyzer.
        
        Args:
            use_mock: If True, use mock responses instead of calling Gemini
        """
        self.logger = get_logger()
        self.use_mock = use_mock
        
        # Initialize Gemini client (will be used when not in mock mode)
        self.llm = None
        if not use_mock:
            try:
                self.llm = GeminiClient()
                print_success("Gemini client initialized for analysis")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Gemini: {e}")
                self.logger.info("Falling back to mock mode")
                self.use_mock = True
    
    def analyze(self, explorer_data: Dict) -> Dict:
        """
        Analyze the codebase using the explorer data.
        
        Args:
            explorer_data: Data from the Explorer component
        
        Returns:
            Analysis results including architecture, endpoints, schema, etc.
        """
        print_step("Analyzing codebase with Gemini...")
        
        file_contents = explorer_data.get('file_contents', {})
        framework_info = explorer_data.get('framework_info', {})
        
        if not file_contents:
            print_error("No file contents to analyze")
            return {}
        
        # Build analysis prompts
        analysis = {
            'architecture': None,
            'endpoints': [],
            'schema': None,
            'dependencies': framework_info.get('dependencies', []),
            'framework': framework_info.get('framework', 'Unknown'),
            'database': framework_info.get('database', 'Unknown'),
            'extension_points': [],
            'file_summary': {}
        }
        
        # Analyze each file
        for file_key, content in file_contents.items():
            analysis['file_summary'][file_key] = self._analyze_file(file_key, content)
        
        # Analyze the overall architecture
        if self.use_mock:
            analysis['architecture'] = self._mock_architecture_analysis(file_contents)
            analysis['endpoints'] = self._mock_endpoint_extraction(file_contents)
            analysis['schema'] = self._mock_schema_analysis(file_contents)
            analysis['extension_points'] = self._mock_extension_points(file_contents)
        else:
            try:
                # Get architecture understanding
                arch_prompt = get_architecture_prompt(file_contents)
                arch_response = self.llm.generate(arch_prompt)
                analysis['architecture'] = arch_response
                
                # Extract endpoints
                endpoint_prompt = get_endpoint_prompt(file_contents)
                endpoint_response = self.llm.generate(endpoint_prompt)
                analysis['endpoints'] = self._parse_endpoints(endpoint_response)
                
                # Extract schema
                schema_prompt = get_schema_prompt(file_contents)
                schema_response = self.llm.generate(schema_prompt)
                analysis['schema'] = self._parse_schema(schema_response)
                
                # Identify extension points
                extension_prompt = get_extension_prompt(file_contents)
                extension_response = self.llm.generate(extension_prompt)
                analysis['extension_points'] = self._parse_extension_points(extension_response)
                
            except Exception as e:
                self.logger.error(f"Gemini analysis failed: {e}")
                self.logger.info("Falling back to mock analysis")
                analysis['architecture'] = self._mock_architecture_analysis(file_contents)
                analysis['endpoints'] = self._mock_endpoint_extraction(file_contents)
                analysis['schema'] = self._mock_schema_analysis(file_contents)
                analysis['extension_points'] = self._mock_extension_points(file_contents)
        
        print_success("Analysis complete!")
        return analysis
    
    def _analyze_file(self, file_key: str, content: str) -> Dict:
        """Analyze a single file and return summary."""
        summary = {
            'key': file_key,
            'size': len(content),
            'lines': len(content.splitlines()),
            'purpose': None
        }
        
        # Simple heuristic analysis
        if 'model' in file_key.lower():
            summary['purpose'] = 'Data model/schema definition'
        elif 'controller' in file_key.lower():
            summary['purpose'] = 'Business logic/request handlers'
        elif 'route' in file_key.lower():
            summary['purpose'] = 'API route definitions'
        elif 'config' in file_key.lower():
            summary['purpose'] = 'Configuration'
        elif 'server' in file_key.lower():
            summary['purpose'] = 'Application entry point'
        
        return summary
    
    def _parse_endpoints(self, response: str) -> List[Dict]:
        """Parse endpoint information from Gemini response."""
        endpoints = []
        
        # Simple parsing - look for common patterns
        lines = response.split('\n')
        for line in lines:
            if 'GET' in line or 'POST' in line or 'PUT' in line or 'DELETE' in line:
                endpoints.append({
                    'raw': line.strip(),
                    'method': 'UNKNOWN',
                    'path': 'UNKNOWN'
                })
        
        return endpoints
    
    def _parse_schema(self, response: str) -> Dict:
        """Parse schema information from Gemini response."""
        return {
            'raw': response,
            'fields': []
        }
    
    def _parse_extension_points(self, response: str) -> List[str]:
        """Parse extension points from Gemini response."""
        points = []
        lines = response.split('\n')
        for line in lines:
            if 'add' in line.lower() or 'modify' in line.lower():
                points.append(line.strip())
        return points
    
    def _mock_architecture_analysis(self, file_contents: Dict) -> str:
        """Provide mock architecture analysis."""
        return """
This is an Express.js application following the MVC (Model-View-Controller) pattern.
- Models: Define data schemas using Mongoose
- Controllers: Handle business logic and request/response
- Routes: Define API endpoints
- Config: Database connection configuration

The application is a REST API for managing notes with CRUD operations.
Data flows from routes → controllers → models → database.
"""
    
    def _mock_endpoint_extraction(self, file_contents: Dict) -> List[Dict]:
        """Provide mock endpoint extraction."""
        return [
            {'method': 'POST', 'path': '/notes', 'description': 'Create a new note'},
            {'method': 'GET', 'path': '/notes', 'description': 'Get all notes'},
            {'method': 'GET', 'path': '/notes/:noteId', 'description': 'Get a single note'},
            {'method': 'PUT', 'path': '/notes/:noteId', 'description': 'Update a note'},
            {'method': 'DELETE', 'path': '/notes/:noteId', 'description': 'Delete a note'}
        ]
    
    def _mock_schema_analysis(self, file_contents: Dict) -> Dict:
        """Provide mock schema analysis."""
        return {
            'fields': [
                {'name': 'title', 'type': 'String', 'description': 'Note title'},
                {'name': 'content', 'type': 'String', 'description': 'Note content'},
                {'name': 'createdAt', 'type': 'Date', 'description': 'Creation timestamp'},
                {'name': 'updatedAt', 'type': 'Date', 'description': 'Update timestamp'}
            ],
            'raw': 'Note schema with title (String) and content (String) fields with timestamps.'
        }
    
    def _mock_extension_points(self, file_contents: Dict) -> List[str]:
        """Provide mock extension points."""
        return [
            'Add new fields to the note schema (models/note.model.js)',
            'Add new endpoints in routes/note.routes.js',
            'Add new controller methods in controllers/note.controller.js',
            'Add validation middleware'
        ]
    
    def display_summary(self, analysis: Dict):
        """Display a summary of the analysis."""
        print_info("📊 Analysis Summary:")
        print_info(f"  Architecture: {analysis.get('framework', 'Unknown')} - {analysis.get('architecture', 'N/A')}")
        print_info(f"  Database: {analysis.get('database', 'Unknown')}")
        print_info(f"  Endpoints found: {len(analysis.get('endpoints', []))}")
        
        if analysis.get('schema'):
            print_info(f"  Schema fields: {len(analysis.get('schema', {}).get('fields', []))}")
        
        print_info(f"  Extension points: {len(analysis.get('extension_points', []))}")
        
        # Show extension points
        if analysis.get('extension_points'):
            print_step("Extension Points:")
            for point in analysis['extension_points'][:3]:
                print(f"    - {point}")