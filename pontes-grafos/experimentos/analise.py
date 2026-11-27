"""Análise: ajustes, razões de dobramento, figuras e tabelas LaTeX.

Lê resultados/*.csv e escreve resultados/fig_*.pdf e resultados/tex/*.tex,
que o artigo inclui com \\input. Rodar depois dos experimentos:
    python experimentos/analise.py
"""
import csv
import json
import math
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from comum import RES  # noqa: E402

TEX = os.path.join(RES, "tex")
os.makedirs(TEX, exist_ok=True)

# paleta categórica (ordem fixa) + marcadores para leitura em tons de cinza
COR = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17",
       "#6a4ce2", "#ec4647"]
MARC = ["o", "s", "^", "D", "v", "P", "X", "*"]
DIG = {"1": "Um", "2": "Dois", "3": "Tres", "5": "Cinco"}
NOME_FAM = {"caminho": r"$P_n$", "ciclo": r"$C_n$", "arvore+k": "árvore$+n/8$",
            "cadeia_ciclos": "cadeia de ciclos", "gnm1": r"$G(n,n)$",
            "gnm2": r"$G(n,2n)$", "gnm8": r"$G(n,8n)$", "completo": r"$K_n$"}
FAMS = list(NOME_FAM)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e0e0e0", "grid.linewidth": 0.5,
                     "lines.linewidth": 1.2, "lines.markersize": 4,
                     "legend.frameon": False, "pdf.fonttype": 42})


def ler(nome):
    p = os.path.join(RES, nome)
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return list(csv.DictReader(f))


def num(x):
    return f"{x:,.0f}".replace(",", "\\,")


def br(x, d=2):
    return f"{x:.{d}f}".replace(".", "{,}")


macros = {}


def macro(nome, valor):
    macros[nome] = valor


# ------------------------------------------------------------------ contagem
cont = ler("contagem.csv")
for r in cont:
    for k in ("N", "n", "m", "c", "B", "contagem", "f", "ops_pilha"):
        r[k] = int(r[k])
iguais = sum(r["contagem"] == r["f"] for r in cont)
macro("ninstcont", str(len(cont)))
macro("ninstiguais", str(iguais))

with open(os.path.join(TEX, "tab_contagem.tex"), "w") as f:
    f.write("\\begin{tabular}{@{}lrrrrrc@{}}\n\\toprule\n"
            "Família & $n$ & $m$ & $c$ & $B$ & contagem $=f(n,m)$ & $f/(n+m)$\\\\\n\\midrule\n")
    Nmax = max(r["N"] for r in cont)
    for fam in FAMS:
        r = next(x for x in cont if x["familia"] == fam and x["N"] == Nmax)
        f.write(f"{NOME_FAM[fam]} & {num(r['n'])} & {num(r['m'])} & {num(r['c'])} & "
                f"{num(r['B'])} & {num(r['contagem'])} & "
                f"{br(r['contagem']/(r['n']+r['m']))}\\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")

# ajuste das contagens: k = a n + b m + g
A = np.array([[r["n"], r["m"], 1.0] for r in cont])
y = np.array([r["contagem"] for r in cont], float)
w = 1 / y
coef_k, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
macro("contalfa", br(coef_k[0]))
macro("contbeta", br(coef_k[1]))
macro("contrazao", br(coef_k[1] / coef_k[0]))

# ------------------------------------------------------------------ tempo
tempo = ler("tempo.csv")
med = defaultdict(list)
meta = {}
for r in tempo:
    chave = (r["familia"], int(r["N"]), r["alg"])
    med[chave].append(int(r["ns"]))
    meta[(r["familia"], int(r["N"]))] = (int(r["n"]), int(r["m"]))
M = {k: statistics.median(v) for k, v in med.items()}
IQR = {k: (np.percentile(v, 75) - np.percentile(v, 25)) for k, v in med.items()}
macro("iqrmax", br(100 * max(IQR[k] / M[k] for k in M if k[0] in FAMS), 1))
macro("iqrmed", br(100 * statistics.median(IQR[k] / M[k] for k in M if k[0] in FAMS), 1))

