import asyncio
import time
import numpy as np
from numba import njit, prange
from utils import (
    add_speedup,
    benchmark,
    menu,
    print_table,
    speedup,
    timed
)

SENSORS = [
    ("temperatura", 0.5),
    ("umidade", 0.3),
    ("pressão", 0.4),
    ("luz", 0.2),
    ("vento", 0.6)
]
BLOCKING_SECONDS = 0.6
TASK_COUNT = 3
PIPELINE_ITEMS = [4, 7, 2, 9, 5]
HOST = "127.0.0.1"
PORT = 8888
CLIENT_COUNT = 3
SERVER_WORK = 0.3
VECTOR_SIZES = [1_000_000, 10_000_000]
MATRIX_SIZES = [200, 400, 600]

async def collect(name, seconds):
    await asyncio.sleep(seconds)
    return {
        "sensor": name,
        "segundos": seconds,
        "leitura": len(name) * 10
    }

async def collect_all_concurrent():
    tasks = [collect(name, seconds) for name, seconds in SENSORS]
    return await asyncio.gather(*tasks)

async def collect_all_sequential():
    results = []
    for name, seconds in SENSORS:
        results.append(await collect(name, seconds))
    return results

def ex01():
    print("Sensores:")
    for name, seconds in SENSORS:
        print(f'{name}: {seconds:.2f}s')

    print(
        f"Soma dos tempos: {sum(s for _, s in SENSORS):.1f} s\n"
        f"Mais lento: {max(s for _, s in SENSORS):.1f} s\n"
    )

    concurrent, t_concurrent = timed(asyncio.run, collect_all_concurrent())
    sequential, t_sequential = timed(asyncio.run, collect_all_sequential())
    assert concurrent == sequential

    print_table(
        title="Resultados agregados (gather devolve na ordem das tarefas)",
        rows=[[r["sensor"], r["segundos"], r["leitura"]] for r in concurrent],
        headers=["sensor", "segundos", "leitura"]
    )
    print_table(
        title="Exercício 1 - asyncio.gather x execução sequencial",
        rows=[
            ["gather (concorrente)", t_concurrent, max(s for _, s in SENSORS)],
            ["sequencial", t_sequential, sum(s for _, s in SENSORS)]
        ],
        headers=["execução", "medido (s)", "esperado (s)"],
        floatfmt=("", ".2f", ".1f")
    )
    print(f"\nConcorrente foi {speedup(t_sequential, t_concurrent):.2f} vezes mais rápido")

def expensive_work(label):
    time.sleep(BLOCKING_SECONDS)
    return f"{label} pronto"

async def direct_call():
    results = []
    for i in range(TASK_COUNT):
        results.append(expensive_work(f"tarefa {i + 1}"))
    return results

async def with_to_thread():
    tasks = [asyncio.to_thread(expensive_work, f"tarefa {i + 1}") for i in range(TASK_COUNT)]
    return await asyncio.gather(*tasks)

def ex02():
    print(
        f"{TASK_COUNT} tarefas de {BLOCKING_SECONDS} s cada, "
        "com time.sleep (função comum, bloqueante)\n"
    )
    direct, t_direct = timed(asyncio.run, direct_call())
    threaded, t_threaded = timed(asyncio.run, with_to_thread())
    assert sorted(direct) == sorted(threaded)
    print_table(
        title="Exercício 2 - chamada direta x asyncio.to_thread",
        rows=[
            ["chamada direta", t_direct,
                  TASK_COUNT * BLOCKING_SECONDS, "o loop fica preso"],
            ["asyncio.to_thread", t_threaded, BLOCKING_SECONDS,
                  "o loop fica livre"]
        ],
        headers=["execução", "medido (s)", "esperado (s)", "Event Loop"],
        floatfmt=("", ".2f", ".1f", "")
    )  
    print(f"\nResultados: {threaded}")

async def stage_collect(items, out_queue, log):
    for item in items:
        await asyncio.sleep(0.05)
        log.append(["coleta", item, item])
        await out_queue.put(item)
    await out_queue.put(None)

async def stage_transform(in_queue, out_queue, log):
    while True:
        item = await in_queue.get()
        if item is None:
            await out_queue.put(None)
            return
        await asyncio.sleep(0.05)
        transformed = item * item
        log.append(["transformação", item, transformed])
        await out_queue.put(transformed)

