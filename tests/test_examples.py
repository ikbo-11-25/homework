"""Compare the two example configurations with manually authored YAML."""

import unittest
from pathlib import Path

import yaml

from config30.yaml_output import convert

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Verify the result for both subject areas."""

    def test_example_values(self):
        """Check the values and nesting in the weather and warehouse YAML."""
        for name in ("weather", "warehouse"):
            with self.subTest(example=name):
                source = EXAMPLES / f"{name}.cfg"
                fixture = EXAMPLES / "expected" / f"{name}.yaml"
                actual = convert(source.read_text(encoding="utf-8"))
                expected = fixture.read_text(encoding="utf-8")
                self.assertEqual(yaml.safe_load(actual),
                                 yaml.safe_load(expected))
