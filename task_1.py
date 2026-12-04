def zero(*args):
    return 0

def succ(n):
    return n + 1

def proj(i):
    return lambda *args: args[i - 1]


def compose(f, *gs):
    return lambda *args: f(*(g(*args) for g in gs))


def prim_rec(base, step):
    def h(*args):
        *xs, y = args
        if y == 0:
            return base(*xs)
        return step(*xs, y - 1, h(*xs, y - 1))
    return h


add = prim_rec(
    base=proj(1),
    step=lambda x, y, prev: succ(prev),
)


mul = prim_rec(
    base=zero,
    step=lambda x, y, prev: add(prev, x),
)

f = compose(mul, proj(1), compose(succ, proj(2)))


if __name__ == "__main__":
    tests = [(0, 0), (5, 0), (0, 7), (3, 4), (6, 9), (12, 11)]
    for x, y in tests:
        res = f(x, y)
        print(f"f({x}, {y}) = {res}   (проверка: {x * (y + 1)})")