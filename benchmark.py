from time import perf_counter

from dsa import HashTable, Record, bubble_sort, insertion_sort, linear_search


def measure(action):
    start = perf_counter()
    result = action()
    return result, round((perf_counter() - start) * 1000, 4)


def run():
    rows = []
    for n in (50, 100, 500):
        data = [Record(i, f"item {(i * 7919) % n}") for i in range(n)]
        table = HashTable()
        for record in data:
            table.put(record.id, record)
        (_, count), ms = measure(lambda: linear_search(data, "name", "missing"))
        rows.append((n, "Linear search", ms, count, "O(n)", "O(1) plus matches"))
        _, ms = measure(lambda: table.get(n - 1))
        rows.append((n, "Hash lookup", ms, "-", "O(1) average, O(n) worst", "O(1)"))
        for label, sorter in (("Bubble sort", bubble_sort), ("Insertion sort", insertion_sort)):
            (_, count), ms = measure(lambda: sorter(data, lambda r: r.name))
            rows.append((n, label, ms, count, "O(n^2) worst", "O(n) copy"))
    return rows
