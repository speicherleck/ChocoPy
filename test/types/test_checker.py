from chocopy.syntax import parse_program
from chocopy.types import TypeChecker


def test_invalid_variable_definition() -> None:
    source = """
x: int = "hello"
"""

    tree = parse_program(source)

    checker = TypeChecker()

    checker.check(tree)

    assert checker.diagnostics.has_errors()


def test_valid_variable_definition() -> None:
    source = """
x: int = 42
"""

    tree = parse_program(source)

    checker = TypeChecker()

    checker.check(tree)

    assert not checker.diagnostics.has_errors()
