"""Utilitários comuns aos experimentos."""
import csv
import gc
import os
import platform
import random
import sys
import time

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(RAIZ, "src"))
RES = os.path.join(RAIZ, "resultados")
os.makedirs(RES, exist_ok=True)

TAMANHOS = [2 ** k for k in range(10, 22)]        # n + m = 2^10 ... 2^21
TAMANHOS_INGENUO = [2 ** k for k in range(7, 14)]  # o ingênuo vai só até 2^13
AQUECIMENTO = 3


def repeticoes(N):
    """30 medidas até 2^18; 10 (mínimo exigido) nos três maiores tamanhos."""
    return 30 if N <= 2 ** 18 else 10


def medir_lote(tarefas, reps, aquecimento=AQUECIMENTO, semente=0):
    """tarefas: dict nome -> função sem argumentos. Executa `aquecimento`
    rodadas descartadas e `reps` medidas de cada tarefa, em ordem sorteada,
    com a coleta de lixo desligada durante cada medida.
    Devolve dict nome -> lista de tempos em ns."""
    rng = random.Random(semente)
    agenda = [(nome, i) for nome in tarefas for i in range(aquecimento + reps)]
    rng.shuffle(agenda)
    vistos = {nome: 0 for nome in tarefas}
    tempos = {nome: [] for nome in tarefas}
    for nome, _ in agenda:
        f = tarefas[nome]
        gc.collect()
        gc.disable()
        t0 = time.perf_counter_ns()
        f()
        t1 = time.perf_counter_ns()
        gc.enable()
        vistos[nome] += 1
        if vistos[nome] > aquecimento:
            tempos[nome].append(t1 - t0)
    return tempos


def escrever_csv(nome, linhas, campos):
    caminho = os.path.join(RES, nome)
    with open(caminho, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    return caminho


def ambiente():
    cpu = platform.processor() or ""
    try:
        with open("/proc/cpuinfo") as f:
            for l in f:
                if l.startswith("model name"):
                    cpu = l.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    mem = ""
    try:
        with open("/proc/meminfo") as f:
            kb = int(f.readline().split()[1])
            mem = f"{kb / 2**20:.1f} GiB"
    except OSError:
        pass
    return {
        "cpu": cpu,
        "nucleos": os.cpu_count(),
        "memoria": mem,
        "so": f"{platform.system()} {platform.release()}",
        "python": f"{platform.python_implementation()} {platform.python_version()}",
    }


def oraculo_c_B(n, E):
    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(E)
    return nx.number_connected_components(G), sum(1 for _ in nx.bridges(G))
