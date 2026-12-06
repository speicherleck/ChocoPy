import pytest
from chocopy.syntax import parse_program
from lark.exceptions import LarkError


def test_parse_class_definition() -> None:
    source = """
class Foo(object):
    x: int = 1

    def get(self: Foo) -> int:
        return self.x
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_empty_program() -> None:
    source = """"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_expression_precedence() -> None:
    source = """
x = 1 + 2 * 3
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_function_definition() -> None:
    source = """
def add(a: int, b: int) -> int:
    return a + b
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_if_statement() -> None:
    source = """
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
    source = """
if x:
print(1)
"""

    with pytest.raises(LarkError):
        parse_program(source)


def test_parse_variable_definition() -> None:
    source = """
x: int = 42
"""

    tree = parse_program(source)

    assert tree.data == "program"


def test_parse_while_loop() -> None:
    source = """
while x:
    x = x - 1
"""

    tree = parse_program(source)

    assert tree.data == "program"
