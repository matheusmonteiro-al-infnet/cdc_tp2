from utils import (
    menu,
    print_table
)

VALUES = [1, 3, 4, 7, 8, 10, 15, 20, 25, 30, 42, 50]
DEPTH_LIMIT = 2
DISKS = [4, 5]

def recursive_sum(values:list, n:int, counter:list):
    counter[0] += 1
    if n == 0:
        return 0
    return values[n - 1] + recursive_sum(values, n - 1, counter)

def ex01():
    print(f"Vetor: {VALUES}")
    rows = []
    for n in range(len(VALUES) + 1):
        counter = [0]
        total = recursive_sum(values=VALUES, n=n, counter=counter)
        rows.append([
            n,
            VALUES[n - 1] if n > 0 else "-",
            total,
            counter[0]
        ])
    print_table(
        title="Exercício 1 - soma recursiva dos n primeiros",
        rows=rows,
        headers=["n", "n-ésimo elemento", "soma", "chamadas"]
    )

def binary_search_recursive(values:list, target:int, low:int, high:int, counter:list):
    counter[0] += 1
    if low > high:
        return -1
    middle = (low + high) // 2
    if values[middle] == target:
        return middle
    if target < values[middle]:
        return binary_search_recursive(values, target, low, middle - 1, counter)
    return binary_search_recursive(values, target, middle + 1, high, counter)

def ex02():
    print(f"Vetor ordenado: {VALUES}")
    rows = []
    for target in [1, 10, 50, 25, 99]:
        counter = [0]
        index = binary_search_recursive(VALUES, target, 0, len(VALUES) - 1, counter)
        rows.append([
            target,
            index,
            VALUES[index] if index >= 0 else "-",
            counter[0]
        ])
    print_table(
        title="Exercício 2 - busca binária recursiva",
        rows=rows,
        headers=["procurado", "índice", "valor no índice", "chamadas"]
    )

def binary_search_iterative(values:list, target:int, low:int, high:int, counter:list):
    while low <= high:
        counter[0] += 1
        middle = (low + high) // 2
        if values[middle] == target:
            return middle
        if target < values[middle]:
            high = middle - 1
        else:
            low = middle + 1
    return -1

def binary_search_hybrid(values, target, low, high, depth, calls, steps, depth_limit=DEPTH_LIMIT):
    if low > high:
        return -1
    if depth >= depth_limit:
        return binary_search_iterative(values, target, low, high, steps)
    calls[0] += 1
    middle = (low + high) // 2
    if values[middle] == target:
        return middle
    if target < values[middle]:
        return binary_search_hybrid(
            values,
            target,
            low,
            middle - 1,
            depth + 1,
            calls,
            steps,
            depth_limit
        )
    return binary_search_hybrid(
        values,
        target,
        middle + 1,
        high,
        depth + 1,
        calls,
        steps,
        depth_limit
    )

def ex03():
    print(f"Vetor ordenado: {VALUES}")
    print(f"D = {DEPTH_LIMIT} (profundidade em que troca para iterativo)")
    rows = []
    for target in [1, 10, 50, 25, 99]:
        pure = [0]
        binary_search_recursive(VALUES, target, 0, len(VALUES) - 1, pure)
        calls = [0]
        steps = [0]
        index = binary_search_hybrid(VALUES, target, 0, len(VALUES) - 1, 0, calls, steps)
        rows.append([target, index, pure[0], calls[0], steps[0]])
    print_table(
        title="Exercício 3 - recursiva pura x híbrida",
        rows=rows,
        headers=["procurado", "índice", "chamadas (pura)", "chamadas (híbrida)", "passos do laço"]
    )

def hanoi(n:int, a:str, b:str, c:str, moves:list):
    if n == 0:
        return
    hanoi(n - 1, a, c, b, moves)
    moves.append((n, a, c))
    hanoi(n - 1, b, a, c, moves)

def ex04():
    for n in DISKS:
        moves = []
        hanoi(n, "A", "B", "C", moves)
        rows = []
        for i, (disk, source, target) in enumerate(moves, start=1):
            rows.append([
                i,
                disk,
                f"{source} -> {target}"
            ])
        print_table(
            title=f"Exercício 4 - Torre de Hanoi com {n} discos ({len(moves)} movimentos)",
            rows=rows,
            headers=["movimento", "disco", "de -> para"]
        )

def main():
    menu(
        title="Grupo 4 - Algoritmos recursivos",
        options={
            "Ex01 - Soma recursiva dos n primeiros": ex01,
            "Ex02 - Busca binária recursiva": ex02,
            "Ex03 - Busca binária híbrida": ex03,
            "Ex04 - Torre de Hanoi": ex04
        }
    )

if __name__ == "__main__":
    main()