ajustes = {}
for alg in ("A1", "A2", "A3"):
    pts = [(meta[(fa, N)], M[(fa, N, alg)]) for (fa, N, a) in M if a == alg and fa in FAMS]
    A = np.array([[n, m, 1.0] for (n, m), _ in pts])
    y = np.array([t for _, t in pts], float)
    w = 1 / y
    c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
    pred = A @ c
    erro = np.abs(pred - y) / y
    ajustes[alg] = (c, float(np.mean(erro)), float(np.max(erro)))

with open(os.path.join(TEX, "tab_ajuste.tex"), "w") as f:
    f.write("\\begin{tabular}{@{}lrrrrrr@{}}\n\\toprule\n"
            "& $\\alpha$ & $\\beta$ & $\\gamma$ & $\\beta/\\alpha$ & erro rel.\\ médio & "
            "erro rel.\\ máx.\\\\\n\\midrule\n")
    f.write(f"Contagem A1/A2 (u.t.) & {br(coef_k[0])} & {br(coef_k[1])} & {br(coef_k[2],1)} & "
            f"{br(coef_k[1]/coef_k[0])} & --- & ---\\\\\n")
    for alg, (c, em, ex) in ajustes.items():
        f.write(f"Tempo {alg} (ns) & {br(c[0],1)} & {br(c[1],1)} & {num(c[2])} & "
                f"{br(c[1]/c[0])} & {br(100*em,1)}\\% & {br(100*ex,1)}\\%\\\\\n")
        macro(f"alfa{DIG[alg[1]]}", br(c[0], 1).replace("{,}", ","))
        macro(f"beta{DIG[alg[1]]}", br(c[1], 1).replace("{,}", ","))
        macro(f"razao{DIG[alg[1]]}", br(c[1] / c[0]))
        macro(f"erro{DIG[alg[1]]}", br(100 * em, 1))
        macro(f"erromax{DIG[alg[1]]}", br(100 * ex, 1))
    f.write("\\bottomrule\n\\end{tabular}\n")


def serie(fam, alg):
    Ns = sorted(N for (fa, N, a) in M if fa == fam and a == alg)
    return Ns, [M[(fam, N, alg)] for N in Ns]


def inclinacao(Ns, Ts, Nmin=2 ** 14):
    xs = [math.log2(N) for N in Ns if N >= Nmin]
    ys = [math.log2(T) for N, T in zip(Ns, Ts) if N >= Nmin]
    return float(np.polyfit(xs, ys, 1)[0])


def razoes(Mx, fam, alg):
    T = lambda N: Mx[(fam, N, alg)]
    antes = (T(2 ** 16) / T(2 ** 10)) ** (1 / 6)
    depois = (T(2 ** 21) / T(2 ** 16)) ** (1 / 5)
    loc = {N: T(2 * N) / T(N) for N in [2 ** k for k in range(10, 21)]}
    return antes, depois, loc


# segunda máquina (opcional): resultados_nuvem/tempo.csv
MN = None
pn = os.path.join(RES, "..", "resultados_nuvem", "tempo.csv")
if os.path.exists(pn):
    dn = defaultdict(list)
    with open(pn) as f:
        for r in csv.DictReader(f):
            dn[(r["familia"], int(r["N"]), r["alg"])].append(int(r["ns"]))
    MN = {k: statistics.median(v) for k, v in dn.items()}

