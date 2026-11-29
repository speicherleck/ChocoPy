from typer.testing import CliRunner

from chocopy.cli import compiler

runner = CliRunner()


def test_cli_compiles_and_runs_42():
    result = runner.invoke(compiler, ["42"])

    assert result.exit_code == 0

    assert "ret i32 42" in result.output
    assert "result: 42" in result.output


def test_cli_no_run_skips_execution():
    result = runner.invoke(compiler, ["7", "--no-run"])

    assert result.exit_code == 0

    assert "ret i32 7" in result.output
    assert "result:" not in result.output


def test_cli_rejects_out_of_range_literal():
    result = runner.invoke(compiler, [str(2**40)])

    assert result.exit_code == 1

    assert "does not fit" in result.output
