"""Tests for the Executor component"""

import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Executor
from src.utils.display import print_header, print_success, print_error, print_info


class TestExecutor:
    """Test the Executor component."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.temp_dir = None
    
    def run(self):
        """Run all tests."""
        print_header("🧪 Testing Executor")
        
        self.test_executor_initialization()
        self.test_executor_backup()
        self.test_executor_rollback()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_executor_initialization(self):
        """Test executor initialization."""
        try:
            executor = Executor(".")
            if executor:
                self.passed += 1
                print_success("✅ Executor initialization passed")
            else:
                self.failed += 1
                print_error("❌ Executor initialization failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Executor initialization error: {e}")
    
    def test_executor_backup(self):
        """Test backup creation."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Create a test file
                test_file = Path(tmpdir) / "test.js"
                test_file.write_text("console.log('test');")
                
                # Create executor
                executor = Executor(tmpdir)
                executor._create_backup()
                
                backup_dir = Path(tmpdir) / '.agent_backup'
                if backup_dir.exists():
                    self.passed += 1
                    print_success("✅ Executor backup test passed")
                else:
                    self.failed += 1
                    print_error("❌ Executor backup test failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Executor backup test error: {e}")
    
    def test_executor_rollback(self):
        """Test rollback functionality."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Create a test file
                test_file = Path(tmpdir) / "test.js"
                original_content = "console.log('original');"
                test_file.write_text(original_content)
                
                # Create executor
                executor = Executor(tmpdir)
                executor._create_backup()
                
                # Modify file
                test_file.write_text("console.log('modified');")
                
                # Rollback
                executor.rollback()
                
                # Check content
                if test_file.read_text() == original_content:
                    self.passed += 1
                    print_success("✅ Executor rollback test passed")
                else:
                    self.failed += 1
                    print_error("❌ Executor rollback test failed")
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Executor rollback test error: {e}")


def run_tests():
    """Run all tests."""
    tester = TestExecutor()
    return tester.run()


if __name__ == "__main__":
    run_tests()
