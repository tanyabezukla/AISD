from concurrent.futures import ThreadPoolExecutor
from operator import mul
from random import Random
from time import perf_counter


def multiply_rows(a, b_cols, start, end):
    result = []

    # Один поток считает только те строки C, которые ему достались.
    for i in range(start, end):
        row = []
        for col in b_cols:
            # Это тот же скалярный продукт sum(A[i][k] * B[k][j]).
            row.append(sum(map(mul, a[i], col)))
        result.append(row)

    return result


def sequential(a, b):
    # Транспонируем B, так удобнее обращаться сразу к ее столбцам.
    b_cols = list(zip(*b))
    return multiply_rows(a, b_cols, 0, len(a))


def parallel(a, b, threads):
    n = len(a)
    b_cols = list(zip(*b))
    part_size = (n + threads - 1) // threads

    with ThreadPoolExecutor(max_workers=threads) as executor:
        tasks = []
        for start in range(0, n, part_size):
            end = min(start + part_size, n)
            tasks.append(executor.submit(multiply_rows, a, b_cols, start, end))

        # Забираем части в том же порядке, чтобы строки не перепутались.
        result = []
        for task in tasks:
            result.extend(task.result())

    return result


def main():
    rng = Random(42)

    for n in [100, 300, 500]:
        a = [[rng.randint(0, 10) for _ in range(n)] for _ in range(n)]
        b = [[rng.randint(0, 10) for _ in range(n)] for _ in range(n)]

        print(f'\nMatrix size: {n} x {n}', flush=True)
        start = perf_counter()
        expected = sequential(a, b)
        seq_time = perf_counter() - start

        print(f'Sequential: {seq_time:.4f} s', flush=True)
        print('Threads | Time (s) | Speedup | Correct', flush=True)

        # Для каждого количества потоков используем одни и те же A и B.
        for threads in [1, 2, 4, 8]:
            start = perf_counter()
            result = parallel(a, b, threads)
            elapsed = perf_counter() - start
            assert result == expected
            print(f'{threads:7d} | {elapsed:8.4f} | {seq_time / elapsed:7.3f} | {result == expected}', flush=True)


if __name__ == '__main__':
    main()
