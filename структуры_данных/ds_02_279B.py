import sys

input = sys.stdin.readline

n, t = map(int, input().split())
a = list(map(int, input().split()))

left = 0
total = 0
answer = 0

# Правой границей окна идем по книгам по порядку.
for right in range(n):
    total += a[right]

    # Если времени не хватает, убираем книги с начала окна.
    while total > t:
        total -= a[left]
        left += 1

    # Теперь все книги внутри окна можно успеть прочитать.
    answer = max(answer, right - left + 1)

print(answer)