async def stage_send(in_queue, log, sent):
    while True:
        item = await in_queue.get()
        if item is None:
            return
        await asyncio.sleep(0.05)
        log.append(["envio", item, item])
        sent.append(item)

async def run_pipeline(items):
    collected = asyncio.Queue()
    transformed = asyncio.Queue()
    log = []
    sent = []

    await asyncio.gather(
        stage_collect(items, collected, log),
        stage_transform(collected, transformed, log),
        stage_send(transformed, log, sent),
    )
    return log, sent

def ex03():
    print(f"Itens de entrada: {PIPELINE_ITEMS}")
    print("Etapas: coleta -> transformação (eleva ao quadrado) -> envio\n")
    (log, sent), elapsed = timed(asyncio.run, run_pipeline(PIPELINE_ITEMS))
    print_table(
        title="Exercício 3 - ordem real dos eventos nas três etapas",
        rows=[
            [i, etapa, entrada, saida]
            for i, (etapa, entrada, saida) in enumerate(log, start=1)
        ],
        headers=["#", "etapa", "entrada", "saída"]
    )
    print(f"\nEnviados: {sent}")
    print(f"Tempo total: {elapsed:.2f} s")
    print(f"Se as etapas fossem uma depois da outra: {len(PIPELINE_ITEMS) * 3 * 0.05:.2f} s")

async def blocked_task(index, start, finish_log):
    time.sleep(BLOCKING_SECONDS)
    finish_log.append([f"tarefa {index}", time.perf_counter() - start])

async def fixed_task(index, start, finish_log):
    await asyncio.to_thread(time.sleep, BLOCKING_SECONDS)
    finish_log.append([f"tarefa {index}", time.perf_counter() - start])

async def run_blocked():
    finish_log = []
    start = time.perf_counter()
    await asyncio.gather(
        *[
            blocked_task(i + 1, start, finish_log)
            for i in range(TASK_COUNT)
        ]
    )
    return finish_log

async def run_fixed():
    finish_log = []
    start = time.perf_counter()
    await asyncio.gather(
        *[
            fixed_task(i + 1, start, finish_log)
            for i in range(TASK_COUNT)
        ]
    )
    return finish_log

def ex04():
    print(
        f"{TASK_COUNT} tarefas disparadas juntas com gather, "
        f"cada uma esperando {BLOCKING_SECONDS} s\n"
    )
    blocked, t_blocked = timed(asyncio.run, run_blocked())
    fixed, t_fixed = timed(asyncio.run, run_fixed())

    print_table(
        title="Com o problema - time.sleep dentro da corrotina",
        rows=blocked,
        headers=["tarefa", "terminou em (s)"],
        floatfmt=("", ".2f")
    )
    print_table(
        title="Corrigido - time.sleep dentro de asyncio.to_thread",
        rows=fixed,
        headers=["tarefa", "terminou em (s)"],
        floatfmt=("", ".2f")
    )
    print_table(
        title="Exercício 4 - total",
        rows=[
            ["com o problema", t_blocked, "terminam em fila: o loop fica preso"],
            ["corrigido", t_fixed, "terminam juntas: o loop fica livre"]
        ],
        headers=["versão", "total (s)", "comportamento"],
        floatfmt=("", ".2f", "")
    )

async def handle_client(reader, writer):
    await asyncio.sleep(SERVER_WORK)
    while True:
        data = await reader.read(100)
        if not data:
            break
        writer.write(data)
        await writer.drain()
    writer.close()
    await writer.wait_closed()

async def echo_client(index, log):
    reader, writer = await asyncio.open_connection(HOST, PORT)
    message = f"cliente {index}".encode()
    writer.write(message)
    await writer.drain()
    answer = await reader.read(100)
    log.append([index, message.decode(), answer.decode(), message == answer])
    writer.close()
    await writer.wait_closed()

async def run_echo_server(concurrent):
    server = await asyncio.start_server(handle_client, HOST, PORT)
    log = []
    async with server:
        if concurrent:
            await asyncio.gather(*[
                echo_client(i + 1, log) for i in range(CLIENT_COUNT)
            ])
        else:
            for i in range(CLIENT_COUNT):
                await echo_client(i + 1, log)
    return log

