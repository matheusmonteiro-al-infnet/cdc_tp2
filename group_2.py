import sys
from math import log2
from utils import menu, print_table, benchmark, generate_vector

sys.setrecursionlimit(10000)

VALUES = [7, 10, 4, 3, 20, 15, 8, 1]
SAMPLES = 30
SIZES = [500, 1000, 2000]
HISTORY_K = 3
PATTERNS = {
    "aleatório": "random",
    "ordenado": "sorted",
    "decrescente": "reverse",
    "quase ordenado": "nearly_sorted"
}
POSITIONS = {
    "k = 0": lambda n: 0,
    "k = n/2": lambda n: n // 2,
    "k = n-1": lambda n: n - 1
}
CUTOFF = 10
CUTOFFS = [5, 10, 20]

def make_counter():
    return {
        "recursions": 0,
        "comparisons": 0,
        "swaps": 0,
        "shifts": 0,
        "depth": 0
    }

def less(a:int, b:int, counter:dict):
    counter["comparisons"] += 1
    return a < b

def greater(a:int, b:int, counter:dict):
    counter["comparisons"] += 1
    return a > b

def swap(items:list, i:int, j:int, counter:dict):
    items[i], items[j] = items[j], items[i]
    counter["swaps"] += 1

def partition(items:list, left:int, right:int, counter:dict, chosen:int=None):
    if chosen is not None and chosen != right:
        swap(items, chosen, right, counter)
    pivot_index = right
    pivot_value = items[pivot_index]
    right_ptr = right - 1
    left_ptr = left
    while True:
        while left_ptr <= right_ptr and less(items[left_ptr], pivot_value, counter):
            left_ptr += 1
        while right_ptr >= left_ptr and greater(items[right_ptr], pivot_value, counter):
            right_ptr -= 1
        if left_ptr >= right_ptr:
            break
        swap(items, left_ptr, right_ptr, counter)
        left_ptr += 1
    swap(items, left_ptr, pivot_index, counter)
    return left_ptr

def quickselect(items:list, k:int, left:int, right:int, counter:dict) -> int:
    counter["recursions"] += 1
    if left == right:
        return items[left]
    pivot_index = partition(items, left, right, counter)
    if k == pivot_index:
        return items[pivot_index]
    if k < pivot_index:
        return quickselect(items, k, left, pivot_index - 1, counter)
    return quickselect(items, k, pivot_index + 1, right, counter)

def quickselect_kth(values:list, k:int, counter=None):
    if k < 0 or k >= len(values):
        raise ValueError("k fora dos limites do vetor")
    if counter is None:
        counter = make_counter()
    items = values.copy()
    return quickselect(items, k, 0, len(items) - 1, counter)

def kth_smallest(values:list, k:int, counter=None):
    return quickselect_kth(values, k - 1, counter)

def ex01():
    print(f"Vetor: {VALUES}")
    reference = sorted(VALUES)
    print(f"Vetor ordenado (referência): {reference}")
    rows = []
    for k in range(1, len(VALUES) + 1):
        counter = make_counter()
        result = kth_smallest(VALUES, k, counter)
        rows.append([
            k,
            result,
            reference[k - 1],
            counter["recursions"],
            counter["comparisons"],
            counter["swaps"]
        ])
    print_table(
        title="Exercício 1 - Quickselect - k-ésimo menor elemento",
        rows=rows,
        headers=[
            "k",
            "quickselect",
            "sorted[k-1]",
            "recursões",
            "comparações",
            "trocas"
        ]
    )
    print(f"\nVetor original preservado: {VALUES}")

def insertion_sort(items:list, left:int, right:int, counter:dict=None):
    if counter is None:
        counter = make_counter()
    for i in range(left + 1, right + 1):
        value = items[i]
        j = i - 1
        while j >= left and greater(items[j], value, counter):
            items[j + 1] = items[j]
            counter["shifts"] += 1
            j -= 1
        items[j + 1] = value

