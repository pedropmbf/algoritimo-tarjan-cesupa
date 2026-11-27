"""Versões instrumentadas: acumulam o custo de cada linha do pseudocódigo no
modelo de custo unitário do artigo (atribuição, operação aritmética,
comparação, operador lógico, acesso indexado de leitura e devolução custam
1 u.t.; a escrita em posição indexada conta só a atribuição; chamada de
procedimento custa 1; o teste de cada laço executa uma vez a mais que o corpo).

Pseudocódigo de Tarjan com o custo de cada linha (d_u = |Adj[u]|), na mesma
numeração da Tabela 1 do artigo:

  PONTES(G)                                        custo   vezes
   1  n <- |V|; tempo <- 0; P <- vazio; u <- 1        4      1
   2  enquanto u <= n                                 1      n+1
   3     disc[u] <- 0; low[u] <- 0; u <- u + 1        4      n
   4  u <- 1                                          1      1
   5  enquanto u <= n                                 1      n+1
   6     se disc[u] = 0 então                         2      n
   7        VISITA(u, 0)                              1      c
   8     u <- u + 1                                   2      n
   9  devolve P                                       1      1

  VISITA(u, pai)
  10  tempo <- tempo + 1; disc[u] <- tempo            3      n
  11  low[u] <- disc[u]; i <- 1                       3      n
  12  enquanto i <= |Adj[u]|                          2      2m+n
  13     w <- Adj[u][i]                               3      2m
  14     se disc[w] = 0 então                         2      2m
  15        VISITA(w, u)                              1      n-c
  16        low[u] <- min(low[u], low[w])             4      n-c
  17        se low[w] > disc[u] então                 3      n-c
  18           P <- P U {(u, w)}                      2      B
  19     senão se w != pai então                      1      2m-(n-c)
  20        low[u] <- min(low[u], disc[w])            4      2m-2(n-c)
  21     i <- i + 1                                   2      2m

Somando: f(n, m) = 17n + 28m + 2c + 2B + 8.
"""
import sys


def f_teorica(n, m, c, B):
    return 17 * n + 28 * m + 2 * c + 2 * B + 8


def contagem_recursivo(adj):
    """A1 instrumentado. Devolve (pontes, custo, c)."""
    n = len(adj)
    disc = [0] * n
    low = [0] * n
    P = []
    st = {"tempo": 0, "k": 0}

    def visita(u, pai):
        k = 0
        st["tempo"] += 1; k += 2                 # 10a
        disc[u] = st["tempo"]; k += 1            # 10b
        low[u] = disc[u]; k += 2                 # 11a
        k += 1                                   # 11b
        for w in adj[u]:
            k += 2                               # 12 (teste verdadeiro)
            k += 3                               # 13
            k += 2                               # 14
            if disc[w] == 0:
                k += 1                           # 15
                st["k"] += k; k = 0
                visita(w, u)
                low[u] = min(low[u], low[w]); k += 4      # 16
                k += 3                           # 17
                if low[w] > disc[u]:
                    P.append((u, w)); k += 2     # 18
            else:
                k += 1                           # 19
                if w != pai:
                    low[u] = min(low[u], disc[w]); k += 4  # 20
            k += 2                               # 21
        k += 2                                   # 12 (teste final, falso)
        st["k"] += k

    k = 1 + 1 + 1 + 1                            # 1
    for u in range(n):
        k += 1 + 1 + 1 + 2                       # 2, 3
        disc[u] = 0
        low[u] = 0
    k += 1                                       # 2 (teste final)
    k += 1                                       # 4
    c = 0
    for u in range(n):
        k += 1 + 2                               # 5, 6
        if disc[u] == 0:
            k += 1                               # 7
            c += 1
            st["k"] += k; k = 0
            visita(u, -1)
        k += 2                                   # 8
    k += 1 + 1                                   # 5 (teste final), 9
    st["k"] += k
    return P, st["k"], c


