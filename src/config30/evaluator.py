"""Evaluate the Lark tree in source order and resolve constants."""

from typing import TypeAlias

from lark import Token, v_args
from lark.exceptions import VisitError
from lark.visitors import Transformer_NonRecursive

from config30.errors import ConfigError
from config30.numbers import Number, normalize_number
from config30.parser import parse_tree

Value: TypeAlias = Number | list["Value"] | dict[str, "Value"]
Binding: TypeAlias = tuple[Token, Value]


def add_binding(mapping: dict[str, Value], name: Token, value: Value,
                duplicate: str) -> None:
    """Add a definition and point to a duplicate name on error."""
    key = str(name)
    if key in mapping:
        raise ConfigError(f"{duplicate} {key}", name.line, name.column)
    mapping[key] = value


@v_args(inline=True)
class Evaluator(Transformer_NonRecursive):
    """Build nested values using a fresh table of prior declarations."""

    def __init__(self) -> None:
        """Create the constant scope for a single document."""
        super().__init__()
        self.constants: dict[str, Value] = {}

    def number(self, token: Token) -> Number:
        """Keep the exact numeric value of a parsed literal."""
        return normalize_number(str(token))

    def array(self, *values: Value) -> list[Value]:
        """Collect array elements in source order."""
        return list(values)

    def entry(self, name: Token, value: Value) -> Binding:
        """Keep the key's token so duplicate errors retain its location."""
        return name, value

    def mapping(self, *entries: Binding) -> dict[str, Value]:
        """Collect unique dictionary entries in source order."""
        result: dict[str, Value] = {}
        for name, value in entries:
            add_binding(result, name, value, "повторный ключ")
        return result

    def declaration(self, name: Token, value: Value) -> None:
        """Bind an evaluated value for subsequent references."""
        add_binding(self.constants, name, value, "повторная константа")

    def reference(self, name: Token) -> Value:
        """Substitute a constant that has already been declared."""
        key = str(name)
        if key not in self.constants:
            message = f"константа {key} не объявлена до этого места"
            raise ConfigError(message, name.line, name.column)
        return self.constants[key]

    def start(self, *parts) -> Value:
        """Return the last value after processing the declarations."""
        return parts[-1]


def evaluate(text: str) -> Value:
    """Parse a document and evaluate all its declarations and values."""
    tree = parse_tree(text)
    try:
        return Evaluator().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise
