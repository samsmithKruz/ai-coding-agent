"""Tests for the Reporter component"""

import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Reporter
from src.utils.display import print_header, print_success, print_error, print_info


class TestReporter:
    """Test the Reporter component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Reporter")
        
        self.test_reporter_initialization()
        self.test_reporter_generate_report()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_reporter_initialization(self):
        """Test reporter initialization."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                reporter = Reporter(tmpdir, "test_output")
                if reporter:
                    self.passed += 1
                    print_success("✅ Reporter initialization passed")
                else:
                    self.failed += 1
                    print_error("❌ Reporter initialization failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Reporter initialization error: {e}")
    
    def test_reporter_generate_report(self):
        """Test report generation."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                reporter = Reporter(tmpdir, "test_output")
                
                mock_state = {
                    'plan': {
                        'overview': 'Test plan',
                        'steps': []
                    },
                    'results': {
                        'status': 'success',
                        'files_modified': [],
                        'files_created': [],
                        'changes': []
                    },
                    'analysis': {
                        'framework': 'Express.js',
                        'database': 'MongoDB'
                    }
                }
                
                report = reporter.generate_report(mock_state)
                
                if report and 'summary' in report:
                    self.passed += 1
                    print_success("✅ Reporter generate report passed")
                    
                    # Check if files were created
                    output_dir = Path(tmpdir) / 'test_output'
                    if output_dir.exists():
                        print_info(f"   Output directory created: {output_dir}")
                else:
                    self.failed += 1
                    print_error("❌ Reporter generate report failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Reporter generate report error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestReporter()
    return tester.run()


if __name__ == "__main__":
    run_tests()
