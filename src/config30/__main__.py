"""Command-line entry point that reads a source file and writes YAML."""

import argparse
import sys
from pathlib import Path

from config30.errors import ConfigError


def make_parser() -> argparse.ArgumentParser:
    """Define the required input-file option."""
    parser = argparse.ArgumentParser(
        description="Перевод учебного конфигурационного языка в YAML",
    )
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="путь к конфигурации в UTF-8")
    return parser


def translate_file(path: Path) -> str:
    """Read the source as UTF-8 and translate it before writing stdout."""
    from config30.yaml_output import convert

    return convert(path.read_text(encoding="utf-8-sig"))


def failure(message: str) -> int:
    """Print a single error to stderr and return a failure status."""
    print(message, file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    """Write one YAML document or a diagnostic and a nonzero status."""
    args = make_parser().parse_args(argv)
    try:
        sys.stdout.write(translate_file(args.input))
    except ConfigError as error:
        return failure(error.describe(str(args.input)))
    except (OSError, UnicodeError) as error:
        return failure(f"{args.input}: {error}")
    except ModuleNotFoundError as error:
        if error.name not in ("lark", "yaml"):
            raise
        return failure("Установите пакеты из requirements.txt через pip.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
