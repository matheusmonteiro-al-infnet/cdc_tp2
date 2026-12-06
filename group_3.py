from utils import LinkedList, benchmark, menu, print_table

VALUES = [50, 10, 30, 20, 40]
SIZES = [1000, 2000, 4000]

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

def main():
    menu(
        title="Grupo 3 - Estruturas de dados lineares",
        options={
            "Ex01 - Lista encadeada": ex01
        }
    )

if __name__ == "__main__":
    main()
