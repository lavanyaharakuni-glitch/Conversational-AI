"""
=============================================================================
ConversaAI — Automated Test Suite Runner
=============================================================================
Discovers and executes all tests in the tests/ directory and outputs
a structured status report.
=============================================================================
"""

import sys
import os
import unittest
import time

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


def run_all_tests():
    """Discover and execute all test suites."""
    print("=" * 70)
    print("✦ ConversaAI — Running Automated Test Suite")
    print("=" * 70)

    loader = unittest.TestLoader()
    start_dir = os.path.join(BASE_DIR, "tests")
    suite = loader.discover(start_dir, pattern="test_*.py")

    start_time = time.time()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    elapsed = time.time() - start_time

    print("\n" + "=" * 70)
    print("✦ Test Execution Summary")
    print("=" * 70)
    print(f"Total Tests Run: {result.testsRun}")
    print(f"Successes:       {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures:        {len(result.failures)}")
    print(f"Errors:          {len(result.errors)}")
    print(f"Skipped:         {len(result.skipped)}")
    print(f"Execution Time:  {elapsed:.3f}s")
    print("=" * 70)

    if result.wasSuccessful():
        print("✅ ALL TESTS PASSED SUCCESSFULLY!")
        return 0
    else:
        print("❌ SOME TESTS FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