dobr = {}
esparsas = [f for f in FAMS if f != "completo"]
with open(os.path.join(TEX, "tab_dobramento.tex"), "w") as f:
    cab = ("\\begin{tabular}{@{}lccccccc@{}}\n\\toprule\n"
           "& \\multicolumn{4}{c}{PC do grupo} & \\multicolumn{3}{c}{máquina na nuvem}\\\\\n"
           "\\cmidrule(lr){2-5}\\cmidrule(l){6-8}\n"
           "Família & $2^{10}$--$2^{16}$ & $2^{16}$--$2^{21}$ & pico & último & "
           "$2^{10}$--$2^{16}$ & $2^{16}$--$2^{21}$ & último\\\\\n\\midrule\n")
    f.write(cab)
    for fam in FAMS:
        a, d, loc = razoes(M, fam, "A2")
        Np = max(loc, key=loc.get)
        dobr[(fam, "A2")] = d
        lin = (f"{NOME_FAM[fam]} & {br(a)} & {br(d)} & {br(loc[Np])} & {br(loc[2 ** 20])} & ")
        if MN:
            an, dn_, locn = razoes(MN, fam, "A2")
            lin += f"{br(an)} & {br(dn_)} & {br(locn[2 ** 20])}"
        else:
            lin += "--- & --- & ---"
        f.write(lin + "\\\\\n")
    for fam in ("gnm2_ing", "ciclo_ing"):
        Ns, Ts = serie(fam, "A4")
        rs = [Ts[i + 1] / Ts[i] for i in range(len(Ns) - 1) if Ns[i] >= 2 ** 10]
        g = math.exp(statistics.mean(math.log(r) for r in rs))
        sl = inclinacao(Ns, Ts, 2 ** 10)
        nome = NOME_FAM[fam.replace("_ing", "")]
        if "ciclo" in fam:
            pass
        else:
            f.write(f"\\midrule\n{nome}, A4 ($2^{{10}}$ a $2^{{13}}$) & "
                    f"\\multicolumn{{4}}{{c}}{{razão {br(g)}, inclinação {br(sl)}}} & & & \\\\\n")
        chave = "gnm" if "gnm" in fam else "ciclo"
        macro("dobrAquatro" + chave, br(g))
        macro("inclAquatro" + chave, br(sl))
        Nb = max(Ns)
        macro("speedAquatro" + chave, num(M[(fam, Nb, "A4")] / M[(fam, Nb, "A2")]))
        macro("tAquatro" + chave, br(M[(fam, Nb, "A4")] / 1e9, 1))
    f.write("\\bottomrule\n\\end{tabular}\n")

# faixas resumidas (famílias esparsas) para o texto
for alg in ("A1", "A2", "A3"):
    av = [razoes(M, fa, alg)[0] for fa in esparsas]
    dv = [razoes(M, fa, alg)[1] for fa in esparsas]
    macro(f"antes{DIG[alg[1]]}", f"{br(min(av))}--{br(max(av))}")
    macro(f"depois{DIG[alg[1]]}", f"{br(min(dv))}--{br(max(dv))}")
pk = [max(razoes(M, fa, "A2")[2].values()) for fa in esparsas]
macro("picomin", br(min(pk)))
macro("picomax", br(max(pk)))
ult = [razoes(M, fa, "A2")[2][2 ** 20] for fa in esparsas]
macro("ultimopc", f"{br(min(ult))}--{br(max(ult))}")
kn = razoes(M, "completo", "A2")
macro("knantes", br(kn[0]))
macro("kndepois", br(kn[1]))
if MN:
    av = [razoes(MN, fa, "A2")[0] for fa in esparsas]
    dv = [razoes(MN, fa, "A2")[1] for fa in esparsas]
    ul = [razoes(MN, fa, "A2")[2][2 ** 20] for fa in esparsas]
    pkn = [max(razoes(MN, fa, "A2")[2].values()) for fa in esparsas]
    macro("nuvemantes", f"{br(min(av))}--{br(max(av))}")
    macro("nuvemdepois", f"{br(min(dv))}--{br(max(dv))}")
    macro("nuvemultimo", f"{br(min(ul))}--{br(max(ul))}")
    macro("nuvempico", f"{br(min(pkn))}--{br(max(pkn))}")
    Nmx = 2 ** 21
    rr = [M[(fa, Nmx, "A2")] / MN[(fa, Nmx, "A2")] for fa in FAMS]
    macro("pcvsnuvem", f"{br(min(rr))}--{br(max(rr))}")

todas = [v for k, v in dobr.items()]
macro("dobrmin", br(min(todas)))
macro("dobrmax", br(max(todas)))

# T/(n+m) estabilização: faixa de A2 por família para N >= 2^14
faixa = []
for fam in FAMS:
    Ns, Ts = serie(fam, "A2")
    v = [T / (sum(meta[(fam, N)])) for N, T in zip(Ns, Ts) if N >= 2 ** 14]
    faixa += v
macro("porelemmin", br(min(faixa), 0))
macro("porelemmax", br(max(faixa), 0))