def contagem_iterativo(adj):
    """A2 instrumentado: as mesmas linhas do pseudocódigo, executadas com pilha
    explícita. As operações de pilha (um empilhamento e um desempilhamento por
    vértice) são sobrecusto da implementação e são devolvidas à parte.
    Devolve (pontes, custo, c, ops_pilha)."""
    n = len(adj)
    disc = [0] * n
    low = [0] * n
    pai = [-1] * n
    prox = [0] * n
    P = []
    tempo = 0
    k = 1 + 1 + 1 + 1                            # 1
    k += 5 * n + 1                               # 2-3 (laço de inicialização)
    k += 1                                       # 4
    c = 0
    ops_pilha = 0

    def entra(u):
        nonlocal tempo, k
        tempo += 1; k += 2                       # 10a
        disc[u] = tempo; k += 1                  # 10b
        low[u] = disc[u]; k += 2                 # 11a
        k += 1                                   # 11b

    for r in range(n):
        k += 1 + 2                               # 5, 6
        if disc[r] == 0:
            k += 1                               # 7
            c += 1
            entra(r)
            pilha = [r]; ops_pilha += 1
            while pilha:
                u = pilha[-1]
                i = prox[u]
                au = adj[u]
                if i < len(au):
                    k += 2 + 3 + 2               # 12, 13, 14
                    w = au[i]
                    prox[u] = i + 1
                    if disc[w] == 0:
                        k += 1                   # 15
                        pai[w] = u
                        entra(w)
                        pilha.append(w); ops_pilha += 1
                        continue                 # linhas 16-18 e 21 na volta
                    k += 1                       # 19
                    if w != pai[u]:
                        low[u] = min(low[u], disc[w]); k += 4   # 20
                    k += 2                       # 21
                else:
                    k += 2                       # 12 (teste final)
                    pilha.pop(); ops_pilha += 1
                    p = pai[u]
                    if p >= 0:                   # volta da chamada VISITA(u, p)
                        low[p] = min(low[p], low[u]); k += 4    # 16
                        k += 3                   # 17
                        if low[u] > disc[p]:
                            P.append((p, u)); k += 2            # 18
                        k += 2                   # 21 (do laço de p)
        k += 2                                   # 8
    k += 1 + 1                                   # 5 (teste final), 9
    return P, k, c, ops_pilha


def contagem_ingenuo(adj):
    """A4 instrumentado. Pseudocódigo e custos:
       P <- vazio (1); rodada <- 0 (1); u <- 1 (1)
       enquanto u <= n (1, n+1 vezes)
         i <- 1 (1); enquanto i <= |Adj[u]| (2, d_u+1 vezes)
           w <- Adj[u][i] (3); se u < w (1)
             rodada <- rodada + 1 (2); marca[u] <- rodada (1); pilha <- [u] (1)
             enquanto pilha != vazio (1, desempilhamentos+1 vezes)
               x <- desempilha(pilha) (2); j <- 1 (1)
               enquanto j <= |Adj[x]| (2, d_x+1 vezes)
                 y <- Adj[x][j] (3); se marca[y] != rodada (2)
                   se (x=u e y=w) ou (x=w e y=u) (7)
                   senão marca[y] <- rodada (1); empilha(pilha, y) (1)
                 j <- j + 1 (2)
             se marca[w] != rodada (2): P <- P U {(u, w)} (2)
           i <- i + 1 (2)
         u <- u + 1 (2)
       devolve P (1)
    Devolve (pontes, custo)."""
    n = len(adj)
    P = []
    marca = [0] * n
    rodada = 0
    k = 3
    for u in range(n):
        k += 1 + 1                               # teste do laço u, i <- 1
        for w in adj[u]:
            k += 2 + 3 + 1                       # teste i, w <- Adj[u][i], se u < w
            if u < w:
                rodada += 1
                marca[u] = rodada
                k += 2 + 1 + 1
                pilha = [u]
                while pilha:
                    k += 1                       # teste pilha != vazio
                    x = pilha.pop()
                    k += 2 + 1
                    for y in adj[x]:
                        k += 2 + 3 + 2           # teste j, y <- Adj[x][j], se marca
                        if marca[y] != rodada:
                            k += 7
                            if not ((x == u and y == w) or (x == w and y == u)):
                                marca[y] = rodada
                                pilha.append(y)
                                k += 2
                        k += 2                   # j <- j + 1
                    k += 2                       # teste final de j
                k += 1                           # teste final da pilha
                k += 2
                if marca[w] != rodada:
                    P.append((u, w))
                    k += 2
            k += 2                               # i <- i + 1
        k += 2                                   # teste final de i
        k += 2                                   # u <- u + 1
    k += 1 + 1                                   # teste final de u, devolve
    return P, k


def recursivo_com_pilha(adj):
    from .tarjan import com_pilha_grande
    return com_pilha_grande(contagem_recursivo, adj)


if __name__ == "__main__":
    # instância de rastreio: n=7, m=8, c=1, B=2  ->  357 u.t.
    E = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 6), (6, 4)]
    adj = [[] for _ in range(7)]
    for a, b in E:
        adj[a].append(b)
        adj[b].append(a)
    P, k, c = contagem_recursivo(adj)
    print("pontes:", P, "custo:", k, "f:", f_teorica(7, 8, c, len(P)))
    sys.exit(0 if k == f_teorica(7, 8, c, len(P)) == 357 else 1)
