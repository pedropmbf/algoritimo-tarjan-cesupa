"""Experimento incremental: A5 (Westbrook-Tarjan) contra A6 (recálculo com A2
após cada inserção), q = m inserções em ordem aleatória a partir do grafo vazio.

Saídas em resultados/: incremental.csv, recalculo.csv, perfil_insercoes.csv
Uso:  python experimentos/exp_incremental.py [--rapido]
"""
import math
import random
import statistics
import sys

from comum import TAMANHOS, escrever_csv, medir_lote, repeticoes

from pontes import PontesIncremental, incremental, pontes_iterativo, recalculo
from pontes.geradores import instancia

RAPIDO = "--rapido" in sys.argv
FAMS = ["gnm2", "arvore+k"]
TAM_A5 = TAMANHOS[:-1]                         # 2^10 ... 2^20
TAM_A6 = [2 ** k for k in range(9, 14)]        # recálculo: Theta(q(n+m)) -> até 2^13


def sequencia(fam, N):
    adj, E, _, _ = instancia(fam, N, semente=N)
    E = list(E)
    random.Random(1000 + N).shuffle(E)
    return len(adj), E, adj


def principal():
    lin = []
    for fam in FAMS:
        for N in (TAM_A5[:5] if RAPIDO else TAM_A5):
            n, E, adj = sequencia(fam, N)
            q = len(E)
            est = incremental(n, E)               # contadores (determinísticos)
            reps = 3 if RAPIDO else repeticoes(N)
            ts = medir_lote({"A5": lambda: incremental(n, E),
                             "A2": lambda: pontes_iterativo(adj)}, reps, semente=N)
            for i, (t5, t2) in enumerate(zip(ts["A5"], ts["A2"])):
                lin.append(dict(familia=fam, N=N, n=n, q=q, rep=i, ns_A5=t5,
                                ns_A2_final=t2, B_final=est.B,
                                reenraizamentos=est.reenraizamentos,
                                passos_caminho=est.passos_caminho,
                                contraidas=est.contraidas,
                                cota_nlogn=round(n * math.log2(n))))
            t5 = statistics.median(ts["A5"]) / 1e6
            t2 = statistics.median(ts["A2"]) / 1e6
            print(f"A5 {fam} N=2^{N.bit_length()-1} n={n} q={q} {t5:.2f}ms; "
                  f"A2(final)={t2:.2f}ms; reenr={est.reenraizamentos} "
                  f"(n log n={n*math.log2(n):.0f}) contr={est.contraidas}", flush=True)
            escrever_csv("incremental.csv", lin, list(lin[0]))

    lin6 = []
    for fam in FAMS:
        for N in (TAM_A6[:3] if RAPIDO else TAM_A6):
            n, E, _ = sequencia(fam, N)
            reps = 3 if RAPIDO else 10
            ts = medir_lote({"A6": lambda: recalculo(n, E),
                             "A5": lambda: incremental(n, E)}, reps, semente=N)
            for i, (t6, t5) in enumerate(zip(ts["A6"], ts["A5"])):
                lin6.append(dict(familia=fam, N=N, n=n, q=len(E), rep=i,
                                 ns_A6=t6, ns_A5=t5))
            print(f"A6 {fam} N=2^{N.bit_length()-1} "
                  f"A6={statistics.median(ts['A6'])/1e6:.1f}ms "
                  f"A5={statistics.median(ts['A5'])/1e6:.2f}ms", flush=True)
    escrever_csv("recalculo.csv", lin6, list(lin6[0]))

    # perfil do custo por inserção (contadores) numa instância grande
    N = 2 ** (14 if RAPIDO else 18)
    linp = []
    for fam in FAMS:
        n, E, _ = sequencia(fam, N)
        est = PontesIncremental(n)
        ant = 0
        acum = 0
        for i, (a, b) in enumerate(E, 1):
            est.insere(a, b)
            tot = est.reenraizamentos + est.passos_caminho + est.contraidas
            custo = tot - ant + 1              # +1: o teste inicial de cada inserção
            ant = tot
            acum += custo
            linp.append(dict(familia=fam, n=n, i=i, custo=custo, acumulado=acum,
                             B=est.B))
    escrever_csv("perfil_insercoes.csv", linp, list(linp[0]))


if __name__ == "__main__":
    principal()
