"""Geradores de instâncias. Cada gerador devolve (adj, arestas, c, B), com c e B
em forma fechada quando conhecidos (None quando dependem do sorteio: nesse
caso são obtidos pelo oráculo). Vértices são 0..n-1. As listas de adjacência
são embaralhadas com a semente dada, para não favorecer a ordem de visita.
"""
import random


def _adj(n, arestas, rng):
    adj = [[] for _ in range(n)]
    for a, b in arestas:
        adj[a].append(b)
        adj[b].append(a)
    if rng is not None:
        for l in adj:
            rng.shuffle(l)
    return adj


def _rotulos(n, arestas, rng):
    """Renumera os vértices aleatoriamente (evita que a ordem 0..n-1 coincida
    com a estrutura do grafo)."""
    perm = list(range(n))
    rng.shuffle(perm)
    return [(perm[a], perm[b]) for a, b in arestas]


def caminho(n, semente=0):
    """P_n: pior caso de f, B = n-1, c = 1."""
    rng = random.Random(semente)
    E = _rotulos(n, [(i, i + 1) for i in range(n - 1)], rng)
    return _adj(n, E, rng), E, 1, n - 1


def ciclo(n, semente=0):
    """C_n (n >= 3): melhor caso de f, B = 0, c = 1."""
    rng = random.Random(semente)
    E = _rotulos(n, [(i, (i + 1) % n) for i in range(n)], rng)
    return _adj(n, E, rng), E, 1, 0


def arvore_mais_k(n, k, semente=0):
    """Árvore aleatória (pai de i sorteado em 0..i-1) mais k arestas extras
    distintas. B depende do sorteio (oráculo)."""
    rng = random.Random(semente)
    E = [(rng.randrange(i), i) for i in range(1, n)]
    existentes = {(min(a, b), max(a, b)) for a, b in E}
    while len(E) < n - 1 + k:
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b:
            continue
        e = (min(a, b), max(a, b))
        if e in existentes:
            continue
        existentes.add(e)
        E.append(e)
    E = _rotulos(n, E, rng)
    return _adj(n, E, rng), E, 1, None


def cadeia_de_ciclos(k, L=8, semente=0):
    """k ciclos de comprimento L ligados em sequência por arestas simples:
    n = kL, m = kL + k - 1, B = k - 1, c = 1."""
    rng = random.Random(semente)
    E = []
    for j in range(k):
        base = j * L
        E += [(base + i, base + (i + 1) % L) for i in range(L)]
        if j > 0:
            E.append((base - L + rng.randrange(L), base + rng.randrange(L)))
    n = k * L
    E = _rotulos(n, E, rng)
    return _adj(n, E, rng), E, 1, k - 1


def gnm(n, m, semente=0):
    """Grafo aleatório G(n, m) simples (m arestas distintas sorteadas
    uniformemente). c e B pelo oráculo."""
    if m > n * (n - 1) // 2:
        raise ValueError("m maior que o máximo de arestas de um grafo simples")
    rng = random.Random(semente)
    existentes = set()
    E = []
    while len(E) < m:
        a, b = rng.randrange(n), rng.randrange(n)
        if a == b:
            continue
        e = (min(a, b), max(a, b))
        if e in existentes:
            continue
        existentes.add(e)
        E.append(e)
    return _adj(n, E, rng), E, None, None


def completo(n, semente=0):
    """K_n: m = n(n-1)/2, B = 0 (n >= 3), c = 1."""
    rng = random.Random(semente)
    E = [(i, j) for i in range(n) for j in range(i + 1, n)]
    return _adj(n, E, rng), E, 1, 0 if n >= 3 else n - 1


# ---- escolha de n para um tamanho N = n + m alvo -----------------------

def instancia(familia, N, semente=0):
    """Devolve (adj, arestas, c, B) da família com n + m o mais próximo de N."""
    if familia == "caminho":
        return caminho((N + 1) // 2, semente)
    if familia == "ciclo":
        return ciclo(N // 2, semente)
    if familia == "arvore+k":           # k = n/8 arestas extras
        n = int(round((N + 1) / (2 + 1 / 8)))
        return arvore_mais_k(n, n // 8, semente)
    if familia == "cadeia_ciclos":      # L = 8: n + m = 16k + k - 1
        k = max(2, int(round((N + 1) / 17)))
        return cadeia_de_ciclos(k, 8, semente)
    if familia.startswith("gnm"):       # gnm1, gnm2, gnm8  (m = r n)
        r = int(familia[3:])
        n = max(int(round(N / (1 + r))), 2 * r + 2)
        return gnm(n, r * n, semente)
    if familia == "completo":
        # n + n(n-1)/2 = N  ->  n^2 + n - 2N = 0
        n = int(round((-1 + (1 + 8 * N) ** 0.5) / 2))
        return completo(n, semente)
    raise ValueError(familia)


FAMILIAS = ["caminho", "ciclo", "arvore+k", "cadeia_ciclos",
            "gnm1", "gnm2", "gnm8", "completo"]
