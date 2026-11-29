import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from chocopy.codegen import INT_MAX, INT_MIN, build_module, jit_execute


def test_codegen_emits_return_of_literal():
    module = build_module(42)

    assert "ret i32 42" in str(module)


def test_jit_executes_simplest_expression():
    assert jit_execute(build_module(42)) == 42


@settings(max_examples=8)
@given(st.integers(min_value=INT_MIN, max_value=INT_MAX))
def test_jit_roundtrip(n: int):
    assert jit_execute(build_module(n)) == n


def test_out_of_range_literal_rejected():
    with pytest.raises(ValueError, match="does not fit"):
        build_module(INT_MAX + 1)
