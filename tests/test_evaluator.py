"""Test constant substitution, exact numeric scalars, and scopes."""

import unittest

from config30.errors import ConfigError
from config30.evaluator import evaluate
from config30.numbers import Number


class EvaluatorTests(unittest.TestCase):
    """Check the values produced after translation."""

    def test_scalar_normalization(self):
        """Normalize all numeric forms without using a binary float."""
        text = "<<-0007, 3., -.25, 2E4, .5e-002, 1e+0, ١٢.٣>>"
        self.assertEqual(evaluate(text), [
            Number("-7", False), Number("3.0", True), Number("-0.25", True),
            Number("2.0e+4", True), Number("0.5e-2", True),
            Number("1.0e+0", True), Number("12.3", True),
        ])

    def test_numeric_precision(self):
        """Preserve a long mantissa and an exponent without expansion."""
        mantissa = "1.123456789012345678901234567890012345"
        exponent = "e+10000000000000000000"
        self.assertEqual(evaluate(mantissa + exponent),
                         Number(mantissa + exponent, True))

    def test_scalar_and_composite_constants(self):
        """Substitute numbers, arrays, and mappings inside other values."""
        text = ("LEVEL <- 3\n POINTS <- <<$(LEVEL), @{Y = -2;}>>\n"
                "BOX <- @{ P = $(POINTS); }\n"
                "@{ DATA = <<$(BOX), $(POINTS)>>; X = $(LEVEL); }")
        level = Number("3", False)
        points = [level, {"Y": Number("-2", False)}]
        expected = {"DATA": [{"P": points}, points], "X": level}
        self.assertEqual(evaluate(text), expected)

    def test_root_reference(self):
        """Use a constant as the entire configuration value."""
        self.assertEqual(evaluate("VAL <- <<>>\n$( VAL )"), [])

    def test_independent_dictionaries(self):
        """A key may repeat in separate mappings and match a constant name."""
        text = "X <- 1\n@{ X = @{ X = $(X); }; Y = @{ X = 2; }; }"
        self.assertEqual(evaluate(text), {
            "X": {"X": Number("1", False)},
            "Y": {"X": Number("2", False)},
        })

    def test_undefined_and_forward_references(self):
        """Reject missing constants, use before definition, and self-use."""
        invalid = ("<<$(UNKNOWN)>>", "A <- $(B)\nB <- 4\n$(A)",
                   "A <- $(A)\n$(A)")
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "не объявлена"):
                    evaluate(text)
        with self.assertRaises(ConfigError) as caught:
            evaluate("A <- $(B)\nB <- 4\n$(A)")
        self.assertEqual((caught.exception.line, caught.exception.column),
                         (1, 8))

    def test_duplicate_bindings(self):
        """Point to the second constant or key and reject the duplicates."""
        for text, reason in (
            ("X <- 1\nX <- 2\n$(X)", "повторная константа X"),
            ("@{A=1;\nA=2;}", "повторный ключ A"),
        ):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, reason) as caught:
                    evaluate(text)
                self.assertEqual((caught.exception.line,
                                  caught.exception.column), (2, 1))

    def test_document_scope(self):
        """Definitions from a previous translation do not leak."""
        evaluate("X <- 9\n$(X)")
        with self.assertRaisesRegex(ConfigError, "константа X"):
            evaluate("$(X)")
