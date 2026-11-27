"""Pico de memória (tracemalloc) de A1, A2, A3 e A5, em execuções separadas das
de tempo (tracemalloc deixa o código várias vezes mais lento).
Saída: resultados/memoria.csv
"""
import random
import tracemalloc

from comum import escrever_csv

from pontes import (com_pilha_grande, incremental, pontes_cadeias,
                    pontes_iterativo, pontes_recursivo)
from pontes.geradores import instancia

TAM = [2 ** k for k in range(10, 18)]


def pico(f):
    tracemalloc.start()
    tracemalloc.reset_peak()
    f()
    _, p = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return p


def principal():
    lin = []
    for fam in ["caminho", "gnm2", "completo"]:
        for N in TAM:
            adj, E, _, _ = instancia(fam, N, semente=N)
            n, m = len(adj), len(E)
            Es = list(E)
            random.Random(N).shuffle(Es)
            algs = {"A1": lambda: pontes_recursivo(adj),
                    "A2": lambda: pontes_iterativo(adj),
                    "A3": lambda: pontes_cadeias(adj),
                    "A5": lambda: incremental(n, Es)}
            for alg, f in algs.items():
                lin.append(dict(familia=fam, N=N, n=n, m=m, alg=alg, bytes=pico(f)))
            print(fam, N, [r["bytes"] for r in lin[-4:]], flush=True)
    escrever_csv("memoria.csv", lin, list(lin[0]))


if __name__ == "__main__":
    com_pilha_grande(principal)
