"""Experimento de controle: o crescimento superlinear do tempo vem da
localidade de memória? Compara A2 no MESMO grafo com duas numerações:
  'aleatoria' - rótulos permutados (como nos demais experimentos);
  'dfs'       - vértices renumerados na ordem de descoberta da DFS, de modo
                que disc, low, pai e as listas sejam acessados quase em sequência.
A contagem de operações é idêntica nas duas (mesma DFS); só muda o padrão de
acesso à memória. Saída: resultados/localidade.csv
"""
import statistics

from comum import escrever_csv, medir_lote

from pontes import contagem_iterativo, pontes_iterativo
from pontes.geradores import instancia

TAM = [2 ** k for k in range(12, 22)]


def ordem_dfs(adj):
    n = len(adj)
    vis = [False] * n
    prox = [0] * n
    ordem = []
    for r in range(n):
        if vis[r]:
            continue
        vis[r] = True
        ordem.append(r)
        pilha = [r]
        while pilha:
            u = pilha[-1]
            i = prox[u]
            if i < len(adj[u]):
                w = adj[u][i]
                prox[u] = i + 1
                if not vis[w]:
                    vis[w] = True
                    ordem.append(w)
                    pilha.append(w)
            else:
                pilha.pop()
    return ordem


def renumera(adj):
    ordem = ordem_dfs(adj)
    novo = [0] * len(adj)
    for i, v in enumerate(ordem):
        novo[v] = i
    # listas alocadas na NOVA ordem, para que fiquem contíguas no heap
    return [[novo[w] for w in adj[v]] for v in ordem]


def principal():
    lin = []
    for fam in ["caminho", "gnm2"]:
        for N in TAM:
            adj, E, _, _ = instancia(fam, N, semente=N)
            adj2 = renumera(adj)
            k1 = contagem_iterativo(adj)[1]
            k2 = contagem_iterativo(adj2)[1]
            assert k1 == k2
            ts = medir_lote({"aleatoria": lambda: pontes_iterativo(adj),
                             "dfs": lambda: pontes_iterativo(adj2)}, 10, semente=N)
            for num_, v in ts.items():
                for i, t in enumerate(v):
                    lin.append(dict(familia=fam, N=N, n=len(adj), m=len(E),
                                    numeracao=num_, rep=i, ns=t, contagem=k1))
            print(fam, N, {a: round(statistics.median(v) / 1e6, 2) for a, v in ts.items()},
                  flush=True)
    escrever_csv("localidade.csv", lin, list(lin[0]))


if __name__ == "__main__":
    principal()
