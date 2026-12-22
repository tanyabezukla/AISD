import sys

input = sys.stdin.readline
sys.setrecursionlimit(20000)

n, m, s = map(int, input().split())
s -= 1
graph = [[] for _ in range(n)]
rev = [[] for _ in range(n)]

for _ in range(m):
    u, v = map(int, input().split())
    graph[u - 1].append(v - 1)
    rev[v - 1].append(u - 1)

used = [False] * n
order = []


def dfs(v):
    used[v] = True
    for u in graph[v]:
        if not used[u]:
            dfs(u)
    order.append(v)


for i in range(n):
    if not used[i]:
        dfs(i)

comp = [-1] * n


def dfs2(v, number):
    comp[v] = number
    for u in rev[v]:
        if comp[u] == -1:
            dfs2(u, number)


# Каждой компоненте сильной связности даем свой номер.
cnt = 0
for v in reversed(order):
    if comp[v] == -1:
        dfs2(v, cnt)
        cnt += 1

# Сжимаем граф: ребра внутри одной компоненты больше не нужны.
new_graph = [set() for _ in range(cnt)]
for v in range(n):
    for u in graph[v]:
        if comp[v] != comp[u]:
            new_graph[comp[v]].add(comp[u])

reachable = [False] * cnt


def mark(v):
    reachable[v] = True
    for u in new_graph[v]:
        if not reachable[u]:
            mark(u)


mark(comp[s])
degree = [0] * cnt

# Считаем входящие ребра только между недоступными компонентами.
for v in range(cnt):
    if not reachable[v]:
        for u in new_graph[v]:
            if not reachable[u]:
                degree[u] += 1

answer = 0
for v in range(cnt):
    # К каждой такой компоненте придется провести отдельную дорогу.
    if not reachable[v] and degree[v] == 0:
        answer += 1

print(answer)
