import random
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
        slow: str,
        fast: str,
        label: str = "quantas vezes mais rápido"
    ):
    for row in rows:
        row[label] = speedup(row[slow], row[fast])
    return rows

def average(values: list) -> float:
    return sum(values) / len(values)

def generated_nearly_sorted(n: int):
    values = list(range(n))
    swaps = max(1, n // 20)
    for _ in range(swaps):
        i = random.randint(0, n - 1)
        j = random.randint(0, n - 1)
        values[i], values[j] = values[j], values[i]
    return values

def generate_vector(n: int, pattern: str):
    patterns = {
        "sorted": lambda: list(range(n)),
        "reverse": lambda: list(range(n - 1, -1, -1)),
        "random": lambda: [random.randint(0, n) for _ in range(n)],
        "nearly_sorted": lambda: generated_nearly_sorted(n)
    }
    return patterns[pattern]()

def benchmark(axes:dict, measure_fn, metrics:list, samples:int=5, inner:str=""):
    rows = []
    for combo in product(*axes.values()):
        results = [measure_fn(*combo) for _ in range(samples)]
        first = results[0]
        if isinstance(first, dict):
            assert inner, "measure_fn devolveu dicionário, mas inner não recebeu o nome da coluna do rótulo"
            for key in first:
                assert len(first[key]) == len(metrics), (
                    f"measure_fn devolveu {len(first[key])} valores em {key!r} e metrics tem {len(metrics)} nomes"
                )
                row = dict(zip(axes, combo))
                row[inner] = key
                for i, metric in enumerate(metrics):
                    row[metric] = average([r[key][i] for r in results])
                rows.append(row)
        else:
            assert len(first) == len(metrics), (
                f"measure_fn devolveu {len(first)} valores e metrics tem {len(metrics)} nomes"
            )
            row = dict(zip(axes, combo))
            for i, metric in enumerate(metrics):
                row[metric] = average([r[i] for r in results])
            rows.append(row)
    return rows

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

def print_table(title: str, rows: list, headers: list = None, floatfmt=".2f"):
    if rows and isinstance(rows[0], dict):
        if headers is None:
            headers = list(rows[0])
        rows = [[row[name] for name in headers] for row in rows]
    print(f"\n{title}")
    print(tabulate(
        rows,
        headers=headers,
        tablefmt="github",
        floatfmt=floatfmt)
    )
