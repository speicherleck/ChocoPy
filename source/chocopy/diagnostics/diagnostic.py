from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass
class Diagnostic:
    message: str

    column: int | None = None

    line: int | None = None

    severity: Severity = Severity.ERROR

    def __str__(self) -> str:
        prefix = self.severity.value

        if self.line is not None:
            location = f"{self.line}"

            if self.column is not None:
                location += f":{self.column}"

            return f"{prefix} at {location}: {self.message}"

        return f"{prefix}: {self.message}"


class DiagnosticManager:
    def __init__(self) -> None:
        self.diagnostics: list[Diagnostic] = []

    def __iter__(self):
        return iter(self.diagnostics)

    def add(self, diagnostic: Diagnostic) -> None:
        self.diagnostics.append(diagnostic)

    def has_errors(self) -> bool:
        return any(
            diagnostic.severity == Severity.ERROR for diagnostic in self.diagnostics
        )

    def error(
        self,
        message: str,
        *,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        self.add(Diagnostic(message, severity=Severity.ERROR, line=line, column=column))

    def warning(
        self,
        message: str,
        *,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        self.add(
            Diagnostic(message, severity=Severity.WARNING, line=line, column=column)
        )
