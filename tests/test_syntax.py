"""Syntax tests for the specialized parser and its diagnostics."""

import unittest

from config30.errors import ConfigError
from config30.parser import parse_tree


class SyntaxTests(unittest.TestCase):
    """Check grammar coverage, rejection, and error positions."""

    def test_numeric_forms(self):
        """Accept the decimal, integer, and exponent forms in the variant."""
        values = ("0", "27", "-42", "3.", ".25", "-.5", "1e4", "2.E-3",
                  "-12.345e+06", "007", "١٢.٣")
        for literal in values:
            with self.subTest(literal=literal):
                tree = parse_tree(literal)
                self.assertEqual(tree.children[0].data, "number")

    def test_nested_constructs(self):
        """Parse comments, declarations, arrays, mappings, and references."""
        text = ("% комментарий\nA <- @{ RATE = -.5; }\n"
                "@{ X = <<$(A), @{ EMPTY = <<>>; }>>; Y = @{}; } % конец")
        tree = parse_tree(text)
        rules = [branch.data for branch in tree.iter_subtrees()]
        for rule in ("declaration", "number", "array", "entry", "mapping",
                     "reference", "start"):
            self.assertIn(rule, rules)

    def test_invalid_numbers(self):
        """Reject a missing part or a sign not allowed by the grammar."""
        for text in ("+1", "-", ".", "3e", "2E+", "--8", "1..5", "1_000"):
            with self.subTest(text=text), self.assertRaises(ConfigError):
                parse_tree(text)

    def test_invalid_documents(self):
        """Reject missing punctuation, invalid names, and extra values."""
        invalid = ("", "% комментарий", "A <- 1", "@{ a = 1; }",
                   "@{ A1 = 1; }", "@{ A_B = 1; }", "@{ A = 1 }",
                   "@{ A <- 1; }", "<<1 2>>", "<<1,>>", "$(a)", "$(A",
                   "1 2", "A <- 1; 2", '"строка"')
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(ConfigError):
                parse_tree(text)

    def test_syntax_location(self):
        """Point at the bad token with its line and column."""
        with self.assertRaises(ConfigError) as caught:
            parse_tree("@{\n A = 1\n}")
        error = caught.exception
        self.assertEqual((error.line, error.column), (3, 1))
        self.assertIn("«;»", str(error))
        self.assertIn("^", error.context)

    def test_end_of_file_location(self):
        """Report end of input after an unterminated array."""
        with self.assertRaises(ConfigError) as caught:
            parse_tree("<<1,\n")
        error = caught.exception
        self.assertEqual((error.line, error.column), (2, 1))
        self.assertIn("конец файла", str(error))
