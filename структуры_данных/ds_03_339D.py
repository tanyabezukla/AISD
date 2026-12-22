import sys

input = sys.stdin.readline

n, m = map(int, input().split())
a = list(map(int, input().split()))
size = 2 ** n

# Листья храним во второй половине массива, корень находится под индексом 1.
tree = [0] * size + a

# Снизу первый уровень объединяется через OR, следующий через XOR и т.д.
start = size // 2
use_or = True

while start > 0:
    for v in range(start, 2 * start):
        if use_or:
            tree[v] = tree[2 * v] | tree[2 * v + 1]
        else:
            tree[v] = tree[2 * v] ^ tree[2 * v + 1]

    use_or = not use_or
    start //= 2

answers = []

for _ in range(m):
    p, b = map(int, input().split())
    v = size + p - 1
    tree[v] = b

    # При обновлении листа достаточно пересчитать путь до корня.
    v //= 2
    use_or = True

    while v > 0:
        if use_or:
            tree[v] = tree[2 * v] | tree[2 * v + 1]
        else:
            tree[v] = tree[2 * v] ^ tree[2 * v + 1]

        use_or = not use_or
        v //= 2

    answers.append(tree[1])

print('\n'.join(map(str, answers)))
