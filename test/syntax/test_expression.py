from chocopy.syntax import evaluate_expression
from hypothesis import given, strategies


@given(strategies.integers())
def test_any_integer_literal(n: int):
    assert evaluate_expression(str(n)) == n
