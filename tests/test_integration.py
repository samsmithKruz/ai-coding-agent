"""Integration tests for the full agent pipeline"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.components import Explorer, Analyzer, Planner, Executor, Verifier, Reporter
from src.utils.display import print_header, print_success, print_error, print_info


class TestIntegration:
    """Test the full integration."""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
    
    def run(self):
        """Run all integration tests."""
        print_header("🧪 Testing Full Integration")
        
        self.test_full_pipeline_mock()
        
        print(f"\n📊 Results: {self.passed} passed, {self.failed} failed")
        return self.failed == 0
    
    def test_full_pipeline_mock(self):
        """Test full pipeline with mock mode."""
        try:
            # Find repository
            repo_path = None
            test_paths = [
                '../note-assessment',
                '../node-easy-notes-app',
                './note-assessment'
            ]
            
            for path in test_paths:
                if Path(path).exists():
                    repo_path = str(Path(path).resolve())
                    break
            
            if not repo_path:
                print_info("ℹ️  No repository found. Using current directory.")
                repo_path = "."
            
            print_info(f"Using repository: {repo_path}")
            
            # Step 1: Explore
            explorer = Explorer(repo_path)
            data = explorer.scan()
            
            if not data:
                self.failed += 1
                print_error("❌ Integration failed: Explorer returned no data")
                return
            
            print_success("✅ Explorer passed")
            
            # Step 2: Analyze (mock)
            analyzer = Analyzer(use_mock=True)
            analysis = analyzer.analyze(data)
            
            if not analysis:
                self.failed += 1
                print_error("❌ Integration failed: Analyzer returned no data")
                return
            
            print_success("✅ Analyzer passed")
            
            # Step 3: Plan (mock)
            planner = Planner(use_mock=True)
            plan = planner.generate_plan(
                "Improve the application so users can better organise and search their notes.",
                analysis
            )
            
            if not plan or not plan.get('steps'):
                self.failed += 1
                print_error("❌ Integration failed: Planner returned no steps")
                return
            
            print_success("✅ Planner passed")
            
            # Step 4: Execute (mock - no actual file changes)
            executor = Executor(repo_path)
            results = executor.execute(plan)
            
            if not results:
                self.failed += 1
                print_error("❌ Integration failed: Executor returned no results")
                return
            
            print_success("✅ Executor passed")
            
            # Step 5: Verify
            verifier = Verifier(repo_path)
            verification = verifier.verify(results, {})
            
            if not verification:
                self.failed += 1
                print_error("❌ Integration failed: Verifier returned no results")
                return
            
            print_success("✅ Verifier passed")
            
            # Step 6: Report
            state = {
                'plan': plan,
                'results': results,
                'analysis': analysis,
                'verification': verification
            }
            
            reporter = Reporter(repo_path)
            report = reporter.generate_report(state)
            
            if not report:
                self.failed += 1
                print_error("❌ Integration failed: Reporter returned no report")
                return
            
            print_success("✅ Reporter passed")
            
            # All passed
            self.passed += 1
            print_success("🎉 Full integration test passed!")
            
        except Exception as e:
            self.failed += 1
            print_error(f"❌ Integration test failed: {e}")
            import traceback
            traceback.print_exc()


def run_tests():
    """Run all integration tests."""
    tester = TestIntegration()
    return tester.run()


if __name__ == "__main__":
    run_tests()
