"""Testes de corretude: compara A1-A5 com networkx.bridges (oráculo) e verifica
que a contagem instrumentada de A1 e A2 é igual a f(n, m) em toda instância.

Executar a partir da raiz do repositório:  python tests/test_corretude.py
(ou  python -m pytest tests/)
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import networkx as nx  # noqa: E402

from pontes import (com_pilha_grande, contagem_ingenuo, contagem_iterativo,  # noqa: E402
                    contagem_recursivo, f_teorica, incremental,
                    pontes_cadeias, pontes_ingenuo, pontes_iterativo,
                    pontes_recursivo, recalculo)
from pontes.geradores import FAMILIAS, instancia  # noqa: E402


def _norm(P):
    return {(min(a, b), max(a, b)) for a, b in P}


def oraculo(n, E):
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(E)
    return _norm(nx.bridges(G)), nx.number_connected_components(G)


def _casos():
    for fam in FAMILIAS:
        for N in (16, 64, 300, 2000, 10000):
            for s in range(3):
                yield fam, N, s
    rng = random.Random(42)                     # grafos pequenos arbitrários
    for s in range(300):
        n = rng.randint(1, 30)
        m = rng.randint(0, min(60, n * (n - 1) // 2))
        yield "aleatorio", (n, m), s


def _gera(fam, N, s):
    if fam == "aleatorio":
        from pontes.geradores import gnm
        return gnm(N[0], N[1], s)
    return instancia(fam, N, s)


def test_estaticos_e_contagem():
    total = 0
    for fam, N, s in _casos():
        adj, E, c0, B0 = _gera(fam, N, s)
        n, m = len(adj), len(E)
        if fam == "completo" and m > 10**4:
            continue
        esperado, c = oraculo(n, E)
        B = len(esperado)
        if c0 is not None:
            assert c0 == c, (fam, N, s)
        if B0 is not None:
            assert B0 == B, (fam, N, s)
        assert _norm(com_pilha_grande(pontes_recursivo, adj)) == esperado
        assert _norm(pontes_iterativo(adj)) == esperado
        assert _norm(pontes_cadeias(adj)) == esperado
        if m <= 400:
            assert _norm(pontes_ingenuo(adj)) == esperado
            Pn, kn = contagem_ingenuo(adj)
            assert _norm(Pn) == esperado
            if B == 0 and c == 1:   # cota vale quando cada busca alcança o grafo todo
                assert kn >= m * (9 * n + 18 * m), (fam, N, s, kn)
        f = f_teorica(n, m, c, B)
        P1, k1, c1 = com_pilha_grande(contagem_recursivo, adj)
        P2, k2, c2, ops = contagem_iterativo(adj)
        assert _norm(P1) == esperado and _norm(P2) == esperado
        assert c1 == c2 == c
        assert k1 == f, (fam, N, s, k1, f)
        assert k2 == f, (fam, N, s, k2, f)
        assert ops == 2 * n
        total += 1
    return total


def test_rastreio_357():
    E = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 6), (6, 4)]
    adj = [[] for _ in range(7)]
    for a, b in E:
        adj[a].append(b)
        adj[b].append(a)
    assert contagem_recursivo(adj)[1] == 357
    assert contagem_iterativo(adj)[1] == 357


def test_incremental():
    rng = random.Random(7)
    total = 0
    for s in range(200):
        n = rng.randint(2, 40)
        m = rng.randint(0, min(80, n * (n - 1) // 2))
        from pontes.geradores import gnm
        _, E, _, _ = gnm(n, m, s)
        rng.shuffle(E)
        G = nx.Graph()
        G.add_nodes_from(range(n))

        def confere(i, est):
            a, b = E[i - 1]
            G.add_edge(a, b)
            esperado = _norm(nx.bridges(G))
            assert est.B == len(esperado), (s, i)
            atuais = {(min(x, y), max(x, y)) for x, y in E[:i] if est.eh_ponte(x, y)}
            assert atuais == esperado, (s, i)

        incremental(n, E, confere)
        assert recalculo(n, E) == len(_norm(nx.bridges(G)))
        total += 1
    return total


if __name__ == "__main__":
    test_rastreio_357()
    print("rastreio: 357 u.t. OK")
    print("estáticos + contagem == f(n,m):", test_estaticos_e_contagem(), "instâncias OK")
    print("incremental:", test_incremental(), "sequências OK (verificado após cada inserção)")
