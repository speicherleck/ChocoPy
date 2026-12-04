from .code import INT_BITS, INT_MAX, INT_MIN, build_module
from .jit import jit_execute

__all__ = [
    "INT_BITS",
    "INT_MAX",
    "INT_MIN",
    "build_module",
    "compile_and_run",
    "jit_execute",
]


def compile_and_run(value: int) -> tuple:
    module = build_module(value)

    return module, jit_execute(module)
