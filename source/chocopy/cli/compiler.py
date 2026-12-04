import typer
from rich.console import Console
from rich.syntax import Syntax

from chocopy.errors import IntegerOutOfRangeError
from chocopy.llvm import build_module, jit_execute
from chocopy.syntax import evaluate_expression

console = Console()

compiler = typer.Typer(help="ChocoPy compiler")


@compiler.command()
def main(
    expression: str = typer.Argument("42", help="Expression to compile and run"),
    no_run: bool = typer.Option(False, "--no-run", help="Emit LLVM IR only"),
) -> None:
    value = evaluate_expression(expression)

    try:
        module = build_module(value)
    except IntegerOutOfRangeError as error:
        console.print(f"[bold red]Error:[/] {error}")

        raise typer.Exit(code=1) from error

    console.print(Syntax(str(module), "llvm", theme="ansi_dark"))

    if not no_run:
        result = jit_execute(module)

        console.print(f"[bold green]Result:[/] {result}")


if __name__ == "__main__":
    compiler()
