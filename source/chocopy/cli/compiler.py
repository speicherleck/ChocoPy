from pathlib import Path

import typer
from lark.exceptions import LarkError
from rich.console import Console

from chocopy.diagnostics import DiagnosticManager
from chocopy.io import read_source
from chocopy.syntax import parse_program

compiler = typer.Typer()

console = Console()

_PATH_ARG = typer.Argument(
    ...,
    exists=True,
    help="ChocoPy source file to compile.",
    readable=True,
)


@compiler.command()
def main(path: Path = _PATH_ARG) -> None:
    diagnostics = DiagnosticManager()

    try:
        source = read_source(path)

        tree = parse_program(source)
    except LarkError as error:
        diagnostics.error(str(error))

        for diagnostic in diagnostics:
            console.print(f"[bold red]Parse error:[/] {diagnostic}")

        raise typer.Exit(code=1) from error

    console.print(f"[bold green]Parsed:[/] {path!s}", soft_wrap=True)

    console.print(tree.pretty())


if __name__ == "__main__":
    compiler()
