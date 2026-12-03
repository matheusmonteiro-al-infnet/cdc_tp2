from itertools import product
from typing import Callable
from time import perf_counter
from tabulate import tabulate

def timed(fn: Callable, *args, **kwargs):
    start = perf_counter()
    result = fn(*args, **kwargs)
    return result, perf_counter() - start

def speedup(baseline: float, improved: float) -> float:
    if improved <= 0:
        return 0.0
    return baseline / improved

def add_speedup(
        rows: list,
        headers: list,
        slow: int,
        fast: int,
        label: str = "quantas vezes mais rápido"
    ):
    for row in rows:
        row.append(speedup(row[slow], row[fast]))
    return rows, headers + [label]

def average(values: list) -> float:
    return sum(values) / len(values)

def benchmark(
        axes: dict,
        measure_fn: Callable,
        metrics: list,
        samples: int = 5
    ):
    rows = []
    for combo in product(*axes.values()):
        results = []
        for _ in range(samples):
            results.append(measure_fn(*combo))
        row = list(combo)
        for i in range(len(metrics)):
            row.append(average([r[i] for r in results]))
        rows.append(row)
    headers = list(axes) + metrics
    return rows, headers

def menu(title: str, options: dict):
    names = list(options)
    while True:
        print(f"\n{'=' * 5} {title} {'=' * 5}")
        for i, name in enumerate(names, start=1):
            print(f"{i} - {name}")
        print("0 - Voltar")
        choice = input("Opção: ")
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            options[names[int(choice) - 1]]()
        else:
            print("Opção inválida")

def print_table(title: str, rows: list, headers: list, floatfmt=".2f"):
    print(f"\n{title}")
    print(tabulate(
        rows,
        headers=headers,
        tablefmt="github",
        floatfmt=floatfmt)
    )
