import typer

from rich.console import Console
from rich.syntax import Syntax

from chocopy.codegen import build_module, jit_execute
from chocopy.parser import evaluate_expression

compiler = typer.Typer()

console = Console()


@compiler.command()
def main(
    expression: str = typer.Argument("42", help="Expression to compile and run"),
    no_run: bool = typer.Option(False, "--no-run", help="Emit LLVM IR only"),
) -> None:
    value = evaluate_expression(expression)

    try:
        module = build_module(value)
    except ValueError as error:
        console.print(f"[bold red]error:[/] {error}")

        raise typer.Exit(code=1) from error

    console.print(Syntax(str(module), "llvm", theme="ansi_dark"))

    if not no_run:
        result = jit_execute(module)

        console.print(f"[bold green]result:[/] {result}")


if __name__ == "__main__":
    compiler()
