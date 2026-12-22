from collections import deque

n = int(input())
names = [input().strip() for _ in range(n)]

graph = [set() for _ in range(26)]
degree = [0] * 26

# Сравниваем только соседние слова. Важна первая отличающаяся буква.
for i in range(n - 1):
    a = names[i]
    b = names[i + 1]

    for x, y in zip(a, b):
        if x != y:
            u = ord(x) - ord('a')
            v = ord(y) - ord('a')
            if v not in graph[u]:
                graph[u].add(v)
                degree[v] += 1
            break
    else:
        # Например, abc не может стоять раньше ab ни при каком алфавите.
        if len(a) > len(b):
            print('Impossible')
            exit()

# Топологическая сортировка: сначала берем буквы без входящих ребер.
q = deque(i for i in range(26) if degree[i] == 0)
answer = []

while q:
    v = q.popleft()
    answer.append(chr(v + ord('a')))

    for u in graph[v]:
        degree[u] -= 1
        if degree[u] == 0:
            q.append(u)

# Если какие-то буквы не обработали, значит в графе есть цикл.
if len(answer) != 26:
    print('Impossible')
else:
    print(''.join(answer))
