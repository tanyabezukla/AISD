import sys
from bisect import bisect_left, bisect_right
from operator import itemgetter

input = sys.stdin.readline

class Node:
    __slots__ = ('xmin', 'xmax', 'ymin', 'ymax', 'left', 'right',
                 'parent', 'count', 'xs', 'ys', 'prefix', 'active')

    def __init__(self, parent):
        self.left = None
        self.right = None
        self.parent = parent
        self.count = 0
        self.active = 0
        self.xs = self.ys = self.prefix = None


class KDTree:
    def __init__(self, points, initial):
        self.position = {}
        # При большом числе возможных точек уменьшаем размер листа,
        # чтобы префиксные битовые маски занимали меньше памяти.
        self.block = 8192 if len(points) <= 450000 else 4096
        self.root = self.build(points, 0, None, initial)

    def build(self, points, axis, parent, initial):
        node = Node(parent)

        if len(points) <= self.block:
            # Точкам в листе даем номера битов в порядке координаты x.
            points.sort()
            node.xs = [x for x, y in points]
            by_y = []

            for i, point in enumerate(points):
                self.position[point] = (node, i)
                by_y.append((point[1], i))
                # Включаем только те точки, которые существуют до обменов.
                if initial[point[1]] == point[0]:
                    node.active |= 1 << i

            # Префиксные битовые маски позволяют быстро отфильтровать y.
            by_y.sort()
            node.ys = []
            node.prefix = [0]
            for y, i in by_y:
                node.ys.append(y)
                node.prefix.append(node.prefix[-1] | (1 << i))

            node.xmin, node.xmax = node.xs[0], node.xs[-1]
            node.ymin, node.ymax = node.ys[0], node.ys[-1]
            node.count = node.active.bit_count()
            return node

        # В KD-дереве чередуем оси x и y, делим точки пополам.
        points.sort(key=itemgetter(axis))
        mid = len(points) // 2
        node.left = self.build(points[:mid], 1 - axis, node, initial)
        node.right = self.build(points[mid:], 1 - axis, node, initial)
        # Границы родителя получаем из границ двух дочерних узлов.
        node.xmin = min(node.left.xmin, node.right.xmin)
        node.xmax = max(node.left.xmax, node.right.xmax)
        node.ymin = min(node.left.ymin, node.right.ymin)
        node.ymax = max(node.left.ymax, node.right.ymax)
        node.count = node.left.count + node.right.count
        return node

    def update(self, x, y, delta):
        node, i = self.position[(x, y)]

        # При обмене точки не удаляем из структуры, меняем только их активность.
        node.active ^= 1 << i

        while node is not None:
            node.count += delta
            node = node.parent

    def query(self, lx, rx, ly, ry):
        result = 0
        stack = [self.root]

        while stack:
            node = stack.pop()

            # Если прямоугольники не пересекаются, дальше спускаться не надо.
            if (node.count == 0 or node.xmax < lx or node.xmin > rx
                    or node.ymax < ly or node.ymin > ry):
                continue

            inside_x = lx <= node.xmin and node.xmax <= rx
            inside_y = ly <= node.ymin and node.ymax <= ry

            # Если весь узел внутри запроса, сразу берем число активных точек.
            if inside_x and inside_y:
                result += node.count
            elif node.left is not None:
                stack.append(node.left)
                stack.append(node.right)
            else:
                # В листе пересекаем маски нужных x, y и активных точек.
                mask = node.active

                if not inside_x:
                    l = bisect_left(node.xs, lx)
                    r = bisect_right(node.xs, rx)
                    mask &= (1 << r) - (1 << l)

                if not inside_y:
                    l = bisect_left(node.ys, ly)
                    r = bisect_right(node.ys, ry)
                    mask &= node.prefix[r] ^ node.prefix[l]

                result += mask.bit_count()

        return result


def main():
    n, m = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))

    # Каждое число представим точкой (его позиция в a, позиция в b).
    pos_a = [0] * (n + 1)
    for i, value in enumerate(a, 1):
        pos_a[value] = i

    b = [0] + [pos_a[v] for v in b]

    # Сначала просматриваем все обмены, чтобы знать возможные координаты.
    # Так дерево можно построить один раз и не перестраивать после обменов.
    queries = []
    current = b[:]
    points = {(current[i], i) for i in range(1, n + 1)}

    for _ in range(m):
        q = tuple(map(int, input().split()))
        queries.append(q)

        if q[0] == 2:
            _, x, y = q
            current[x], current[y] = current[y], current[x]
            points.add((current[x], x))
            points.add((current[y], y))

    all_points = list(points)
    del points, current
    tree = KDTree(all_points, b)
    del all_points

    answers = []

    for q in queries:
        if q[0] == 1:
            _, la, ra, lb, rb = q
            answers.append(tree.query(la, ra, lb, rb))
        else:
            _, x, y = q

            # Старые положения отключаем, новые включаем.
            tree.update(b[x], x, -1)
            tree.update(b[y], y, -1)
            b[x], b[y] = b[y], b[x]
            tree.update(b[x], x, 1)
            tree.update(b[y], y, 1)

    print('\n'.join(map(str, answers)))


if __name__ == '__main__':
    main()
