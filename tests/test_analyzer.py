"""Tests for the Analyzer component"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Analyzer
from src.utils.display import print_header, print_success, print_error, print_info


class TestAnalyzer:
    """Test the Analyzer component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Analyzer")
        
        self.test_analyzer_initialization()
        self.test_analyzer_mock_mode()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_analyzer_initialization(self):
        """Test analyzer initialization."""
        try:
            analyzer = Analyzer(use_mock=True)
            if analyzer:
                self.passed += 1
                print_success("✅ Analyzer initialization passed")
            else:
                self.failed += 1
                print_error("❌ Analyzer initialization failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Analyzer initialization error: {e}")
    
    def test_analyzer_mock_mode(self):
        """Test analyzer in mock mode."""
        try:
            analyzer = Analyzer(use_mock=True)
            
            # Create mock explorer data
            mock_data = {
                'file_contents': {
                    'models': 'const NoteSchema = mongoose.Schema({ title: String, content: String });',
                    'routes': 'app.get("/notes", notes.findAll);'
                },
                'framework_info': {
                    'framework': 'Express.js',
                    'database': 'MongoDB'
                }
            }
            
            result = analyzer.analyze(mock_data)
            
            if result and 'architecture' in result:
                self.passed += 1
                print_success(f"✅ Analyzer mock mode passed - found {len(result.get('endpoints', []))} endpoints")
            else:
                self.failed += 1
                print_error("❌ Analyzer mock mode failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Analyzer mock mode error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestAnalyzer()
    return tester.run()


if __name__ == "__main__":
    run_tests()
