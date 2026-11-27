"""A1 e A2: algoritmo de Tarjan (1974) para pontes, versões recursiva e iterativa.

Grafo: listas de adjacência adj[0..n-1] de um grafo simples não dirigido
(pré-condições P1-P3 do artigo). Saída: lista de pontes (u, w), u pai de w
na árvore de DFS.
"""
import sys
import threading


def pontes_recursivo(adj):
    """A1 - Tarjan recursivo. Profundidade de recursão = altura da árvore de DFS."""
    n = len(adj)
    disc = [0] * n
    low = [0] * n
    P = []
    tempo = [0]

    def visita(u, pai):
        tempo[0] += 1
        disc[u] = low[u] = tempo[0]
        for w in adj[u]:
            if disc[w] == 0:
                visita(w, u)
                if low[w] < low[u]:
                    low[u] = low[w]
                if low[w] > disc[u]:
                    P.append((u, w))
            elif w != pai:
                if disc[w] < low[u]:
                    low[u] = disc[w]

    for u in range(n):
        if disc[u] == 0:
            visita(u, -1)
    return P


def com_pilha_grande(func, *args, limite=10**7, pilha_mb=1024):
    """Executa func numa thread com pilha grande e limite de recursão elevado.

    Necessário para A1 em grafos com DFS profunda (p.ex. caminhos longos):
    com o limite padrão do CPython (1000) a versão recursiva falha.
    """
    resultado = {}

    def alvo():
        antigo = sys.getrecursionlimit()
        sys.setrecursionlimit(limite)
        try:
            resultado["v"] = func(*args)
        except BaseException as e:  # noqa: BLE001 - repassado ao chamador
            resultado["e"] = e
        finally:
            sys.setrecursionlimit(antigo)

    # Linux aceita 1 GiB; no Windows o CPython exige pilha estritamente menor
    # que 256 MiB, então tenta tamanhos decrescentes.
    tamanho_antigo = None
    for mb in (pilha_mb, 512, 255, 128, 64):
        try:
            tamanho_antigo = threading.stack_size(mb * 1024 * 1024)
            break
        except ValueError:
            continue
    if tamanho_antigo is None:
        raise RuntimeError("não foi possível aumentar a pilha da thread")
    try:
        t = threading.Thread(target=alvo)
        t.start()
        t.join()
    finally:
        threading.stack_size(tamanho_antigo)
    if "e" in resultado:
        raise resultado["e"]
    return resultado["v"]


def pontes_iterativo(adj):
    """A2 - Tarjan iterativo com pilha explícita (mesma ordem de visita de A1)."""
    n = len(adj)
    disc = [0] * n
    low = [0] * n
    pai = [-1] * n
    prox = [0] * n          # próximo índice a examinar em adj[u]
    P = []
    tempo = 0
    for r in range(n):
        if disc[r]:
            continue
        tempo += 1
        disc[r] = low[r] = tempo
        pilha = [r]
        while pilha:
            u = pilha[-1]
            i = prox[u]
            au = adj[u]
            if i < len(au):
                w = au[i]
                prox[u] = i + 1
                if disc[w] == 0:
                    pai[w] = u
                    tempo += 1
                    disc[w] = low[w] = tempo
                    pilha.append(w)
                elif w != pai[u]:
                    if disc[w] < low[u]:
                        low[u] = disc[w]
            else:
                pilha.pop()
                p = pai[u]
                if p >= 0:
                    if low[u] < low[p]:
                        low[p] = low[u]
                    if low[u] > disc[p]:
                        P.append((p, u))
    return P
