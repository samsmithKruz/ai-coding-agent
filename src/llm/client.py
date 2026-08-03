"""Gemini API client wrapper for the AI Coding Agent"""

import google.generativeai as genai
from typing import Optional, Dict, Any, List
import json
import time

from ..config import get_config
from ..utils.logger import get_logger
from ..utils.display import print_info, print_error, print_warning

class GeminiClient:
    """Wrapper for Google Gemini API with retry logic and error handling."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize the Gemini client."""
        self.logger = get_logger()
        
        # Get configuration
        config = get_config()
        gemini_config = config.get_gemini_config()
        
        # Use provided values or fall back to config
        self.api_key = api_key or gemini_config.get('api_key')
        self.model_name = model or gemini_config.get('model', 'gemini-2.0-flash')
        self.temperature = gemini_config.get('temperature', 0.3)
        self.max_tokens = gemini_config.get('max_tokens', 4096)
        
        # Validate API key
        if not self.api_key:
            raise ValueError(
                "Gemini API key not found. Please set GEMINI_API_KEY in .env file"
            )
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        
        print_info(f"Gemini client initialized with model: {self.model_name}")
    
    def generate(
        self, 
        prompt: str, 
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        retries: int = 3
    ) -> str:
        """
        Generate a response from Gemini with retry logic.
        
        Args:
            prompt: The prompt to send to Gemini
            temperature: Override default temperature
            max_tokens: Override default max tokens
            retries: Number of retry attempts on failure
        
        Returns:
            The generated text response
        """
        temp = temperature if temperature is not None else self.temperature
        max_tok = max_tokens if max_tokens is not None else self.max_tokens
        
        for attempt in range(retries):
            try:
                self.logger.debug(f"Sending prompt to Gemini (attempt {attempt + 1})")
                self.logger.debug(f"Prompt length: {len(prompt)} characters")
                
                # Generate response
                response = self.model.generate_content(
                    prompt,
                    generation_config={
                        'temperature': temp,
                        'max_output_tokens': max_tok,
                    }
                )
                
                # Check if response is valid
                if response.text:
                    self.logger.debug(f"Response length: {len(response.text)} characters")
                    return response.text
                else:
                    raise ValueError("Empty response from Gemini")
                    
            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < retries - 1:
                    # Exponential backoff
                    wait_time = 2 ** attempt
                    self.logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"All {retries} attempts failed")
                    raise RuntimeError(f"Gemini API failed after {retries} attempts: {str(e)}")
    
    def generate_structured(
        self, 
        prompt: str,
        schema: Dict[str, Any],
        temperature: Optional[float] = None,
        retries: int = 3
    ) -> Dict[str, Any]:
        """
        Generate a structured JSON response from Gemini.
        
        Args:
            prompt: The prompt to send
            schema: Expected JSON schema
            temperature: Override default temperature
            retries: Number of retry attempts
        
        Returns:
            Parsed JSON dictionary
        """
        # Add schema instruction to prompt
        schema_prompt = f"""
{prompt}

IMPORTANT: Return your response as a valid JSON object that matches this schema:
{json.dumps(schema, indent=2)}

Response must be ONLY the JSON object, no other text.
"""
        
        response = self.generate(schema_prompt, temperature, retries=retries)
        
        # Try to parse JSON
        try:
            # Find JSON in the response (in case there's extra text)
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                response = json_match.group(0)
            
            data = json.loads(response)
            return data
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {e}")
            self.logger.debug(f"Raw response: {response}")
            raise ValueError(f"Could not parse Gemini response as JSON: {e}")
    
    def analyze_code(
        self,
        file_contents: Dict[str, str],
        questions: List[str]
    ) -> str:
        """
        Analyze code files with specific questions.
        
        Args:
            file_contents: Dict of filename -> content
            questions: List of questions to answer
        
        Returns:
            Analysis response from Gemini
        """
        # Build the prompt
        prompt = "You are analyzing a codebase. Below are the key files:\n\n"
        
        for filename, content in file_contents.items():
            prompt += f"=== {filename} ===\n"
            prompt += content
            prompt += "\n\n"
        
        prompt += "Please answer these questions based on the code above:\n"
        for i, question in enumerate(questions, 1):
            prompt += f"{i}. {question}\n"
        
        prompt += "\nProvide a clear, structured analysis."
        
        return self.generate(prompt)
    
    def generate_code_modification(
        self,
        original_code: str,
        file_path: str,
        instruction: str
    ) -> str:
        """
        Generate a modified version of a code file.
        
        Args:
            original_code: Original file content
            file_path: Path to the file (for context)
            instruction: What to change
        
        Returns:
            Modified code
        """
        prompt = f"""
You are modifying a code file. Here are the details:

File: {file_path}

Current content:
```
{original_code}
```

Instructions for modification:
{instruction}

IMPORTANT RULES:
1. Keep ALL existing code and functionality
2. Only add the new features described above
3. Do NOT remove or change any existing code unless specifically instructed
4. Return ONLY the complete modified file content
5. Do NOT wrap in markdown code blocks
6. Preserve all imports, exports, and existing structure

Return the complete modified file:
"""
        
        return self.generate(prompt, temperature=0.2)