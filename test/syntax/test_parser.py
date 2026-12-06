import pytest
from chocopy.syntax import parse_program
from lark.exceptions import LarkError


def test_parse_class_definition() -> None:
    source = """\
class Foo(object):
    x: int = 1

    def get(self: Foo) -> int:
        return self.x
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_empty_program() -> None:
    tree = parse_program("")

    assert tree.data == "program"


def test_parse_expression_precedence() -> None:
    tree = parse_program("x = 1 + 2 * 3\n")

    assert tree.data == "program"


def test_parse_function_definition() -> None:
    source = """\
def add(a: int, b: int) -> int:
    return a + b
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_if_statement() -> None:
    source = """\
if x:
    pass
elif y:
    pass
else:
    pass
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_rejects_invalid_indentation() -> None:
    with pytest.raises(LarkError):
        parse_program("if x:\nprint(1)\n")


def test_parse_variable_definition() -> None:
    tree = parse_program("x: int = 42\n")

    assert tree.data == "program"


def test_parse_while_loop() -> None:
    source = """\
while x:
    x = x - 1
"""

    tree = parse_program(source)

    assert tree.data == "program"
