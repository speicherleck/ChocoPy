from chocopy.parser import evaluate_expression
from hypothesis import strategies
from hypothesis import given


@given(strategies.integers())
def test_any_integer_literal(n: int):
    assert evaluate_expression(str(n)) == n
