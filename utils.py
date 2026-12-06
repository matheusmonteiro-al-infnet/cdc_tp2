import random
from itertools import product
from typing import Callable
from time import perf_counter
from tabulate import tabulate

class Node:
    def __init__(self, value):
        self.__value = value
        self.__next:Node = None

    @property
    def value(self):
        return self.__value

    @property
    def next(self):
        return self.__next
    @next.setter
    def next(self, node:"Node"):
        self.__next = node

class LinkedList:
    def __init__(self):
        self.__head:Node = None
        self.__steps = 0
        self.__total = 0

    @property
    def steps(self):
        return self.__steps

    @property
    def head(self):
        return self.__head

    def __len__(self):
        return self.__total

    def insert_start(self, value):
        self.__steps = 0
        node = Node(value)
        node.next = self.__head
        self.__head = node
        self.__total += 1

    def insert_end(self, value):
        self.__steps = 0
        node = Node(value)
        if self.__head is None:
            self.__head = node
            self.__total += 1
            return
        last = self.__head
        self.__steps = 1
        while last.next is not None:
            self.__steps += 1
            last = last.next
        last.next = node
        self.__total += 1

    def find_node(self, value):
        self.__steps = 0
        node = self.__head
        while node is not None:
            self.__steps += 1
            if node.value == value:
                return node
            node = node.next
        return None

    def search(self, value):
        return self.find_node(value) is not None

    def remove(self, value):
        self.__steps = 0
        previous = None
        node = self.__head
        while node is not None:
            self.__steps += 1
            if node.value == value:
                if previous is None:
                    self.__head = node.next
                else:
                    previous.next = node.next
                self.__total -= 1
                return True
            previous = node
            node = node.next
        return False

    def to_list(self):
        values = []
        node = self.__head
        while node is not None:
            values.append(node.value)
            node = node.next
        return values

    def __str__(self):
        if self.__head is None:
            return "(vazia)"
        return " -> ".join(str(v) for v in self.to_list())

class DoublyNode:
    def __init__(self, value):
        self.__value = value
        self.__previous:DoublyNode = None
        self.__next:DoublyNode = None

    @property
    def value(self):
        return self.__value

    @property
    def previous(self):
        return self.__previous

    @previous.setter
    def previous(self, node:"DoublyNode"):
        self.__previous = node

    @property
    def next(self):
        return self.__next

    @next.setter
    def next(self, node:"DoublyNode"):
        self.__next = node

class DoublyLinkedList:
    def __init__(self):
        self.__head:DoublyNode = None
        self.__tail:DoublyNode = None
        self.__steps = 0
        self.__total = 0

    @property
    def steps(self) -> int:
        return self.__steps

    @property
    def head(self):
        return self.__head

    @property
    def tail(self):
        return self.__tail

    def __len__(self) -> int:
        return self.__total

    def insert(self, value) -> DoublyNode:
        node = DoublyNode(value)
        self.__total += 1
        self.__steps = 0
        head = self.__head
        tail = self.__tail
        if head is None:
            self.__head = node
            self.__tail = node
            return node
        if value < head.value:
            node.next = head
            head.previous = node
            self.__head = node
            return node
        if value >= tail.value:
            node.previous = tail
            tail.next = node
            self.__tail = node
            return node
        if value - head.value <= tail.value - value:
            next_node = head
            while next_node.value <= value:
                self.__steps += 1
                next_node = next_node.next
            node.previous = next_node.previous
            node.next = next_node
            next_node.previous.next = node
            next_node.previous = node
            return node
        previous_node = tail
        while previous_node.value > value:
            self.__steps += 1
            previous_node = previous_node.previous
        node.next = previous_node.next
        node.previous = previous_node
        previous_node.next.previous = node
        previous_node.next = node
        return node

    def remove_node(self, node:DoublyNode) -> None:
        self.__steps = 0
        if node.previous is None:
            self.__head = node.next
        else:
            node.previous.next = node.next
        if node.next is None:
            self.__tail = node.previous
        else:
            node.next.previous = node.previous
        node.previous = None
        node.next = None
        self.__total -= 1

    def remove(self, value) -> bool:
        node = self.find_node(value)
        search_steps = self.__steps
        if node is None:
            return False
        self.remove_node(node)
        self.__steps = search_steps
        return True

    def find_node(self, value):
        self.__steps = 0
        head = self.__head
        tail = self.__tail
        if head is None:
            return None
        if value - head.value <= tail.value - value:
            node = head
            while node is not None and node.value <= value:
                self.__steps += 1
                if node.value == value:
                    return node
                node = node.next
            return None
        node = tail
        while node is not None and node.value >= value:
            self.__steps += 1
            if node.value == value:
                return node
            node = node.previous
        return None

    def to_list(self) -> list:
        values = []
        node = self.__head
        while node is not None:
            values.append(node.value)
            node = node.next
        return values

    def to_list_reverse(self) -> list:
        values = []
        node = self.__tail
        while node is not None:
            values.append(node.value)
            node = node.previous
        return values

    def __str__(self) -> str:
        if self.__head is None:
            return "(vazia)"
        return " <-> ".join(str(v) for v in self.to_list())

class CircularDoublyList:
    def __init__(self):
        self.__head:DoublyNode = None
        self.__steps = 0
        self.__total = 0

    @property
    def steps(self) -> int:
        return self.__steps

    @property
    def head(self):
        return self.__head

    def __len__(self) -> int:
        return self.__total

    def insert_end(self, value) -> DoublyNode:
        node = DoublyNode(value)
        self.__total += 1
        self.__steps = 0
        if self.__head is None:
            node.next = node
            node.previous = node
            self.__head = node
            return node
        last = self.__head.previous
        node.previous = last
        node.next = self.__head
        last.next = node
        self.__head.previous = node
        return node

    def insert_start(self, value) -> DoublyNode:
        node = self.insert_end(value)
        self.__head = node
        return node

    def remove_node(self, node:DoublyNode) -> None:
        self.__steps = 0
        if node.next is node:
            self.__head = None
        else:
            node.previous.next = node.next
            node.next.previous = node.previous
            if node is self.__head:
                self.__head = node.next
        node.previous = None
        node.next = None
        self.__total -= 1

    def to_list(self) -> list:
        values = []
        if self.__head is None:
            return values
        node = self.__head
        while True:
            values.append(node.value)
            node = node.next
            if node is self.__head:
                return values

    def __str__(self) -> str:
        if self.__head is None:
            return "(vazia)"
        return " <-> ".join(str(v) for v in self.to_list()) + " <-> (volta)"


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
