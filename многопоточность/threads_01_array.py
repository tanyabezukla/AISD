from array import array
from concurrent.futures import ThreadPoolExecutor
from random import Random
from time import perf_counter


def process_part(data, start, end, left, right):
    total = 0
    minimum = data[start]
    maximum = data[start]
    count = 0

    # За один проход считаем сразу все четыре характеристики.
    for i in range(start, end):
        x = data[i]
        total += x
        if x < minimum:
            minimum = x
        if x > maximum:
            maximum = x
        if left <= x <= right:
            count += 1

    return total, minimum, maximum, count


def sequential(data, left, right):
    return process_part(data, 0, len(data), left, right)


def parallel(data, left, right, threads):
    # Делим массив по индексам, чтобы не копировать несколько миллионов чисел.
    part_size = (len(data) + threads - 1) // threads

    with ThreadPoolExecutor(max_workers=threads) as executor:
        tasks = []
        for start in range(0, len(data), part_size):
            end = min(start + part_size, len(data))
            tasks.append(executor.submit(process_part, data, start, end, left, right))

        results = [task.result() for task in tasks]

    # Потоки возвращают свои результаты, а здесь объединяем их в один.
    total = sum(part[0] for part in results)
    minimum = min(part[1] for part in results)
    maximum = max(part[2] for part in results)
    count = sum(part[3] for part in results)

    return total, minimum, maximum, count


def main():
    n = 5_000_000
    left, right = -100, 100
    rng = Random(42)

    # array хранит целые числа компактнее, чем обычный список Python.
    data = array('i', (rng.randint(-1000, 1000) for _ in range(n)))

    print(f'Array size: {n:,}; range: [{left}, {right}]')
    start = perf_counter()
    expected = sequential(data, left, right)
    seq_time = perf_counter() - start

    print('Sum, min, max, count:', expected)
    print(f'Sequential: {seq_time:.4f} s')
    print('Threads | Time (s) | Speedup | Correct')

    # Массив создается только один раз, чтобы условия всех замеров совпадали.
    for threads in [1, 2, 4, 8]:
        start = perf_counter()
        result = parallel(data, left, right, threads)
        elapsed = perf_counter() - start
        assert result == expected
        print(f'{threads:7d} | {elapsed:8.4f} | {seq_time / elapsed:7.3f} | {result == expected}')


if __name__ == '__main__':
    main()
