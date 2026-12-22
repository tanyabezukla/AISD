import sys

input = sys.stdin.readline

n = int(input())
a = list(map(int, input().split()))
b = sorted(a)

# Для обычного и отсортированного массива строим отдельные префиксы.
pref_a = [0] * (n + 1)
pref_b = [0] * (n + 1)

for i in range(n):
    pref_a[i + 1] = pref_a[i] + a[i]
    pref_b[i + 1] = pref_b[i] + b[i]

m = int(input())
answers = []

for _ in range(m):
    t, l, r = map(int, input().split())

    # Сумма на отрезке получается разностью двух префиксных сумм.
    # В условии индексы идут с 1, поэтому вычитаем префикс l-1.
    if t == 1:
        answers.append(pref_a[r] - pref_a[l - 1])
    else:
        answers.append(pref_b[r] - pref_b[l - 1])

print('\n'.join(map(str, answers)))
