#!/usr/bin/env python3
"""Main entry point for the AI Coding Agent"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src import run_agent
from tests.test_doctor import Doctor


def main():
    """Main entry point with command support."""
    parser = argparse.ArgumentParser(description='AI Coding Agent')
    parser.add_argument(
        'command',
        nargs='?',
        default='run',
        choices=['run', 'doctor', 'test'],
        help='Command to run: run (default), doctor, or test'
    )
    parser.add_argument(
        '--repo-path',
        help='Path to the repository'
    )
    parser.add_argument(
        '--request',
        help='User request'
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
    
    if args.command == 'doctor':
        # Run health check
        doctor = Doctor()
        results = doctor.run()
        sys.exit(0 if results['failed'] == 0 else 1)
    
    elif args.command == 'test':
        # Run tests
        print("🧪 Running tests...")
        from tests.test_integration import TestIntegration
        tester = TestIntegration()
        success = tester.run()
        sys.exit(0 if success else 1)
    
    else:
        # Run the agent
        run_agent()


if __name__ == "__main__":
    main()
