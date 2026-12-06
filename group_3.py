from utils import (
    LinkedList,
    benchmark,
    menu,
    print_table,
    DoublyLinkedList,
    CircularDoublyList
)

VALUES = [50, 10, 30, 20, 40]
SIZES = [1000, 2000, 4000]
PROCESSES = [("P1", 5), ("P2", 2), ("P3", 4)]
QUANTUM = 2

def ex01():
    items = LinkedList()
    print(f"Lista nova: {items}\n")
    rows = []
    for value in VALUES:
        items.insert_end(value)
        rows.append([
            f"insert_end({value})",
            str(items),
            len(items),
            items.steps
        ])
    items.insert_start(5)
    rows.append([
        "insert_start(5)",
        str(items),
        len(items),
        items.steps
    ])
    print_table(
        title="Exercício 1 - lista encadeada: inserções",
        rows=rows,
        headers=["operação", "lista", "tamanho", "nós visitados"]
    )
    rows = []
    for value in [30, 99]:
        rows.append([
            f"search({value})",
            items.search(value),
            items.steps
        ])
    print_table(
        title="Buscas",
        rows=rows,
        headers=["operação", "resultado", "nós visitados"]
    )
    rows = []
    for value in [5, 30, 40, 99]:
        removed = items.remove(value)
        rows.append([
            f"remove({value})",
            removed,
            str(items),
            items.steps
        ])
    print_table(
        title="Remoções",
        rows=rows,
        headers=["operação", "removeu", "lista", "nós visitados"]
    )
    def measure(n:int):
        values = list(range(n))
        start_list = LinkedList()
        start_steps = 0
        for value in values:
            start_list.insert_start(value)
            start_steps += start_list.steps
        end_list = LinkedList()
        end_steps = 0
        for value in values:
            end_list.insert_end(value)
            end_steps += end_list.steps
        return(
            start_steps,
            end_steps,
            end_steps / (n * n)
        )
    metrics = [
        "insert_start",
        "insert_end",
        "insert_end / n²"
    ]
    rows = benchmark(
        axes={"n": SIZES},
        measure_fn=measure,
        metrics=metrics,
        samples=1
    )
    print_table(
        title="Análise - inserir n valores: nós visitados",
        rows=rows,
        headers=["n"] + metrics,
        floatfmt=(".0f",) * 3 + (".4f",)
    )

def ex02():
    items = DoublyLinkedList()
    nodes = {}
    print(f"Entrada (fora de ordem): {VALUES}\n")
    rows = []
    for value in VALUES:
        nodes[value] = items.insert(value)
        rows.append([
            f"insert({value})",
            str(items),
            len(items),
            items.steps
        ])
    print_table(
        title="Exercício 2 - inserção ordenada",
        rows=rows,
        headers=["operação", "lista", "tamanho", "nós visitados"]
    )
    print(f"\nPercorrendo do início: {items.to_list()}")
    print(f"Percorrendo do fim:    {items.to_list_reverse()}")
    rows = []
    items.remove_node(nodes[30])
    rows.append([
        "remove_node(nó 30)",
        "referência ao nó",
        str(items),
        len(items),
        items.steps
    ])
    for value in [10, 50]:
        items.remove(value)
        rows.append([
            f"remove({value})",
            "busca pelo valor",
            str(items),
            len(items),
            items.steps
        ])
    items.remove(99)
    rows.append([
        "remove(99)",
        "busca pelo valor",
        str(items),
        len(items),
        items.steps
    ])
    print_table(
        title="Remoção: com a referência x buscando pelo valor",
        rows=rows,
        headers=["operação", "forma", "lista", "tamanho", "nós visitados"]
    )

    def measure(n:int):
        values = list(range(n))
        out = {}
        for label, k in (("primeiro (head)", 0), ("meio", n // 2), ("último (tail)", -1)):
            items = DoublyLinkedList()
            refs = [items.insert(value) for value in values]
            items.remove_node(refs[k])
            by_reference = items.steps

            items = DoublyLinkedList()
            for value in values:
                items.insert(value)
            items.remove(values[k])
            searching = items.steps

            out[label] = (
                by_reference,
                searching,
                searching / n
            )
        return out

    metrics = [
        "com referência",
        "buscando",
        "buscando / n"
    ]
    rows = benchmark(
        axes={"n": SIZES},
        measure_fn=measure,
        metrics=metrics,
        samples=1,
        inner="nó removido"
    )
    print_table(
        title="Análise - UMA remoção: nós visitados",
        rows=rows,
        headers=["n", "nó removido"] + metrics,
        floatfmt=(".0f", "") + (".0f",) * 2 + (".4f",)
    )

def round_robin(processes:list, quantum:int):
    queue = CircularDoublyList()
    for name, units in processes:
        queue.insert_end([name, units])
    timeline = []
    clock = 0
    node = queue.head
    while len(queue) > 0:
        name, remaining = node.value
        used = min(quantum, remaining)
        node.value[1] = remaining - used
        clock += used
        finished = node.value[1] == 0
        next_node = node.next
        if finished:
            queue.remove_node(node)
        timeline.append([
            clock,
            name,
            used,
            node.value[1],
            "terminou" if finished else "volta para a fila",
            ", ".join(p[0] for p in queue.to_list()) or "(vazia)"
        ])
        if len(queue) == 0:
            break
        node = next_node
    return timeline


def ex03():
    items = CircularDoublyList()
    for value in ["A", "B", "C"]:
        items.insert_end(value)
    print(f"Lista circular dupla: {items}")

    node = items.head
    forward = []
    for _ in range(7):
        forward.append(node.value)
        node = node.next
    print(f"7 passos para frente: {forward}")

    node = items.head
    backward = []
    for _ in range(7):
        node = node.previous
        backward.append(node.value)
    print(f"7 passos para trás: {backward}\n")

    print(f"Processos: {PROCESSES}")
    print(f"Quantum: {QUANTUM}\n")
    print_table(
        title="Exercício 3 - escalonamento Round-Robin",
        rows=round_robin(PROCESSES, QUANTUM),
        headers=["tempo", "processo", "executou", "falta", "situação", "fila depois"]
    )


def main():
    menu(
        title="Grupo 3 - Estruturas de dados lineares",
        options={
            "Ex01 - Lista encadeada": ex01,
            "Ex02 - Lista duplamente encadeada ordenada": ex02,
            "Ex03 - Lista circular dupla e Round-Robin": ex03,
        }
    )

if __name__ == "__main__":
    main()
