"""Parse the declared Lark grammar and report readable syntax errors."""

from functools import lru_cache
from pathlib import Path

from lark import Lark, Tree
from lark.exceptions import UnexpectedCharacters, UnexpectedInput
from lark.exceptions import UnexpectedToken

from config30.errors import ConfigError

GRAMMAR = Path(__file__).with_name("grammar.lark")
CONTEXT_WIDTH = 40
TOKEN_LABELS = {
    "$END": "конец файла",
    "NAME": "имя [A-Z]+",
    "NUMBER": "число",
    "_ARRAY_OPEN": "«<<»",
    "_ARRAY_CLOSE": "«>>»",
    "_MAP_OPEN": "«@{»",
    "_MAP_CLOSE": "«}»",
    "_REF_OPEN": "«$(»",
    "_REF_CLOSE": "«)»",
    "_DEFINE": "«<-»",
    "_ASSIGN": "«=»",
    "_SEMICOLON": "«;»",
    "_COMMA": "«,»",
}


@lru_cache(maxsize=1)
def build_parser() -> Lark:
    """Compile the grammar once with Lark's LALR parser generator."""
    rules = GRAMMAR.read_text(encoding="utf-8")
    return Lark(rules, parser="lalr", maybe_placeholders=False)


def syntax_details(error: UnexpectedInput) -> tuple[str, set[str]]:
    """Extract the found symbol and names of the expected tokens."""
    if isinstance(error, UnexpectedCharacters):
        return repr(error.char), error.allowed or set()
    if isinstance(error, UnexpectedToken):
        found = TOKEN_LABELS["$END"] if error.token.type == "$END" else (
            repr(str(error.token))
        )
        return found, error.expected
    return TOKEN_LABELS["$END"], set()


def syntax_error(text: str, error: UnexpectedInput) -> ConfigError:
    """Build a user-facing error with the exact failure location."""
    found, expected = syntax_details(error)
    message = f"синтаксическая ошибка, получено {found}"
    if expected:
        labels = sorted(TOKEN_LABELS.get(token, token) for token in expected)
        message += ", ожидалось: " + ", ".join(labels)
    if found == TOKEN_LABELS["$END"]:
        last_line = text.rpartition("\n")[2]
        excerpt = last_line.expandtabs()[-CONTEXT_WIDTH:]
        caret = " " * len(excerpt) + "^"
        context = f"{excerpt}\n{caret}" if excerpt else caret
        return ConfigError(message, text.count("\n") + 1,
                           len(last_line) + 1, context)
    context = error.get_context(text, span=CONTEXT_WIDTH).rstrip()
    return ConfigError(message, error.line, error.column, context)


def parse_tree(text: str) -> Tree:
    """Return a parse tree for one configuration document."""
    try:
        return build_parser().parse(text)
    except UnexpectedInput as error:
        raise syntax_error(text, error) from error
