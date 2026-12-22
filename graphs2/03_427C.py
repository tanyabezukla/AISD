import sys

input = sys.stdin.readline
mod = 10 ** 9 + 7

n = int(input())
cost = list(map(int, input().split()))
m = int(input())

graph = [[] for _ in range(n)]
rev = [[] for _ in range(n)]

for _ in range(m):
    u, v = map(int, input().split())
    graph[u - 1].append(v - 1)
    rev[v - 1].append(u - 1)

# Первый обход Косарайю: получаем порядок выхода из вершин.
# Здесь стек вместо рекурсии, потому что вершин довольно много.
used = [False] * n
order = []

for i in range(n):
    if used[i]:
        continue

    stack = [i]
    while stack:
        v = stack.pop()
        if v < 0:
            order.append(~v)
        elif not used[v]:
            used[v] = True
            # ~v обозначает момент, когда закончим обход этой вершины.
            stack.append(~v)
            for u in graph[v]:
                if not used[u]:
                    stack.append(u)

used = [False] * n
answer = 0
ways = 1

# Теперь идем по обратному графу в обратном порядке выхода.
for i in reversed(order):
    if used[i]:
        continue

    stack = [i]
    used[i] = True
    prices = []

    while stack:
        v = stack.pop()
        prices.append(cost[v])
        for u in rev[v]:
            if not used[u]:
                used[u] = True
                stack.append(u)

    # В одной компоненте достаточно одного поста, берем самый дешевый.
    min_price = min(prices)
    answer += min_price
    ways = ways * prices.count(min_price) % mod

print(answer, ways)
