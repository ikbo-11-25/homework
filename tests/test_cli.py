"""Check the real command-line entry point and output streams."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[1]
FIXTURES = PROJECT / "tests" / "fixtures"


def invoke(*arguments: str) -> subprocess.CompletedProcess:
    """Start the CLI in a fresh Python process with the project module path."""
    env = dict(os.environ, PYTHONPATH=str(PROJECT / "src"), PYTHONUTF8="1")
    return subprocess.run(
        [sys.executable, "-m", "config30", *arguments], cwd=PROJECT,
        env=env, capture_output=True, encoding="utf-8", check=False,
        timeout=10,
    )


class CliTests(unittest.TestCase):
    """Verify the path option, streams, and exit codes."""

    def test_input_path_and_stdout(self):
        """Read a path containing a space and emit only valid YAML."""
        result = invoke("-i", str(FIXTURES / "sample config.cfg"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(yaml.safe_load(result.stdout),
                         {"CONFIG": [{"LEVEL": 30.0}, -0.5, -4]})

    def test_syntax_failure(self):
        """Print line, column, and caret to stderr while stdout stays empty."""
        path = FIXTURES / "bad.cfg"
        result = invoke("--input", str(path))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn(f"{path}:3:1:", result.stderr)
        self.assertIn("«;»", result.stderr)
        self.assertIn("^", result.stderr)

    def test_missing_file(self):
        """File errors also leave stdout empty and return failure."""
        result = invoke("-i", str(FIXTURES / "missing.cfg"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("missing.cfg", result.stderr)

    def test_required_option(self):
        """An invocation without the input option is a usage error."""
        result = invoke()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("--input", result.stderr)
