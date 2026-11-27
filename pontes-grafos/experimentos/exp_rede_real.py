"""Rede viária real: roadNet-PA (SNAP, Leskovec et al. 2009).

Antes de executar, baixe o arquivo para dados/:
    mkdir -p dados
    curl -L -o dados/roadNet-PA.txt.gz https://snap.stanford.edu/data/roadNet-PA.txt.gz

Mede contagem (== f?), tempo de A1, A2, A3 (3 aquecimentos + 10 medidas) e
o tempo total de A5 com as arestas inseridas em ordem aleatória.
Saída: resultados/rede_real.csv
"""
import os
import random
import statistics
import sys

from comum import RAIZ, escrever_csv, medir_lote

from pontes import (com_pilha_grande, contagem_iterativo, f_teorica,
                    incremental, pontes_cadeias, pontes_iterativo,
                    pontes_recursivo)
from pontes.snap import ler_snap

ARQ = os.path.join(RAIZ, "dados", "roadNet-PA.txt.gz")


def principal():
    if not os.path.exists(ARQ):
        sys.exit(f"arquivo não encontrado: {ARQ} (veja as instruções no topo do script)")
    adj, E = ler_snap(ARQ)
    n, m = len(adj), len(E)
    P, k, c, _ = contagem_iterativo(adj)
    B = len(P)
    f = f_teorica(n, m, c, B)
    print(f"roadNet-PA: n={n} m={m} c={c} B={B} contagem={k} f={f} igual={k == f}")
    Es = list(E)
    random.Random(2024).shuffle(Es)
    ts = medir_lote({"A1": lambda: pontes_recursivo(adj),
                     "A2": lambda: pontes_iterativo(adj),
                     "A3": lambda: pontes_cadeias(adj),
                     "A5": lambda: incremental(n, Es)}, 10, semente=1)
    est = incremental(n, Es)
    assert est.B == B
    lin = []
    for alg, v in ts.items():
        for i, t in enumerate(v):
            lin.append(dict(n=n, m=m, c=c, B=B, contagem=k, f=f, alg=alg, rep=i, ns=t,
                            reenraizamentos=est.reenraizamentos,
                            contraidas=est.contraidas))
        print(alg, f"{statistics.median(v)/1e9:.3f} s")
    escrever_csv("rede_real.csv", lin, list(lin[0]))


if __name__ == "__main__":
    com_pilha_grande(principal)
