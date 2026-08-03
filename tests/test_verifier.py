"""Tests for the Verifier component"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Verifier
from src.utils.display import print_header, print_success, print_error, print_info


class TestVerifier:
    """Test the Verifier component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Verifier")
        
        self.test_verifier_initialization()
        self.test_verifier_verify()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_verifier_initialization(self):
        """Test verifier initialization."""
        try:
            verifier = Verifier(".")
            if verifier:
                self.passed += 1
                print_success("✅ Verifier initialization passed")
            else:
                self.failed += 1
                print_error("❌ Verifier initialization failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Verifier initialization error: {e}")
    
    def test_verifier_verify(self):
        """Test verifier verify method."""
        try:
            verifier = Verifier(".")
            
            mock_results = {
                'files_modified': [],
                'files_created': [],
                'changes': []
            }
            
            result = verifier.verify(mock_results, {})
            
            if result and 'status' in result:
                self.passed += 1
                print_success("✅ Verifier verify test passed")
            else:
                self.failed += 1
                print_error("❌ Verifier verify test failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Verifier verify test error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestVerifier()
    return tester.run()


if __name__ == "__main__":
    run_tests()
