def exponent(x: int, y: int) -> int:
    a: int = 0

    global invocations

    def f(i: int) -> int:
        nonlocal a

        def get_a() -> int:
            return a

        if i <= 0:
            return get_a()
        else:
            a = a * x

            return f(i - 1)

    a = 1

    invocations = invocations + 1

    return f(y)


invocations: int = 0

print(exponent(2, 4))
print(exponent(4, 2))

print(invocations)
