from concurrent.futures import ThreadPoolExecutor
from math import isqrt
from time import perf_counter


def sieve(n):
    # 1 означает, что число пока считаем простым; 0 - составное.
    prime = bytearray([1]) * (n + 1)
    prime[0] = 0
    if n >= 1:
        prime[1] = 0

    for p in range(2, isqrt(n) + 1):
        if prime[p]:
            # Меньшие кратные p уже были исключены раньше.
            start = p * p
            count = (n - start) // p + 1
            prime[start:n + 1:p] = bytes(count)

    return prime


def sequential(n):
    return sieve(n).count(1)


def process_segment(left, right, primes):
    # Здесь индексы локальные: индекс 0 соответствует числу left.
    segment = bytearray([1]) * (right - left + 1)

    for p in primes:
        if p * p > right:
            break

        # Первое кратное p внутри сегмента, но не раньше p*p.
        start = max(p * p, ((left + p - 1) // p) * p)
        if start <= right:
            count = (right - start) // p + 1
            segment[start - left::p] = bytes(count)

    return segment.count(1)


def parallel(n, threads):
    if n < 2:
        return 0

    base = sieve(isqrt(n))
    primes = [i for i in range(2, len(base)) if base[i]]

    # Разбиваем отрезок [2, n] на непересекающиеся участки.
    part_size = (n - 1 + threads - 1) // threads

    with ThreadPoolExecutor(max_workers=threads) as executor:
        tasks = []
        for left in range(2, n + 1, part_size):
            right = min(left + part_size - 1, n)
            tasks.append(executor.submit(process_segment, left, right, primes))

        # У каждого потока собственное решето, общей изменяемой памяти нет.
        return sum(task.result() for task in tasks)


def main():
    for n in [1_000_000, 5_000_000, 10_000_000]:
        print(f'\nN = {n:,}')
        start = perf_counter()
        expected = sequential(n)
        seq_time = perf_counter() - start

        print(f'Primes: {expected}')
        print(f'Sequential: {seq_time:.4f} s')
        print('Threads | Time (s) | Speedup | Correct')

        for threads in [1, 2, 4, 8]:
            start = perf_counter()
            result = parallel(n, threads)
            elapsed = perf_counter() - start
            assert result == expected
            print(f'{threads:7d} | {elapsed:8.4f} | {seq_time / elapsed:7.3f} | {result == expected}')


if __name__ == '__main__':
    main()
