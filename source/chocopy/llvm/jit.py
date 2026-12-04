import ctypes

from llvmlite import binding


def jit_execute(module) -> int:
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
