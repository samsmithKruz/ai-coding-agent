"""Configuration management for the AI Coding Agent"""

import os
from pathlib import Path
import yaml
from dotenv import load_dotenv
from typing import Dict, Any, Optional

class Config:
    """Configuration manager that loads from .env and config.yaml"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration."""
        # Load environment variables
        load_dotenv()
        
        # Load YAML config
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.yaml"
        
        self.config_path = Path(config_path)
        self._load_config()
    
    def _load_config(self):
        """Load configuration from files."""
        # Load YAML
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = {}
        
        # Override with environment variables
        self._override_from_env()
    
    def _override_from_env(self):
        """Override config with environment variables."""
        # Gemini API key
        if os.getenv('GEMINI_API_KEY'):
            self.config['gemini_api_key'] = os.getenv('GEMINI_API_KEY')
        
        # Model
        if os.getenv('GEMINI_MODEL'):
            self.config['llm']['model'] = os.getenv('GEMINI_MODEL')
        
        # Log level
        if os.getenv('LOG_LEVEL'):
            self.config['log_level'] = os.getenv('LOG_LEVEL')
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_gemini_config(self) -> Dict[str, Any]:
        """Get Gemini configuration."""
        return {
            'api_key': self.get('gemini_api_key'),
            'model': self.get('llm.model', 'gemini-2.0-flash'),
            'temperature': self.get('llm.temperature', 0.3),
            'max_tokens': self.get('llm.max_tokens', 4096)
        }
    
    def get_agent_config(self) -> Dict[str, Any]:
        """Get agent behavior configuration."""
        return {
            'interactive': self.get('agent.interactive', True),
            'ask_confirmation': self.get('agent.ask_confirmation', True),
            'create_backup': self.get('agent.create_backup', True)
        }
    
    def get_output_config(self) -> Dict[str, Any]:
        """Get output configuration."""
        return {
            'dir': self.get('output.dir', 'output'),
            'backup_dir': self.get('output.backup_dir', '.agent_backup'),
            'plan_file': self.get('output.plan_file', 'plan.json'),
            'summary_file': self.get('output.summary_file', 'summary.md'),
            'log_file': self.get('output.log_file', 'agent.log')
        }
    
    def get_ignore_patterns(self) -> list:
        """Get list of patterns to ignore during exploration."""
        return self.get('ignore_patterns', [
            'node_modules', '.git', '.env', '.vscode',
            '__pycache__', 'dist', 'build'
        ])
    
    def get_read_extensions(self) -> list:
        """Get list of file extensions to read."""
        return self.get('read_extensions', [
            '.js', '.json', '.html', '.css', '.yaml', '.yml'
        ])

# Global config instance
_config = None

def get_config() -> Config:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config