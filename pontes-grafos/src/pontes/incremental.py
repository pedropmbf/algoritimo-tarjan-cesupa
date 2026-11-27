"""A5 e A6: pontes sob inserção de arestas.

A5 - algoritmo incremental de Westbrook e Tarjan (1992), na variante
O(n log n + q) com estruturas simples:
  * conjuntos disjuntos (união-busca) para as componentes 2-aresta-conexas;
  * conjuntos disjuntos com tamanho para as componentes conexas;
  * floresta de pontes: par[X] aponta, a partir do representante X de uma
    componente 2-aresta-conexa, para um vértice da componente-pai.
Ao inserir (a, b):
  (i)  a e b em árvores distintas  -> re-enraíza a MENOR árvore em a e a
       pendura em b; a nova aresta é ponte;
  (ii) mesma árvore, componentes 2-aresta-conexas distintas -> o caminho
       entre elas na floresta vira ciclo: suas pontes são contraídas;
  (iii) mesma componente 2-aresta-conexa -> nada muda.

A6 - linha de base: recalcula tudo com A2 (Tarjan iterativo) após cada inserção.
"""
from .tarjan import pontes_iterativo


class PontesIncremental:
    def __init__(self, n):
        self.n = n
        self.p2 = list(range(n))       # união-busca das componentes 2-aresta-conexas
        self.t2 = [1] * n
        self.p1 = list(range(n))       # união-busca das componentes conexas
        self.t1 = [1] * n
        self.par = [-1] * n            # floresta de pontes (válido nos representantes de p2)
        self.marca = [0] * n
        self.carimbo = 0
        self.B = 0                     # número de pontes atual
        # contadores (análise amortizada)
        self.reenraizamentos = 0       # passos de re-enraizamento (inversão de ponteiros)
        self.passos_caminho = 0        # passos da busca do ancestral comum
        self.contraidas = 0            # pontes destruídas por contração

    # ---- união-busca -------------------------------------------------
    def _f2(self, x):
        p = self.p2
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    def _f1(self, x):
        p = self.p1
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    def _sobe(self, X):
        q = self.par[X]
        return -1 if q < 0 else self._f2(q)

    # ---- operações ---------------------------------------------------
    def _reenraiza(self, X):
        """Torna X a raiz de sua árvore na floresta de pontes."""
        ant = -1
        x = X
        while x != -1:
            prox = self._sobe(x)
            self.par[x] = ant
            ant = x
            x = prox
            self.reenraizamentos += 1

    def insere(self, a, b):
        A = self._f2(a)
        Bq = self._f2(b)
        if A == Bq:
            return                                   # caso (iii)
        ca = self._f1(a)
        cb = self._f1(b)
        if ca != cb:                                 # caso (i)
            if self.t1[ca] > self.t1[cb]:
                A, Bq, ca, cb = Bq, A, cb, ca
            self._reenraiza(A)
            self.par[A] = Bq
            self.p1[ca] = cb
            self.t1[cb] += self.t1[ca]
            self.B += 1
            return
        # caso (ii): ancestral comum por subida alternada com carimbos
        self.carimbo += 1
        c = self.carimbo
        m = self.marca
        x, y = A, Bq
        while True:
            if x != -1:
                if m[x] == c:
                    lca = x
                    break
                m[x] = c
                x = self._sobe(x)
                self.passos_caminho += 1
            if y != -1:
                if m[y] == c:
                    lca = y
                    break
                m[y] = c
                y = self._sobe(y)
                self.passos_caminho += 1
        caminho = [lca]
        for z in (A, Bq):
            while z != lca:
                caminho.append(z)
                z = self._sobe(z)
                self.passos_caminho += 1
        par_lca = self.par[lca]
        r = lca
        for z in caminho[1:]:                        # une todos no mesmo conjunto
            rz = self._f2(z)
            if self.t2[r] < self.t2[rz]:
                r, rz = rz, r
            self.p2[rz] = r
            self.t2[r] += self.t2[rz]
        self.par[r] = par_lca
        k = len(caminho) - 1                         # pontes do caminho
        self.B -= k
        self.contraidas += k

    def eh_ponte(self, u, w):
        """Para uma aresta já inserida (u, w)."""
        return self._f2(u) != self._f2(w)


def incremental(n, arestas, registrar=None):
    """Insere as arestas em ordem; se registrar for dado, chama
    registrar(i, estrutura) após a i-ésima inserção."""
    E = PontesIncremental(n)
    for i, (a, b) in enumerate(arestas, 1):
        E.insere(a, b)
        if registrar is not None:
            registrar(i, E)
    return E


def recalculo(n, arestas, a_cada=1):
    """A6: recalcula as pontes com A2 a cada `a_cada` inserções.
    Devolve o número de pontes após a última inserção."""
    adj = [[] for _ in range(n)]
    B = 0
    for i, (a, b) in enumerate(arestas, 1):
        adj[a].append(b)
        adj[b].append(a)
        if i % a_cada == 0:
            B = len(pontes_iterativo(adj))
    return B
