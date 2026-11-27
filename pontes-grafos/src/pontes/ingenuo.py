"""A4: método ingênuo - para cada aresta (u, w), remove-a e faz uma busca
completa a partir de u; (u, w) é ponte se w não for alcançado.
Em grafo conexo cada busca percorre o grafo inteiro: Theta(m(n+m))."""


def pontes_ingenuo(adj):
    n = len(adj)
    P = []
    marca = [0] * n          # marca[x] == rodada  <=> x alcançado nesta busca
    rodada = 0
    for u in range(n):
        for w in adj[u]:
            if u >= w:
                continue
            rodada += 1
            marca[u] = rodada
            pilha = [u]
            while pilha:
                x = pilha.pop()
                for y in adj[x]:
                    if marca[y] != rodada:
                        if (x == u and y == w) or (x == w and y == u):
                            continue          # aresta removida
                        marca[y] = rodada
                        pilha.append(y)
            if marca[w] != rodada:
                P.append((u, w))
    return P
