"""Leitura de grafos do repositório SNAP (p.ex. roadNet-PA.txt.gz).

Formato: linhas "u<TAB>v", comentários com '#'. O arquivo do SNAP lista cada
aresta nos dois sentidos; laços e repetições são descartados para satisfazer
P2 e P3. Os rótulos são renumerados para 0..n-1.
"""
import gzip


def ler_snap(caminho):
    abre = gzip.open if caminho.endswith(".gz") else open
    ids = {}
    vistas = set()
    E = []
    with abre(caminho, "rt") as f:
        for linha in f:
            if not linha or linha[0] == "#":
                continue
            a, b = linha.split()
            a = ids.setdefault(a, len(ids))
            b = ids.setdefault(b, len(ids))
            if a == b:
                continue
            e = (a, b) if a < b else (b, a)
            if e in vistas:
                continue
            vistas.add(e)
            E.append(e)
    n = len(ids)
    adj = [[] for _ in range(n)]
    for a, b in E:
        adj[a].append(b)
        adj[b].append(a)
    return adj, E
