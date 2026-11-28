"""Render evaluated values as ordinary YAML with exact numeric scalars."""

import yaml
from yaml.nodes import ScalarNode

from config30.errors import ConfigError
from config30.evaluator import Value, evaluate
from config30.numbers import Number


class ConfigDumper(yaml.SafeDumper):
    """Print a reused constant at each location where it was referenced."""

    def ignore_aliases(self, data) -> bool:
        """Keep the YAML readable by expanding arrays and dictionaries."""
        return True


def represent_number(dumper: ConfigDumper, number: Number) -> ScalarNode:
    """Use a native YAML number tag with the exact normalized text."""
    kind = "float" if number.is_float else "int"
    return dumper.represent_scalar(f"tag:yaml.org,2002:{kind}", number.text)


ConfigDumper.add_representer(Number, represent_number)


def dump_yaml(value: Value) -> str:
    """Serialize one value and keep mapping entries in source order."""
    try:
        return yaml.dump(value, Dumper=ConfigDumper, sort_keys=False,
                         allow_unicode=True, default_flow_style=False)
    except RecursionError as error:
        raise ConfigError("слишком глубокая вложенность для YAML") from error


def convert(text: str) -> str:
    """Parse, evaluate, and serialize one document."""
    return dump_yaml(evaluate(text))
