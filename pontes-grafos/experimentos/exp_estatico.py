"""Experimento estático: contagem exata (A1/A2 == f) e tempo de A1, A2, A3 em
todas as famílias e tamanhos; A4 (ingênuo) em tamanhos pequenos.

Saídas em resultados/: contagem.csv, tempo.csv, ambiente.json
Uso:  python experimentos/exp_estatico.py [--rapido]
"""
import json
import os
import statistics
import sys

from comum import (RES, TAMANHOS, TAMANHOS_INGENUO, ambiente, escrever_csv,
                   medir_lote, oraculo_c_B, repeticoes)

from pontes import (com_pilha_grande, contagem_iterativo, f_teorica,
                    pontes_cadeias, pontes_ingenuo, pontes_iterativo,
                    pontes_recursivo)
from pontes.geradores import FAMILIAS, instancia

RAPIDO = "--rapido" in sys.argv


def principal():
    tam = TAMANHOS[:6] if RAPIDO else TAMANHOS
    linhas_cont, linhas_t = [], []
    for fam in FAMILIAS:
        for N in tam:
            adj, E, c, B = instancia(fam, N, semente=N)
            n, m = len(adj), len(E)
            if c is None or B is None:
                c, B = oraculo_c_B(n, E)
            # (a) exatidão da contagem
            P, k, c2, ops = contagem_iterativo(adj)
            assert c2 == c and len(P) == B
            linhas_cont.append(dict(familia=fam, N=N, n=n, m=m, c=c, B=B,
                                    contagem=k, f=f_teorica(n, m, c, B),
                                    ops_pilha=ops))
            # (b) tempo
            reps = 3 if RAPIDO else repeticoes(N)
            tarefas = {
                "A1": lambda: pontes_recursivo(adj),
                "A2": lambda: pontes_iterativo(adj),
                "A3": lambda: pontes_cadeias(adj),
            }
            tempos = medir_lote(tarefas, reps, semente=N)
            for alg, ts in tempos.items():
                for i, t in enumerate(ts):
                    linhas_t.append(dict(familia=fam, N=N, n=n, m=m, c=c, B=B,
                                         alg=alg, rep=i, ns=t))
            med = {a: statistics.median(ts) / 1e6 for a, ts in tempos.items()}
            print(f"{fam:14s} N=2^{N.bit_length()-1:2d} n={n:8d} m={m:8d} "
                  f"k==f:{k == f_teorica(n, m, c, B)} "
                  + " ".join(f"{a}={v:9.2f}ms" for a, v in med.items()), flush=True)
            escrever_csv("contagem.csv", linhas_cont, list(linhas_cont[0]))
            escrever_csv("tempo.csv", linhas_t, list(linhas_t[0]))

    # método ingênuo (Theta(m(n+m))): só tamanhos pequenos, G(n, 2n) e ciclo
    for fam in ["gnm2", "ciclo"]:
        for N in TAMANHOS_INGENUO[: (4 if RAPIDO else None)]:
            adj, E, c, B = instancia(fam, N, semente=N)
            n, m = len(adj), len(E)
            if c is None or B is None:
                c, B = oraculo_c_B(n, E)
            reps = 3 if RAPIDO else (30 if N <= 2 ** 11 else 10)
            tempos = medir_lote({"A4": lambda: pontes_ingenuo(adj),
                                 "A2": lambda: pontes_iterativo(adj)}, reps, semente=N)
            for alg, ts in tempos.items():
                for i, t in enumerate(ts):
                    linhas_t.append(dict(familia=fam + "_ing", N=N, n=n, m=m, c=c,
                                         B=B, alg=alg, rep=i, ns=t))
            print(f"ingênuo {fam} N={N} A4={statistics.median(tempos['A4'])/1e6:.1f}ms",
                  flush=True)
    escrever_csv("tempo.csv", linhas_t, list(linhas_t[0]))
    with open(os.path.join(RES, "ambiente.json"), "w") as f:
        json.dump(ambiente(), f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    # tudo numa thread com pilha grande, para A1 rodar sem RecursionError
    com_pilha_grande(principal)
