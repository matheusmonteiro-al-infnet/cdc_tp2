from utils import menu, print_table

VALUES = [7, 10, 4, 3, 20, 15, 8, 1]

def make_counter():
    return {
        "partitions": 0,
        "comparisons": 0,
        "swaps": 0,
        "shifts": 0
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
    counter["partitions"] += 1
    return left_ptr

def quickselect(items:list, k:int, left:int, right:int, counter:dict):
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
            counter["partitions"],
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
            "partições",
            "comparações",
            "trocas"
        ]
    )
    print(f"\nVetor original preservado: {VALUES}")

def main():
    menu(
        title="Grupo 2 - QuickSort e QuickSelect",
        options={
            "Ex01 - QuickSelect: k-ésimo menor elemento": ex01,
        }
    )

if __name__ == "__main__":
    main()
