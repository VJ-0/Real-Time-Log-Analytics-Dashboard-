#!/usr/bin/env python
"""Simple test runner."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
    cwd=".",
)
sys.exit(result.returncode)
