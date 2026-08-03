"""Tests for the Planner component"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Planner
from src.utils.display import print_header, print_success, print_error, print_info


class TestPlanner:
    """Test the Planner component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Planner")
        
        self.test_planner_initialization()
        self.test_planner_mock_mode()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_planner_initialization(self):
        """Test planner initialization."""
        try:
            planner = Planner(use_mock=True)
            if planner:
                self.passed += 1
                print_success("✅ Planner initialization passed")
            else:
                self.failed += 1
                print_error("❌ Planner initialization failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Planner initialization error: {e}")
    
    def test_planner_mock_mode(self):
        """Test planner in mock mode."""
        try:
            planner = Planner(use_mock=True)
            
            mock_analysis = {
                'framework': 'Express.js',
                'database': 'MongoDB',
                'endpoints': ['GET /notes', 'POST /notes']
            }
            
            result = planner.generate_plan(
                "Add tags and search to notes",
                mock_analysis
            )
            
            if result and result.get('steps') and len(result['steps']) > 0:
                self.passed += 1
                print_success(f"✅ Planner mock mode passed - generated {len(result['steps'])} steps")
            else:
                self.failed += 1
                print_error("❌ Planner mock mode failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Planner mock mode error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestPlanner()
    return tester.run()


if __name__ == "__main__":
    run_tests()
