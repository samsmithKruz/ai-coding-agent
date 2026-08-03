"""Tests for the Explorer component"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Explorer
from src.utils.display import print_header, print_success, print_error, print_info


class TestExplorer:
    """Test the Explorer component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Explorer")
        
        self.test_validate_repo()
        self.test_scan()
        self.test_detect_framework()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_validate_repo(self):
        """Test repository validation."""
        try:
            # Test with current directory (should exist)
            explorer = Explorer(".")
            result = explorer.validate_repo()
            
            if result:
                self.passed += 1
                print_success("✅ Repository validation passed")
            else:
                self.failed += 1
                print_error("❌ Repository validation failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Repository validation error: {e}")
    
    def test_scan(self):
        """Test repository scanning."""
        try:
            explorer = Explorer(".")
            result = explorer.scan()
            
            if result and 'file_tree' in result:
                self.passed += 1
                print_success(f"✅ Scan passed - found {len(result.get('file_contents', {}))} key files")
            else:
                self.failed += 1
                print_error("❌ Scan failed - no results")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Scan error: {e}")
    
    def test_detect_framework(self):
        """Test framework detection."""
        try:
            explorer = Explorer(".")
            explorer.scan()
            
            framework = explorer.framework_info
            
            if framework:
                self.passed += 1
                print_success(f"✅ Framework detection passed - {framework.get('framework', 'Unknown')}")
            else:
                self.failed += 1
                print_error("❌ Framework detection failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Framework detection error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestExplorer()
    return tester.run()


if __name__ == "__main__":
    run_tests()
