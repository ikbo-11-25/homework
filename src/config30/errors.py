"""Errors with optional line, column, and a source excerpt."""


class ConfigError(ValueError):
    """Describe an input error in a form suitable for stderr."""

    def __init__(self, message: str, line: int | None = None,
                 column: int | None = None, context: str = ""):
        """Store the diagnostic message and its optional source location."""
        super().__init__(message)
        self.line = line
        self.column = column
        self.context = context

    def describe(self, source: str) -> str:
        """Render the diagnostic with a filename and optional caret."""
        location = source
        if self.line is not None:
            location += f":{self.line}:{self.column}"
        detail = f"{location}: {self}"
        return f"{detail}\n{self.context}" if self.context else detail
