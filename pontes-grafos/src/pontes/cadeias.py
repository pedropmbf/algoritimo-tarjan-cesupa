"""A3: pontes pela decomposição em cadeias (Schmidt, 2013).

1. DFS (iterativa) para obter a ordem de descoberta e o pai de cada vértice.
2. Para cada vértice v, na ordem da DFS, e cada aresta de retorno {v, w} com w
   descendente de v, percorre-se de w para cima pelos pais até um vértice já
   visitado: esse percurso é uma cadeia. Arestas de árvore percorridas ficam
   marcadas.
3. Uma aresta é ponte se e somente se não pertence a nenhuma cadeia, ou seja,
   é aresta de árvore (x, pai[x]) não marcada.
"""


def pontes_cadeias(adj):
    n = len(adj)
    disc = [0] * n
    pai = [-1] * n
    prox = [0] * n
    ordem = []
    tempo = 0
    for r in range(n):
        if disc[r]:
            continue
        tempo += 1
        disc[r] = tempo
        ordem.append(r)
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
                    disc[w] = tempo
                    ordem.append(w)
                    pilha.append(w)
            else:
                pilha.pop()

    visitado = [False] * n
    na_cadeia = [False] * n        # na_cadeia[x]: aresta de árvore (pai[x], x) coberta
    for v in ordem:
        dv = disc[v]
        visitado[v] = True
        for w in adj[v]:
            # aresta de retorno vinda de um descendente w (não é aresta de árvore)
            if disc[w] > dv and pai[w] != v:
                x = w
                while not visitado[x]:
                    visitado[x] = True
                    na_cadeia[x] = True
                    x = pai[x]
    return [(pai[x], x) for x in ordem if pai[x] >= 0 and not na_cadeia[x]]
