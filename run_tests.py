#!/usr/bin/env python3
"""Test runner for the AI Coding Agent"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from tests.test_doctor import Doctor
from tests.test_explorer import TestExplorer
from tests.test_integration import TestIntegration
from src.utils.display import print_header, print_success, print_error


def run_all_tests():
    """Run all test suites."""
    print_header("🧪 AI Coding Agent - Test Suite")
    
    results = {
        'doctor': False,
        'explorer': False,
        'integration': False
    }
    
    # 1. Doctor (health check)
    print("\n📋 Running health check...")
    doctor = Doctor()
    doctor_results = doctor.run()
    results['doctor'] = doctor_results['failed'] == 0
    
    # 2. Explorer tests
    print("\n📋 Running explorer tests...")
    explorer_tests = TestExplorer()
    results['explorer'] = explorer_tests.run()
    
    # 3. Integration tests
    print("\n📋 Running integration tests...")
    integration_tests = TestIntegration()
    results['integration'] = integration_tests.run()
    
    # Summary
    print_header("📊 Test Suite Summary")
    for name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print_success("\n🎉 All tests passed!")
    else:
        print_error("\n❌ Some tests failed. Please fix the issues above.")
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
