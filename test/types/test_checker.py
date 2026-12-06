from chocopy.syntax import parse_program
from chocopy.types import TypeChecker


def test_invalid_variable_definition() -> None:
    tree = parse_program('x: int = "hello"\n')

    checker = TypeChecker()

    checker.check(tree)

    assert checker.diagnostics.has_errors()


def test_valid_variable_definition() -> None:
    tree = parse_program("x: int = 42\n")

    checker = TypeChecker()

    checker.check(tree)

    assert not checker.diagnostics.has_errors()