# razão entre algoritmos no maior tamanho
Nmax = max(N for (_, N, _) in M)
r12 = [M[(fa, Nmax, "A2")] / M[(fa, Nmax, "A1")] for fa in FAMS]
r32 = [M[(fa, Nmax, "A3")] / M[(fa, Nmax, "A2")] for fa in FAMS]
macro("razAdoisAum", f"{br(min(r12))}--{br(max(r12))}")
macro("razAtresAdois", f"{br(min(r32))}--{br(max(r32))}")

# tempo por operação contada (ns/u.t.) para A2: menor e maior tamanho
fmap = {(r["familia"], r["N"]): r["f"] for r in cont}
nsut = defaultdict(list)
for fam in FAMS:
    for N in sorted(N for (fa, N, a) in M if fa == fam and a == "A2"):
        nsut[N].append(M[(fam, N, "A2")] / fmap[(fam, N)])
Ns_ = sorted(nsut)
macro("nsutmin", br(statistics.median(nsut[Ns_[0]]), 1))
macro("nsutmax", br(statistics.median(nsut[Ns_[-1]]), 1))
macro("nsutfator", br(statistics.median(nsut[Ns_[-1]]) / statistics.median(nsut[Ns_[0]]), 1))
# lei de potência T = a N^k sobre todas as famílias exceto K_n (A2, N >= 2^14)
xs = [math.log2(N) for (fa, N, a) in M if a == "A2" and fa in FAMS and fa != "completo" and N >= 2 ** 14]
ys = [math.log2(M[(fa, N, a)]) for (fa, N, a) in M if a == "A2" and fa in FAMS and fa != "completo" and N >= 2 ** 14]
macro("expoenteAdois", br(float(np.polyfit(xs, ys, 1)[0])))

loc = ler("localidade.csv")
if loc:
    gl = defaultdict(list)
    for r in loc:
        gl[(r["familia"], int(r["N"]), r["numeracao"])].append(int(r["ns"]))
    ML = {k: statistics.median(v) for k, v in gl.items()}
    with open(os.path.join(TEX, "tab_localidade.tex"), "w") as f:
        f.write("\\begin{tabular}{@{}llrrrr@{}}\n\\toprule\n"
                "Família & numeração & $T$ em $2^{12}$ (ms) & $T$ em $2^{21}$ (ms) & "
                "razão de dobramento & inclinação log-log\\\\\n\\midrule\n")
        for fam in ("caminho", "gnm2"):
            for nu, rot in (("aleatoria", "aleatória"), ("dfs", "ordem da DFS")):
                Ns = sorted(N for (fa, N, x) in ML if fa == fam and x == nu)
                Ts = [ML[(fam, N, nu)] for N in Ns]
                g = math.exp(statistics.mean(math.log(Ts[i + 1] / Ts[i]) for i in range(len(Ts) - 1)))
                sl = np.polyfit([math.log2(N) for N in Ns], [math.log2(t) for t in Ts], 1)[0]
                f.write(f"{NOME_FAM[fam]} & {rot} & {br(Ts[0]/1e6)} & {br(Ts[-1]/1e6)} & "
                        f"{br(g)} & {br(sl)}\\\\\n")
                chave = ("cam" if fam == "caminho" else "gnm") + ("aleat" if nu == "aleatoria" else "dfs")
                macro("locdobr" + chave, br(g))
                macro("locincl" + chave, br(sl))
                macro("locT" + chave, br(Ts[-1] / 1e9, 2))
            macro("locganho" + ("cam" if fam == "caminho" else "gnm"),
                  br(ML[(fam, max(Ns), "aleatoria")] / ML[(fam, max(Ns), "dfs")], 1))
        f.write("\\bottomrule\n\\end{tabular}\n")

# -------------------------------------------------- figura 1: tempo estático
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.5))
for i, alg in enumerate(("A1", "A2", "A3")):
    Ns, Ts = serie("gnm2", alg)
    nm = [sum(meta[("gnm2", N)]) for N in Ns]
    ax[0].loglog(nm, [t / 1e6 for t in Ts], marker=MARC[i], color=COR[i], label=alg)
Ns, Ts = serie("gnm2_ing", "A4")
nm = [sum(meta[("gnm2_ing", N)]) for N in Ns]
ax[0].loglog(nm, [t / 1e6 for t in Ts], marker=MARC[3], color=COR[3], label="A4 (ingênuo)")
c = ajustes["A2"][0]
xs = np.logspace(np.log10(900), np.log10(2.3e6), 50)
ax[0].loglog(xs, (c[0] * xs / 3 + c[1] * 2 * xs / 3 + c[2]) / 1e6, color="#888888",
             ls="--", lw=0.9, label="ajuste linear de A2")
