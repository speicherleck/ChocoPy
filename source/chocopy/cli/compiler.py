from pathlib import Path

import typer
from lark.exceptions import LarkError
from rich.console import Console
from rich.markup import escape

from chocopy.diagnostics import DiagnosticManager
from chocopy.io import read_source
from chocopy.syntax import parse_program
from chocopy.types import TypeChecker

_PATH_ARG = typer.Argument(
    ...,
    exists=True,
    help="ChocoPy source file to compile.",
    readable=True,
)

compiler = typer.Typer()

console = Console()


def _print_diagnostics(diagnostics: DiagnosticManager, label: str) -> None:
    for diagnostic in diagnostics:
        console.print(f"[bold red]{label}:[/] {escape(str(diagnostic))}")


@compiler.command()
def main(path: Path = _PATH_ARG) -> None:
    diagnostics = DiagnosticManager()

    try:
        source = read_source(path)

        tree = parse_program(source)
    except LarkError as error:
        diagnostics.error(str(error))

        _print_diagnostics(diagnostics, "Parse error")

        raise typer.Exit(code=1) from error

    checker = TypeChecker()

    checker.check(tree)

    if checker.diagnostics.has_errors():
        _print_diagnostics(checker.diagnostics, "Type error")

        raise typer.Exit(code=1)

    console.print(f"[bold green]Parsed and type checked:[/] {path!s}\n", soft_wrap=True)

    console.print(tree.pretty())


if __name__ == "__main__":
    compiler()
