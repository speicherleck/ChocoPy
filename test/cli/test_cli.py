from pathlib import Path

from chocopy.cli.compiler import compiler
from typer.testing import CliRunner

runner = CliRunner()


def test_cli_parses_valid_file(tmp_path: Path) -> None:
    source = tmp_path / "program.chocopy"

    source.write_text("x: int = 42\n")

    result = runner.invoke(compiler, [str(source)])

    assert result.exit_code == 0

    assert f"Parsed and type checked: {source}" in result.output

    assert "program" in result.output


def test_cli_rejects_invalid_file(tmp_path: Path) -> None:
    source = tmp_path / "program.chocopy"

    source.write_text("def foo(\n")

    result = runner.invoke(compiler, [str(source)])

    assert result.exit_code == 1


def test_cli_rejects_type_error(tmp_path: Path) -> None:
    source = tmp_path / "program.chocopy"

    source.write_text('x: int = "hello"\n')

    result = runner.invoke(compiler, [str(source)])

    assert result.exit_code == 1

    assert "Type error" in result.output


def test_cli_requires_existing_file() -> None:
    result = runner.invoke(compiler, ["chocopy.program"])

    assert result.exit_code == 2