ax[0].set_xlabel("$n+m$")
ax[0].set_ylabel("tempo (ms, mediana)")
ax[0].set_title("(a) $G(n,2n)$", loc="left")
ax[0].legend(fontsize=7)
for i, fam in enumerate(FAMS):
    Ns, Ts = serie(fam, "A2")
    nm = [sum(meta[(fam, N)]) for N in Ns]
    ax[1].semilogx(nm, [t / s for t, s in zip(Ts, nm)], marker=MARC[i], color=COR[i],
                   label=NOME_FAM[fam])
ax[1].set_xlabel("$n+m$")
ax[1].set_ylabel("$T/(n+m)$ (ns)")
ax[1].set_title("(b) A2, todas as famílias", loc="left")
ax[1].set_ylim(bottom=0)
ax[1].legend(fontsize=6, ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(RES, "fig_tempo.pdf"))
fig.savefig(os.path.join(RES, "fig_tempo.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------- incremental
inc = ler("incremental.csv")
if inc:
    g = defaultdict(list)
    info = {}
    for r in inc:
        k = (r["familia"], int(r["N"]))
        g[k].append((int(r["ns_A5"]), int(r["ns_A2_final"])))
        info[k] = {c: int(r[c]) for c in ("n", "q", "B_final", "reenraizamentos",
                                          "passos_caminho", "contraidas", "cota_nlogn")}
    linhas = []
    for (fam, N) in sorted(g):
        t5 = statistics.median(a for a, _ in g[(fam, N)])
        t2 = statistics.median(b for _, b in g[(fam, N)])
        d = info[(fam, N)]
        kstar = t5 / t2   # A5 total em "execuções estáticas" de A2 no grafo final
        linhas.append((fam, N, d, t5, t2, kstar))
    with open(os.path.join(TEX, "tab_incremental.tex"), "w") as f:
        f.write("\\begin{tabular}{@{}lrrrrrrr@{}}\n\\toprule\n"
                "Família & $n$ & $q$ & A5 (ms) & A5$/q$ ($\\mu$s) & "
                "re-enr.$/n\\log_2 n$ & contraídas & A5$/$A2\\\\\n\\midrule\n")
        for fam, N, d, t5, t2, ks in linhas:
            if N not in (2 ** 12, 2 ** 20):
                continue
            f.write(f"{NOME_FAM[fam]} & {num(d['n'])} & {num(d['q'])} & {br(t5/1e6,1)} & "
                    f"{br(t5/d['q']/1e3)} & {br(d['reenraizamentos']/d['cota_nlogn'],3)} & "
                    f"{num(d['contraidas'])} & {br(ks,1)}\\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")
    ks = [x[5] for x in linhas]
    macro("razfinalmin", br(min(ks), 1))
    macro("razfinalmax", br(max(ks), 1))
    rr = [x[2]["reenraizamentos"] / x[2]["cota_nlogn"] for x in linhas]
    macro("reenrmax", br(max(rr), 3))
    trab = [(x[2]["reenraizamentos"] + x[2]["passos_caminho"] + x[2]["contraidas"]
             + x[2]["q"]) / x[2]["q"] for x in linhas]
    macro("trabqmin", br(min(trab)))
    macro("trabqmax", br(max(trab)))
    macro("contrmaxfrac", br(max(x[2]["contraidas"] / (x[2]["n"] - 1) for x in linhas), 2))
    porq = [x[3] / x[2]["q"] / 1e3 for x in linhas]
    macro("porqmin", br(min(porq)))
    macro("porqmax", br(max(porq)))
    # inclinação log-log do total de A5
    for fam in ("gnm2", "arvore+k"):
        xs = [math.log2(x[1]) for x in linhas if x[0] == fam and x[1] >= 2 ** 14]
        ys = [math.log2(x[3]) for x in linhas if x[0] == fam and x[1] >= 2 ** 14]
        if len(xs) >= 2:
            macro("inclAcinco" + ("gnm" if fam == "gnm2" else "arv"), br(np.polyfit(xs, ys, 1)[0]))

rec = ler("recalculo.csv")
perfil = ler("perfil_insercoes.csv")
if rec and perfil:
    g6 = defaultdict(list)
    for r in rec:
        g6[(r["familia"], int(r["N"]))].append((int(r["ns_A6"]), int(r["ns_A5"])))
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.5))
    for i, fam in enumerate(("gnm2", "arvore+k")):
        ks = sorted(k for k in g6 if k[0] == fam)
        Ns = [k[1] for k in ks]
        t6 = [statistics.median(a for a, _ in g6[k]) / 1e6 for k in ks]
        t5 = [statistics.median(b for _, b in g6[k]) / 1e6 for k in ks]
        ax[0].loglog(Ns, t6, marker=MARC[2 * i], color=COR[2 * i],
                     label=f"A6 recálculo, {NOME_FAM[fam]}")
        ax[0].loglog(Ns, t5, marker=MARC[2 * i + 1], color=COR[2 * i + 1], ls="-",
                     label=f"A5 incremental, {NOME_FAM[fam]}")
        k13 = (fam, max(Ns))
        macro("speedAseis" + ("gnm" if fam == "gnm2" else "arv"),
              num(statistics.median(a for a, _ in g6[k13]) /
                  statistics.median(b for _, b in g6[k13])))
        macro("tAseis" + ("gnm" if fam == "gnm2" else "arv"),
              br(statistics.median(a for a, _ in g6[k13]) / 1e9, 1))
        sl = np.polyfit([math.log2(N) for N in Ns], [math.log2(t) for t in t6], 1)[0]
        macro("inclAseis" + ("gnm" if fam == "gnm2" else "arv"), br(sl))
        # o menor tamanho: A6 já perde?
        macro("speedAseismin" + ("gnm" if fam == "gnm2" else "arv"),
              br(t6[0] / t5[0], 0))
    ax[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax[0].set_xticks(Ns, [f"$2^{{{N.bit_length()-1}}}$" for N in Ns])
    ax[0].set_xlabel("$n+m$ do grafo final")
    ax[0].set_ylabel("tempo total das $q=m$ inserções (ms)")
    ax[0].set_title("(a) incremental × recálculo", loc="left")
    ax[0].legend(fontsize=6, loc="center right")
    for i, fam in enumerate(("gnm2", "arvore+k")):
        P = [r for r in perfil if r["familia"] == fam]
        n = int(P[0]["n"])
        i_ = np.array([int(r["i"]) for r in P])
        acc = np.array([int(r["acumulado"]) for r in P])
        ax[1].plot(i_ / 1e3, acc / 1e3, color=COR[2 * i], label=f"A5, {NOME_FAM[fam]}")
        custo = np.array([int(r["custo"]) for r in P])
        macro("picoinsercao" + ("gnm" if fam == "gnm2" else "arv"), num(custo.max()))
        macro("mediainsercao" + ("gnm" if fam == "gnm2" else "arv"), br(custo.mean()))
        macro("nperfil" + ("gnm" if fam == "gnm2" else "arv"), num(n))
        ax[1].plot(i_ / 1e3, (n * math.log2(n) + i_) / 1e3, color=COR[2 * i], ls="--", lw=0.9,
                   label=f"cota $n\\log_2 n+i$, {NOME_FAM[fam]}")
        macro("fracperfil" + ("gnm" if fam == "gnm2" else "arv"),
              br(acc[-1] / (n * math.log2(n) + len(P)), 3))
    ax[1].set_xlabel("inserções $i$ (milhares)")
    ax[1].set_ylabel("trabalho acumulado (milhares de passos)")
    ax[1].set_title(f"(b) custo acumulado, $n+m\\approx2^{{18}}$", loc="left")
    ax[1].legend(fontsize=6, loc="center right", bbox_to_anchor=(1.0, 0.42))
    fig.tight_layout()
    fig.savefig(os.path.join(RES, "fig_incremental.pdf"))
    fig.savefig(os.path.join(RES, "fig_incremental.png"), dpi=150)
    plt.close(fig)

# ------------------------------------------------------------------ memória
mem = ler("memoria.csv")
if mem:
    for alg in ("A1", "A2", "A3", "A5"):
        for fam in ("caminho", "gnm2"):
            pts = [r for r in mem if r["alg"] == alg and r["familia"] == fam]
            Nb = max(int(r["N"]) for r in pts)
            r = next(x for x in pts if int(x["N"]) == Nb)
            macro(f"mem{DIG[alg[1]]}" + ("cam" if fam == "caminho" else "gnm"),
                  br(int(r["bytes"]) / (int(r["n"])), 0))
    with open(os.path.join(TEX, "tab_memoria.tex"), "w") as f:
        Nb = max(int(r["N"]) for r in mem)
        f.write("\\begin{tabular}{@{}lrrrr@{}}\n\\toprule\n"
                "Família ($n+m\\approx2^{%d}$), em KiB & A1 & A2 & A3 & A5\\\\\n\\midrule\n"
                % (Nb.bit_length() - 1))
        for fam in ("caminho", "gnm2", "completo"):
            vals = []
            for alg in ("A1", "A2", "A3", "A5"):
                r = next(x for x in mem if x["alg"] == alg and x["familia"] == fam
                         and int(x["N"]) == Nb)
                vals.append(num(int(r["bytes"]) / 1024))
            n = next(int(x["n"]) for x in mem if x["familia"] == fam and int(x["N"]) == Nb)
            f.write(f"{NOME_FAM[fam]} ($n={num(n)}$) & " + " & ".join(vals) + "\\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n")

# --------------------------------------------------------------- rede real
real = ler("rede_real.csv")
with open(os.path.join(TEX, "rede_real.tex"), "w") as f:
    if real:
        r0 = real[0]
        tt = defaultdict(list)
        for r in real:
            tt[r["alg"]].append(int(r["ns"]))
        md = {a: statistics.median(v) / 1e9 for a, v in tt.items()}
        n, m = int(r0["n"]), int(r0["m"])
        prev = (ajustes["A2"][0][0] * n + ajustes["A2"][0][1] * m + ajustes["A2"][0][2]) / 1e9
        nsel = md["A2"] * 1e9 / (n + m)
        sint = [M[(fa, 2 ** 21, "A2")] / sum(meta[(fa, 2 ** 21)]) for fa in esparsas]
        f.write(f"Na roadNet-PA ($n={num(n)}$, $m={num(m)}$), há $c={num(int(r0['c']))}$ "
                f"componentes e $B={num(int(r0['B']))}$ pontes ({br(100*int(r0['B'])/m,0)}\\% das vias). A contagem foi "
                f"{num(int(r0['contagem']))}~u.t., "
                f"{'igual a' if r0['contagem'] == r0['f'] else 'diferente de'} $f(n,m)$. "
                f"As medianas foram {br(md['A1'])}~s (A1), {br(md['A2'])}~s (A2), "
                f"{br(md['A3'])}~s (A3) e {br(md['A5'])}~s (A5, inserindo as $m$ arestas em ordem aleatória). "
                f"Por elemento, A2 levou {br(nsel,0)}~ns, contra {br(min(sint),0)}--{br(max(sint),0)}~ns "
                f"nas sintéticas esparsas em $2^{{21}}$. "
                f"Uma explicação provável, não testada diretamente, é que no SNAP vértices vizinhos "
                f"tendem a ter rótulos próximos, ao contrário dos rótulos permutados dos sintéticos.\n")
    else:
        f.write("\\textbf{[PENDENTE: executar \\texttt{experimentos/exp\\_rede\\_real.py} "
                "com a roadNet-PA baixada do SNAP; este parágrafo é gerado "
                "automaticamente por \\texttt{analise.py}.]}\n")

# ------------------------------------------------------------------ ambiente
amb = json.load(open(os.path.join(RES, "ambiente.json")))
macro("ambcpu", amb["cpu"])
macro("ambnucleos", str(amb["nucleos"]))
macro("ambmem", amb["memoria"].replace(".", ","))
macro("ambso", amb["so"].split("-")[0])
macro("ambpython", amb["python"])

with open(os.path.join(TEX, "macros.tex"), "w") as f:
    f.write("% gerado por experimentos/analise.py - não editar à mão\n")
    for k, v in macros.items():
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(f"{len(macros)} macros; contagem==f em {iguais}/{len(cont)} instâncias")
for k, v in macros.items():
    print(f"  {k} = {v}")
