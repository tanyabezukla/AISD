from collections import Counter
import sys

input = sys.stdin.readline

m = int(input())
friends = {}

for _ in range(m):
    a, b = input().split()
    if a not in friends:
        friends[a] = set()
    if b not in friends:
        friends[b] = set()
    friends[a].add(b)
    friends[b].add(a)

n = len(friends)
print(n)

for name in friends:
    # Если друг только один, можно сразу посчитать число кандидатов.
    if len(friends[name]) == 1:
        friend = next(iter(friends[name]))
        count = len(friends[friend]) - 1
        print(name, count if count else n - 2)
        continue

    common = Counter()

    # Ищем друзей друзей. Каждое появление дает еще одного общего друга.
    for friend in friends[name]:
        common.update(friends[friend])

    # Себя и тех, с кем уже дружим, рекомендовать нельзя.
    common.pop(name, None)
    for friend in friends[name]:
        common.pop(friend, None)

    if common:
        best = max(common.values())
        count = sum(value == best for value in common.values())
    else:
        # Если общих друзей ни с кем нет, максимум равен нулю.
        # Тогда подходят все незнакомые пользователи.
        count = n - 1 - len(friends[name])

    print(name, count)
