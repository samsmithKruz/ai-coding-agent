"""Repository explorer for the AI Coding Agent"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Set
import json

from ..config import get_config
from ..utils.logger import get_logger
from ..utils.display import print_info, print_success, print_step, print_file_tree

class Explorer:
    """Explores and understands the repository structure."""
    
    def __init__(self, repo_path: str):
        """Initialize the explorer with a repository path."""
        self.repo_path = Path(repo_path).resolve()
        self.logger = get_logger()
        self.config = get_config()
        
        # Get ignore patterns from config
        self.ignore_patterns = set(self.config.get_ignore_patterns())
        self.read_extensions = set(self.config.get_read_extensions())
        
        # Store discovered information
        self.file_tree = {}
        self.key_files = {}
        self.file_contents = {}
        self.framework_info = {}
        
        print_info(f"Explorer initialized for: {self.repo_path}")
    
    def validate_repo(self) -> bool:
        """Validate that the repository exists and is accessible."""
        if not self.repo_path.exists():
            print_info(f"❌ Repository path does not exist: {self.repo_path}")
            return False
        
        if not self.repo_path.is_dir():
            print_info(f"❌ Path is not a directory: {self.repo_path}")
            return False
        
        print_success(f"✅ Repository validated: {self.repo_path}")
        return True
    
    def scan(self) -> Dict:
        """Scan the repository and build a file tree."""
        print_step("Scanning repository structure...")
        
        if not self.validate_repo():
            return {}
        
        # Build file tree
        self.file_tree = self._build_file_tree(self.repo_path)
        
        # Identify key files
        self.key_files = self._identify_key_files()
        
        # Read file contents
        self.file_contents = self._read_file_contents()
        
        # Detect framework
        self.framework_info = self._detect_framework()
        
        print_success(f"✅ Found {len(self.file_contents)} key files")
        
        return {
            'file_tree': self.file_tree,
            'key_files': self.key_files,
            'file_contents': self.file_contents,
            'framework_info': self.framework_info
        }
    
    def _build_file_tree(self, path: Path, level: int = 0) -> Dict:
        """Build a nested dictionary representing the file tree."""
        tree = {}
        
        try:
            for item in path.iterdir():
                # Skip ignored items
                if item.name in self.ignore_patterns:
                    continue
                
                if item.is_dir():
                    tree[item.name] = {
                        'type': 'directory',
                        'children': self._build_file_tree(item, level + 1)
                    }
                else:
                    tree[item.name] = {
                        'type': 'file',
                        'size': item.stat().st_size,
                        'extension': item.suffix
                    }
        except PermissionError:
            self.logger.warning(f"Permission denied: {path}")
        
        return tree
    
    def _identify_key_files(self) -> Dict[str, str]:
        """Identify important files in the repository."""
        key_files = {}
        
        # Common key files to look for
        patterns = {
            'package_json': 'package.json',
            'server': ['server.js', 'app.js', 'index.js', 'main.js'],
            'routes': ['routes/', 'app/routes/', 'src/routes/'],
            'models': ['models/', 'app/models/', 'src/models/'],
            'controllers': ['controllers/', 'app/controllers/', 'src/controllers/'],
            'config': ['config/', 'app/config/', 'src/config/'],
            'readme': ['README.md', 'readme.md']
        }
        
        # Search for each pattern
        for key, pattern in patterns.items():
            if isinstance(pattern, list):
                for p in pattern:
                    file_path = self.repo_path / p
                    if file_path.exists():
                        if file_path.is_file():
                            key_files[key] = str(file_path)
                        elif file_path.is_dir():
                            # Find first file in directory
                            for f in file_path.iterdir():
                                if f.is_file() and f.suffix in ['.js', '.json']:
                                    key_files[key] = str(f)
                                    break
                        break
            else:
                file_path = self.repo_path / pattern
                if file_path.exists() and file_path.is_file():
                    key_files[key] = str(file_path)
        
        return key_files
    
    def _read_file_contents(self) -> Dict[str, str]:
        """Read content of key files."""
        contents = {}
        
        for name, file_path in self.key_files.items():
            try:
                path = Path(file_path)
                if path.exists() and path.is_file():
                    with open(path, 'r', encoding='utf-8') as f:
                        contents[name] = f.read()
                    self.logger.debug(f"Read: {name} ({len(contents[name])} chars)")
            except Exception as e:
                self.logger.warning(f"Failed to read {file_path}: {e}")
        
        return contents
    
    def _detect_framework(self) -> Dict:
        """Detect framework and dependencies from the codebase."""
        framework_info = {
            'language': None,
            'framework': None,
            'database': None,
            'architecture': None,
            'dependencies': []
        }
        
        # Check package.json
        if 'package_json' in self.key_files:
            try:
                import json
                with open(self.key_files['package_json'], 'r') as f:
                    package_data = json.load(f)
                
                deps = package_data.get('dependencies', {})
                framework_info['dependencies'] = list(deps.keys())
                
                # Detect framework
                if 'express' in deps:
                    framework_info['language'] = 'JavaScript'
                    framework_info['framework'] = 'Express.js'
                elif 'koa' in deps:
                    framework_info['language'] = 'JavaScript'
                    framework_info['framework'] = 'Koa'
                elif 'fastify' in deps:
                    framework_info['language'] = 'JavaScript'
                    framework_info['framework'] = 'Fastify'
                
                # Detect database
                if 'mongoose' in deps:
                    framework_info['database'] = 'MongoDB'
                elif 'sequelize' in deps:
                    framework_info['database'] = 'SQL'
                elif 'prisma' in deps:
                    framework_info['database'] = 'SQL/Prisma'
                
            except Exception as e:
                self.logger.warning(f"Failed to parse package.json: {e}")
        
        # Detect architecture from file structure
        if 'routes' in self.key_files and 'models' in self.key_files and 'controllers' in self.key_files:
            framework_info['architecture'] = 'MVC'
        elif 'routes' in self.key_files and 'models' in self.key_files:
            framework_info['architecture'] = 'Model + Routes'
        
        return framework_info
    
    def display_summary(self):
        """Display a summary of what was found."""
        print_info(f"📁 Repository: {self.repo_path.name}")
        print_info(f"📊 Framework: {self.framework_info.get('framework', 'Unknown')}")
        print_info(f"🗄️ Database: {self.framework_info.get('database', 'Unknown')}")
        print_info(f"📐 Architecture: {self.framework_info.get('architecture', 'Unknown')}")
        print_info(f"📄 Key files found: {len(self.key_files)}")
        
        # Display file tree
        print("\n📂 File Tree:")
        print_file_tree(self.file_tree)