import sys
from decimal import Decimal, getcontext

MOD = 998244353
BLOCK = 24


def multiply(a, b, limit):
    # Упаковываем коэффициенты в одно большое число. Один блок занимает
    # 24 цифры, поэтому при умножении соседние коэффициенты не смешиваются.
    size = len(a) + len(b) - 1
    getcontext().prec = BLOCK * (len(a) + len(b))
    getcontext().Emax = getcontext().prec

    x = Decimal(''.join(f'{v:024d}' for v in reversed(a)))
    y = Decimal(''.join(f'{v:024d}' for v in reversed(b)))
    result = format(x * y, 'f').zfill(size * BLOCK)

    # Достаем коэффициенты с конца, начиная со свободного члена.
    end = len(result)
    ans = []
    for i in range(min(limit, size)):
        ans.append(int(result[end - BLOCK:end]) % MOD)
        end -= BLOCK
    return ans


def inverse_poly(a, n):
    b = [1]  # свободный член a равен 1, значит и у обратного ряда он 1

    while len(b) < n:
        k = len(b)
        size = min(2 * k, n)

        # Первые k коэффициентов произведения a*b уже правильные.
        # Исправляем только следующую часть (формула Ньютона).
        ab = multiply(a[:size], b, size)
        error = ab[k:size]
        correction = multiply(b, error, size - k)

        for value in correction:
            b.append(-value % MOD)

    return b


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    queries = data[1:]
    max_n = max(queries)
    m = max_n // 2

    # a[i] - вероятность вернуться в начало за 2*i шагов.
    # За нечетное число шагов вернуться в (0, 0) нельзя.
    a = [1] * (m + 1)
    inv = [0] * (max_n + 1)
    inv[1] = 1

    # Обратные числа по модулю сразу для всех нужных значений.
    for i in range(2, max_n + 1):
        inv[i] = MOD - MOD // i * inv[MOD % i] % MOD

    for i in range(1, m + 1):
        ratio = (2 * i - 1) * inv[2 * i] % MOD
        a[i] = a[i - 1] * ratio * ratio % MOD

    b = inverse_poly(a, m + 1)

    # s - вероятность не встретить уже посещенную клетку на текущем шаге.
    # Складываем ее по всем шагам, включая начальную клетку.
    s = 0
    total = 0
    ans = [0] * (max_n + 1)

    for i in range(max_n + 1):
        if i % 2 == 0:
            s = (s + b[i // 2]) % MOD
        total = (total + s) % MOD
        ans[i] = total

    # Все ответы уже посчитаны, поэтому каждый запрос обрабатываем за O(1).
    print('\n'.join(str(ans[n]) for n in queries))


if __name__ == '__main__':
    main()