def ex05():
    print(f"Servidor em {HOST}:{PORT}")
    print(f"Clientes: {CLIENT_COUNT}")
    print(f"Tempo de atendimento por cliente: {SERVER_WORK:.2f} s\n")
    log, t_together = timed(asyncio.run, run_echo_server(concurrent=True))
    _, t_one_by_one = timed(asyncio.run, run_echo_server(concurrent=False))
    print_table(
        title="Exercício 5 - servidor de eco com asyncio",
        rows=sorted(log),
        headers=["cliente", "enviou", "recebeu", "eco correto"]
    )
    print_table(
        title="Conexões simultâneas x uma de cada vez",
        rows=[
            ["simultâneas", t_together, SERVER_WORK],
            ["uma de cada vez", t_one_by_one, CLIENT_COUNT * SERVER_WORK]
        ],
        headers=["atendimento", "medido (s)", "esperado (s)"],
        floatfmt=("", ".2f", ".1f")
    )

def sum_python(values):
    total = 0
    for value in values:
        total += value
    return total

@njit
def sum_numba(values):
    total = 0
    for i in range(values.size):
        total += values[i]
    return total

def ex06():
    n = VECTOR_SIZES[0]
    sample = np.arange(n, dtype=np.int64)
    _, t_first = timed(sum_numba, sample)
    _, t_second = timed(sum_numba, sample)
    print(f"Compilação do JIT (n = {n:,})")
    print(f"1ª chamada (compila e soma): {t_first * 1000:.2f} ms")
    print(f"2ª chamada (só soma): {t_second * 1000:.2f} ms")
    print(f"Diferença (a compilação): {(t_first - t_second) * 1000:.2f} ms\n")

    rows = []
    for size in VECTOR_SIZES:
        values = np.arange(size, dtype=np.int64)
        expected = int(values.sum())
        plain, t_plain = timed(sum_python, values)
        warm, t_warm = timed(sum_numba, values)
        assert plain == warm == expected
        rows.append([size, t_plain * 1000, t_warm * 1000, speedup(t_plain, t_warm)])

    print_table(
        title="Exercício 6 - soma de vetor: Python x Numba (já compilada)",
        rows=rows,
        headers=["n", "Python (ms)", "Numba (ms)", "quantas vezes mais rápido"],
        floatfmt=(".0f", ".2f", ".2f", ".0f")
    )

@njit
def matmul_sequential(a, b):
    n = a.shape[0]
    result = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            total = 0
            for k in range(n):
                total += a[i, k] * b[k, j]
            result[i, j] = total
    return result

@njit(parallel=True)
def matmul_parallel(a, b):
    n = a.shape[0]
    result = np.zeros((n, n), dtype=np.float64)
    for i in prange(n):
        for j in range(n):
            total = 0
            for k in range(n):
                total += a[i, k] * b[k, j]
            result[i, j] = total
    return result

def ex07():
    warmup = np.ones((2, 2), dtype=np.float64)
    matmul_sequential(warmup, warmup)
    matmul_parallel(warmup, warmup)

    def measure(n):
        a = np.random.rand(n, n)
        b = np.random.rand(n, n)
        seq, t_seq = timed(matmul_sequential, a, b)
        par, t_par = timed(matmul_parallel, a, b)

        assert np.allclose(seq, par)

        return (t_seq * 1000, t_par * 1000)

    print("Matrizes n x n de números aleatórios\n")
    rows, headers = benchmark(
        axes={"n": MATRIX_SIZES},
        measure_fn=measure,
        metrics=["sequencial (ms)", "paralela (ms)"],
        samples=3
    )
    rows, headers = add_speedup(rows, headers, slow=1, fast=2)

    print_table(
        title="Exercício 7 - multiplicação de matrizes: sequencial x prange",
        rows=rows,
        headers=headers,
        floatfmt=(".0f", ".1f", ".1f", ".2f")
    )

def main():
    menu(
        title="Grupo 1 - Processos assíncronos e paralelos",
        options={
            "Ex01 - Cinco tarefas assíncronas com gather": ex01,
            "Ex02 - asyncio.to_thread": ex02,
            "Ex03 - Pipeline de três etapas com asyncio.Queue": ex03,
            "Ex04 - Bloqueio entre tarefa asyncio e thread": ex04,
            "Ex05 - Servidor de eco com asyncio": ex05,
            "Ex06 - Soma de vetor com Numba": ex06,
            "Ex07 - Multiplicação de matrizes sequencial e paralela": ex07,
        }
    )

if __name__ == "__main__":
    main()
