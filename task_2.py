def proc():
    x = 5
    y = -3
    z = 1
    i = 1
    while i < 4:
        z = z * x
        y = y * x
        i = i + 1
    w = z + x
    v = y - w
    u = v * y
    r = u - z
    t = -y
    return x, y, z, i, w, v, u, r, t


BOT, NEG, ZERO, POS, TOP = "⊥", "-", "0", "+", "⊤"


def sign_of(n):
    """Знак конкретного числа."""
    return NEG if n < 0 else ZERO if n == 0 else POS


def join(a, b):
    """Объединение двух знаков (верхняя грань в решётке)."""
    if a == BOT:
        return b
    if b == BOT:
        return a
    return a if a == b else TOP


def a_neg(a):
    """Унарный минус."""
    return {NEG: POS, POS: NEG}.get(a, a)


def a_add(a, b):
    """Сложение знаков."""
    if BOT in (a, b):
        return BOT
    if a == ZERO:
        return b
    if b == ZERO:
        return a
    return a if a == b and a != TOP else TOP


def a_sub(a, b):
    """Вычитание: a - b = a + (-b)."""
    return a_add(a, a_neg(b))


def a_mul(a, b):
    """Умножение знаков."""
    if BOT in (a, b):
        return BOT
    if ZERO in (a, b):
        return ZERO
    if TOP in (a, b):
        return TOP
    return POS if a == b else NEG


OPS = {"add": a_add, "sub": a_sub, "mul": a_mul}
SYMBOL = {"add": "+", "sub": "-", "mul": "*"}


PROG = [
    ("x", "const", 5),
    ("y", "const", -3),
    ("z", "const", 1),
    ("i", "const", 1),
    ("while", [
        ("z", "mul", "z", "x"),
        ("y", "mul", "y", "x"),
        ("i", "add", "i", 1),
    ]),
    ("w", "add", "z", "x"),
    ("v", "sub", "y", "w"),
    ("u", "mul", "v", "y"),
    ("r", "sub", "u", "z"),
    ("t", "neg", "y"),
]


def val(env, a):
    """Знак аргумента: переменная -> из env, число -> sign_of."""
    return env[a] if isinstance(a, str) else sign_of(a)


def describe(st):
    """Текстовая запись команды для трассировки."""
    target, op, *args = st
    if op == "const":
        return f"{target} = {args[0]}"
    if op == "neg":
        return f"{target} = -{args[0]}"
    return f"{target} = {args[0]} {SYMBOL[op]} {args[1]}"


def run(block, env, trace=True, indent=""):
    env = dict(env)
    for st in block:
        if st[0] == "while":
            body = st[1]
            if trace:
                print(f"{indent}while ...:  (ищем неподвижную точку)")
            iteration = 1
            while True:
                if trace:
                    print(f"{indent}  -- проход {iteration} --")
                new = run(body, env, trace, indent + "    ")
                joined = {v: join(env.get(v, BOT), new.get(v, BOT))
                            for v in set(env) | set(new)}
                if joined == env:
                    if trace:
                        print(f"{indent}  знаки не изменились -> неподвижная точка")
                    break
                env = joined
                iteration += 1
        else:
            target, op, *args = st
            if op == "const":
                env[target] = sign_of(args[0])
            elif op == "neg":
                env[target] = a_neg(val(env, args[0]))
            else:
                env[target] = OPS[op](val(env, args[0]), val(env, args[1]))
            if trace:
                print(f"{indent}{describe(st):<12} =>  {target}: {env[target]}")
    return env


def check(abstract_env):
    names = ["x", "y", "z", "i", "w", "v", "u", "r", "t"]
    real = proc()
    print("\nПроверка с реальным запуском:")
    print(f"{'var':<4}{'значение':>10}  {'реальный':>9}  {'анализ':>7}  итог")
    ok_all = True
    for name, value in zip(names, real):
        real_sign = sign_of(value)
        ab = abstract_env[name]
        ok = ab == TOP or ab == real_sign
        ok_all &= ok
        print(f"{name:<4}{value:>10}  {real_sign:>9}  {ab:>7}  "
                f"{'OK' if ok else 'ОШИБКА'}"
                f"{'  (потеря точности)' if ab == TOP else ''}")
    print("\nАнализ корректен." if ok_all else "\nНайдено несоответствие!")


if __name__ == "__main__":
    print("=== Абстрактная интерпретация (знаки) ===\n")
    result = run(PROG, {})

    print("\n=== Итоговые знаки ===")
    for var in ["x", "y", "z", "i", "w", "v", "u", "r", "t"]:
        print(f"{var} : {result[var]}")

    check(result)