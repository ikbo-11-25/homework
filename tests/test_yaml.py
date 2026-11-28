"""Verify YAML interoperability, exact text, and constant expansion."""

import unittest

import yaml

from config30.yaml_output import convert


class YamlTests(unittest.TestCase):
    """Check output by reading it through an independent YAML loader."""

    def test_yaml_numeric_types(self):
        """Produce numbers in every syntax form and no quoted values."""
        text = "<<-0007, 3., -.25, 2E4, .5e-002, 1e+0, ١٢.٣>>"
        result = yaml.safe_load(convert(text))
        self.assertEqual(result, [-7, 3.0, -0.25, 20000.0, 0.005, 1.0, 12.3])
        self.assertIs(type(result[0]), int)
        self.assertTrue(all(type(value) is float for value in result[1:]))

    def test_exact_scalar_text(self):
        """Retain a long source mantissa and exponent in the YAML node."""
        literal = "9876.543210123456789012e+100000"
        node = yaml.compose(convert(literal))
        self.assertEqual(node.tag, "tag:yaml.org,2002:float")
        self.assertEqual(node.value, literal)

    def test_constants_and_boolean_like_keys(self):
        """Names remain strings and repeated constants expand to plain YAML."""
        text = ("D <- @{ YES = 1; NULL = 0; }\n"
                "@{ OFF = $(D); TRUE = <<$(D), @{}, <<>>>>; }")
        result = convert(text)
        data = yaml.safe_load(result)
        self.assertEqual(list(data), ["OFF", "TRUE"])
        self.assertEqual(data, {
            "OFF": {"YES": 1, "NULL": 0},
            "TRUE": [{"YES": 1, "NULL": 0}, {}, []],
        })
        self.assertNotIn("&id", result)
        self.assertNotIn("*id", result)

    def test_empty_and_scalar_roots(self):
        """Serialize all valid root types, including empty collections."""
        for text, expected in (("3", 3), ("@{}", {}), ("<<>>", []),
                               ("N <- -2\n$(N)", -2)):
            with self.subTest(text=text):
                self.assertEqual(yaml.safe_load(convert(text)), expected)
