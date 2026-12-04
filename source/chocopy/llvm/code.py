from llvmlite import ir

from chocopy.errors import IntegerOutOfRangeError

INT_BITS = 32
INT_MAX = 2 ** (INT_BITS - 1) - 1
INT_MIN = -(2 ** (INT_BITS - 1))


def build_module(value: int) -> ir.Module:
    if not INT_MIN <= value <= INT_MAX:
        raise IntegerOutOfRangeError(f"integer {value} does not fit into i{INT_BITS}")

    module = ir.Module(name="chocopy")

    function = ir.Function(
        module, ir.FunctionType(ir.IntType(INT_BITS), []), name="main"
    )

    builder = ir.IRBuilder(function.append_basic_block("entry"))

    builder.ret(ir.Constant(ir.IntType(INT_BITS), value))

    return module