def choose_pivot_by_history(items:list, left:int, right:int, history:list):
    if not history:
        return right
    recent = history[-HISTORY_K:]
    insertion_sort(recent, 0, len(recent) - 1)
    reference = recent[len(recent) // 2]
    candidates = [left, (left + right) // 2, right]
    best = candidates[0]
    for i in candidates:
        if abs(items[i] - reference) < abs(items[best] - reference):
            best = i
    return best

def quickselect_history(items:list, k:int, left:int, right:int, history:list, counter:dict) -> int:
    counter["recursions"] += 1
    if left == right:
        return items[left]
    chosen = choose_pivot_by_history(items, left, right, history)
    history.append(items[chosen])
    pivot_index = partition(items, left, right, counter, chosen)
    if k == pivot_index:
        return items[pivot_index]
    if k < pivot_index:
        return quickselect_history(items, k, left, pivot_index - 1, history, counter)
    return quickselect_history(items, k, pivot_index + 1, right, history, counter)

def ex02():
    metrics=[
        "comp conv",
        "comp hist",
        "trocas conv",
        "trocas hist",
        "recursões conv",
        "recursões hist",
        "passos conv",
        "passos hist",
        "passos / n conv",
        "passos / n² conv",
        "passos / n hist",
        "passos / n² hist",
        "speedup"
    ]
    def measure(name:str, n:int):
        pattern = PATTERNS[name]
        values = generate_vector(n, pattern)
        out = {}
        for label, position in POSITIONS.items():
            k = position(n)
            plain_counter = make_counter()
            hist_counter = make_counter()
            plain = quickselect(values.copy(), k, 0, n - 1, plain_counter)
            hist = quickselect_history(values.copy(), k, 0, n - 1, [], hist_counter)
            assert plain == hist == sorted(values)[k]
            plain_total = (
                plain_counter["comparisons"] +
                plain_counter["swaps"] +
                plain_counter["recursions"]
            )
            hist_total = (
                hist_counter["comparisons"] +
                hist_counter["swaps"] +
                hist_counter["recursions"]
            )
            out[label] = [
                plain_counter["comparisons"],
                hist_counter["comparisons"],
                plain_counter["swaps"],
                hist_counter["swaps"],
                plain_counter["recursions"],
                hist_counter["recursions"],
                plain_total,
                hist_total,
                plain_total / n,
                plain_total / (n * n),
                hist_total / n,
                hist_total / (n * n),
                plain_total / hist_total
            ]
        return out
    print(f"Histórico K = {HISTORY_K} escolhas; três posições procuradas")
    rows_one_sample = benchmark(
        axes={
            "entrada": ["ordenado", "decrescente"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics,
        samples=1,
        inner="K"
    )
    rows_thirty_samples = benchmark(
        axes={
            "entrada": ["aleatório", "quase ordenado"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics,
        samples=30,
        inner="K"
    )
    rows = rows_one_sample + rows_thirty_samples
    print_table(
        title="Exercício 2 - contagem por entrada e posição",
        rows=rows,
        headers=["entrada", "n", "K"] + metrics[:6],
        floatfmt=(".0f")
    )
    print_table(
        title="Exercício 2 - quem faz menos passos",
        rows=rows,
        headers=["entrada", "n", "K", "passos conv", "passos hist", "speedup"],
        floatfmt=("", ".0f", "", ".0f", ".0f", ".2f")
    )
    print_table(
        title="Exercício 2 - dividido por n e n²",
        rows=rows,
        headers=["entrada", "n", "K"] + metrics[8:12],
        floatfmt=("", ".0f", "", ".2f", ".4f", ".2f", ".4f")
    )

def median_of_three(items:list, left:int, right:int):
    middle = (left + right) // 2
    trio = [
        (items[left], left),
        (items[middle], middle),
        (items[right], right)
    ]
    insertion_sort(trio, 0, 2)
    return trio[1][1]

def quicksort(values:list, use_median:bool=False):
    items = values.copy()
    counter = make_counter()
    def _quicksort(items:list, left:int, right:int, counter:dict, depth:int=0):
        counter["recursions"] += 1
        if depth > counter["depth"]:
            counter["depth"] = depth
        if right - left <= 0:
            return
        chosen = median_of_three(items, left, right) if use_median else right
        pivot_index = partition(items, left, right, counter, chosen)
        _quicksort(items, left, pivot_index - 1, counter, depth + 1)
        _quicksort(items, pivot_index + 1, right, counter, depth + 1)
    _quicksort(items, 0, len(items) - 1, counter)
    return items, counter

def ex03():
    def measure(name:str, n:int):
        pattern = PATTERNS[name]
        values = generate_vector(n, pattern)
        plain_items, plain = quicksort(values)
        med3_items, med3 = quicksort(values, True)
        assert plain_items == med3_items == sorted(values)
        plain_total = (
            plain["comparisons"] +
            plain["swaps"] +
            plain["recursions"]
        )
        med3_total = (
            med3["comparisons"] +
            med3["swaps"] +
            med3["recursions"]
        )
        n_log_n = n * log2(n)
        return(
            plain["comparisons"],
            med3["comparisons"],
            plain["swaps"],
            med3["swaps"],
            plain["recursions"],
            med3["recursions"],
            plain["depth"],
            med3["depth"],
            plain_total,
            med3_total,
            plain_total / med3_total,
            plain_total / n_log_n,
            plain_total / (n * n),
            med3_total / n_log_n,
            med3_total / (n * n)
        )
    metrics = [
        "comp fixo",
        "comp med3",
        "trocas fixo",
        "trocas med3",
        "recursões fixo",
        "recursões med3",
        "profundidade fixo",
        "profundidade med3",
        "passos fixo",
        "passos med3",
        "speedup",
        "passos / n log n fixo",
        "passos / n² fixo",
        "passos / n log n med3",
        "passos / n² med3"
    ]
    rows_one_sample = benchmark(
        axes={
            "entrada": ["ordenado", "decrescente"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics,
        samples=1
    )
    rows_thirty_samples = benchmark(
        axes={
            "entrada": ["aleatório", "quase ordenado"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics,
        samples=30
    )
    rows = rows_one_sample + rows_thirty_samples
    print_table(
        title="Exercício 3 - contagem por entrada",
        rows=rows,
        headers=["entrada", "n"] + metrics[:8],
        floatfmt=(".0f")
    )
    print_table(
        title="Exercício 3 - quem faz menos passos",
        rows=rows,
        headers=["entrada", "n", "passos fixo", "passos med3", "speedup"],
        floatfmt=("", ".0f", ".0f", ".0f", ".2f")
    )
    print_table(
        title="Exercício 3 - dividido por n log n e n²",
        rows=rows,
        headers=["entrada", "n"] + metrics[11:],
        floatfmt=("", ".0f", ".2f", ".4f", ".2f", ".4f")
    )

def partition_two_pivots(items:list, left:int, right:int, counter:dict):
    if greater(items[left], items[right], counter):
        swap(items, left, right, counter)
    small_pivot = items[left]
    large_pivot = items[right]
    smaller_index = left + 1
    larger_index = right - 1
    current_index = left + 1
    while current_index <= larger_index:
        if less(items[current_index], small_pivot, counter):
            swap(items, current_index, smaller_index, counter)
            smaller_index += 1
        elif greater(items[current_index], large_pivot, counter):
            while greater(items[larger_index], large_pivot, counter) and current_index < larger_index:
                larger_index -= 1
            swap(items, current_index, larger_index, counter)
            larger_index -= 1
            if less(items[current_index], small_pivot, counter):
                swap(items, current_index, smaller_index, counter)
                smaller_index += 1
        current_index += 1
    smaller_index -= 1
    larger_index += 1
    swap(items, left, smaller_index, counter)
    swap(items, right, larger_index, counter)
    return smaller_index, larger_index

def ex04():
    items = VALUES.copy()
    counter = make_counter()
    print(f"Vetor: {items}")
    p1, p2 = partition_two_pivots(items, 0, len(items) - 1, counter)
    print(f"Depois de particionar: {items}")
    print(f"Pivô menor: posição {p1}, valor {items[p1]}")
    print(f"Pivô maior: posição {p2}, valor {items[p2]}")
    print_table(
        title="Exercício 4 - as três regiões do particionamento",
        rows=[
            ["menores que o pivô menor", items[:p1]],
            ["entre os dois pivôs", items[p1+1:p2]],
            ["maiores que o pivô maior", items[p2+1:]]
        ],
        headers=["região", "conteúdo"]
    )
    rows = []
    def collect(values, left, right):
        if right - left < 1:
            return
        counter = make_counter()
        low, high = partition_two_pivots(values, left, right, counter)
        rows.append([
            right - left + 1,
            left,
            right,
            str(values[left:right + 1]),
            values[low],
            values[high],
            counter["comparisons"],
            counter["swaps"]
        ])
        collect(values, left, low - 1)
        collect(values, low + 1, high - 1)
        collect(values, high + 1, right)
    values = VALUES.copy()
    collect(values, 0, len(values) - 1)
    print_table(
        title="Exercício 4 - um particionamento por chamada",
        rows=rows,
        headers=["elementos", "início", "fim", "faixa", "pivô menor", "pivô maior", "comp", "trocas"]
    )
    print(f"Vetor ordenado: {values}")

def quicksort_cutoff(values:list, cutoff:int=CUTOFF):
    items = values.copy()
    counter = make_counter()
    def _quicksort_cutoff(items:list, left:int, right:int, counter:dict, depth:int=0):
        counter["recursions"] += 1
        if depth > counter["depth"]:
            counter["depth"] = depth
        if right - left + 1 < cutoff:
            insertion_sort(items, left, right, counter)
            return
        pivot_index = partition(items, left, right, counter)
        _quicksort_cutoff(items, left, pivot_index - 1, counter, depth + 1)
        _quicksort_cutoff(items, pivot_index + 1, right, counter, depth + 1)
    _quicksort_cutoff(items, 0, len(items) - 1, counter)
    return items, counter

def ex05():
    def measure(name:str, n:int):
        pattern = PATTERNS[name]
        values = generate_vector(n, pattern)
        plain_items, plain_counter = quicksort(values)
        cutoff_items, cutoff_counter = quicksort_cutoff(values)
        assert plain_items == cutoff_items == sorted(values)
        plain_total = (
            plain_counter["comparisons"] +
            plain_counter["swaps"] +
            plain_counter["shifts"] +
            plain_counter["recursions"]
        )
        cutoff_total = (
            cutoff_counter["comparisons"] +
            cutoff_counter["swaps"] +
            cutoff_counter["shifts"] +
            cutoff_counter["recursions"]
        )
        return(
            plain_total,
            cutoff_total,
            plain_total / cutoff_total
        )
    def measure_cutoffs(name:str, n:int):
        pattern = PATTERNS[name]
        values = generate_vector(n, pattern)
        out = {}
        for cutoff in CUTOFFS:
            items = values.copy()
            items, counter = quicksort_cutoff(items, cutoff)
            assert items == sorted(values)
            total = (
                counter["comparisons"] +
                counter["swaps"] +
                counter["shifts"] +
                counter["recursions"]
            )
            out[f"corte {cutoff}"] = (
                counter["comparisons"],
                counter["swaps"],
                counter["shifts"],
                counter["recursions"],
                counter["depth"],
                total
            )
        return out
    print(f"Limiar: subvetor com menos de {CUTOFF} elementos vai para o Insertion Sort")
    metrics = [
        "passos puro",
        "passos corte",
        "speedup"
    ]
    rows_one_sample = benchmark(
        axes={
            "entrada": ["ordenado", "decrescente"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics,
        samples=1
    )
    rows_five_sample = benchmark(
        axes={
            "entrada": ["aleatório", "quase ordenado"],
            "n": SIZES
        },
        measure_fn=measure,
        metrics=metrics
    )
    rows = rows_one_sample + rows_five_sample
    print_table(
        title="Exercício 5  - Quicksort puro x Quicksort com corte",
        rows=rows,
        headers=["entrada", "n"] + metrics,
        floatfmt=("", ".0f", ".0f", ".0f", ".2f")
    )
    cutoff_metrics = [
        "comp",
        "trocas",
        "desloc",
        "rec",
        "profund",
        "passos"
    ]
    cutoff_rows_one_sample = benchmark(
        axes={
            "entrada": ["ordenado", "decrescente"],
            "n": SIZES
        },
        measure_fn=measure_cutoffs,
        metrics=cutoff_metrics,
        samples=1,
        inner="limiar"
    )
    cutoff_rows_five_samples = benchmark(
        axes={
            "entrada": ["aleatório", "quase ordenado"],
            "n": SIZES
        },
        measure_fn=measure_cutoffs,
        metrics=cutoff_metrics,
        inner="limiar"
    )
    cutoff_rows = cutoff_rows_one_sample + cutoff_rows_five_samples
    print_table(
        title="Exercício 5 - o efeito do limiar",
        rows=cutoff_rows,
        headers=["entrada", "n", "limiar"] + cutoff_metrics,
        floatfmt=".0f"
    )

def main():
    menu(
        title="Grupo 2 - QuickSort e QuickSelect",
        options={
            "Ex01 - QuickSelect: k-ésimo menor elemento": ex01,
            "Ex02 - Pivô pelas últimas K escolhas": ex02,
            "Ex03 - QuickSort: pivô fixo x mediana de três": ex03,
            "Ex04 - QuickSort: particionamento com dois pivôs": ex04,
            "Ex05 - QuickSort: corte para Insertion Sort": ex05
        }
    )

if __name__ == "__main__":
    main()
