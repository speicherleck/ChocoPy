import ctypes

from llvmlite import binding, ir

INT_BITS = 32

INT_MAX = 2 ** (INT_BITS - 1) - 1
INT_MIN = -(2 ** (INT_BITS - 1))


def build_module(value: int) -> ir.Module:
    if not INT_MIN <= value <= INT_MAX:
        raise ValueError(f"integer {value} does not fit into i{INT_BITS}")

    module = ir.Module(name="chocopy")

    func = ir.Function(module, ir.FunctionType(ir.IntType(INT_BITS), []), name="main")

    builder = ir.IRBuilder(func.append_basic_block("entry"))

    builder.ret(ir.Constant(ir.IntType(INT_BITS), value))

    return module


def compile_and_run(value: int) -> tuple[ir.Module, int]:
    module = build_module(value)

    return module, jit_execute(module)


def jit_execute(module: ir.Module) -> int:
    binding.initialize_native_target()
    binding.initialize_native_asmprinter()

    target = binding.Target.from_default_triple()

    target_machine = target.create_target_machine()

    llvm_module = binding.parse_assembly(str(module))

    llvm_module.verify()

    with binding.create_mcjit_compiler(llvm_module, target_machine) as engine:
        engine.finalize_object()

        address = engine.get_function_address("main")

        return ctypes.CFUNCTYPE(ctypes.c_int32)(address)()
