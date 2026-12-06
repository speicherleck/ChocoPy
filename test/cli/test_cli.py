from pathlib import Path

from chocopy.cli.compiler import compiler
from typer.testing import CliRunner

runner = CliRunner()


def test_cli_parses_valid_file(tmp_path: Path) -> None:
    path = tmp_path / "program.chocopy"

    source = """
x: int = 42
"""

    path.write_text(source)

    result = runner.invoke(compiler, [str(path)])

    assert result.exit_code == 0

    assert f"Parsed and type checked: {path}" in result.output

    assert "program" in result.output


def test_cli_rejects_invalid_file(tmp_path: Path) -> None:
    path = tmp_path / "program.chocopy"

    source = """
def foo()
"""

    path.write_text(source)

    result = runner.invoke(compiler, [str(path)])

    assert result.exit_code == 1


def test_cli_rejects_type_error(tmp_path: Path) -> None:
    path = tmp_path / "program.chocopy"

    source = """
x: int = "hello"
"""

    path.write_text(source)

    result = runner.invoke(compiler, [str(path)])

    assert result.exit_code == 1

    assert "Type error" in result.output


def test_cli_requires_existing_file() -> None:
    result = runner.invoke(compiler, ["chocopy.program"])

    assert result.exit_code == 2
