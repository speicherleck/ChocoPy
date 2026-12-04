from pathlib import Path

import typer
from lark.exceptions import LarkError
from rich.console import Console

from chocopy.syntax import parse_file

compiler = typer.Typer(help="ChocoPy compiler")

console = Console()

_PATH_ARG = typer.Argument(
    ...,
    exists=True,
    help="ChocoPy source file to compile",
    readable=True,
)


@compiler.command()
def main(path: Path = _PATH_ARG) -> None:
    try:
        tree = parse_file(path)
    except LarkError as error:
        console.print(f"[bold red]Parse error:[/] {error}")

        raise typer.Exit(code=1) from error

    console.print(f"[bold green]Parsed:[/] {path!s}", soft_wrap=True)

    console.print(tree.pretty())


if __name__ == "__main__":
    compiler()
