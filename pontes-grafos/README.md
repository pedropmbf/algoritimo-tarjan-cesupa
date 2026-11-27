# Pontes em grafos: contagem exata, ordem de crescimento e manutenção incremental amortizada

Repositório: https://github.com/pedropmbf/algoritimo-tarjan-cesupa

Código, geradores de instâncias e scripts de experimento do artigo
*Pontes em Grafos: Contagem Exata, Ordem de Crescimento e Manutenção
Incremental Amortizada* (Análise e Projeto de Algoritmos, CESUPA).

## Conteúdo

```
src/pontes/
  tarjan.py         A1 Tarjan recursivo, A2 Tarjan iterativo (pilha explícita)
  cadeias.py        A3 decomposição em cadeias (Schmidt, 2013)
  ingenuo.py        A4 método ingênuo (remove cada aresta e busca)
  incremental.py    A5 incremental de Westbrook e Tarjan (1992), A6 recálculo
  instrumentado.py  versões que contam operações no modelo de custo unitário
                    (pseudocódigo e custo de cada linha no cabeçalho do arquivo)
  geradores.py      famílias de grafos com c e B conhecidos
  snap.py           leitura de grafos do SNAP (roadNet-PA)
tests/test_corretude.py   oráculo networkx + verificação contagem == f(n,m)
experimentos/
  exp_estatico.py     contagem e tempo de A1-A4
  exp_incremental.py  A5 × A6, custo amortizado por inserção
  exp_memoria.py      pico de memória (tracemalloc)
  exp_rede_real.py    roadNet-PA
  analise.py          ajustes, dobramento, figuras e tabelas LaTeX
resultados/           CSVs, figuras e resultados/tex/*.tex (incluídos no artigo)
```

Os algoritmos usam só a biblioteca padrão. A análise e os testes usam NumPy,
Matplotlib e NetworkX (este apenas como oráculo de corretude).

## Reprodução

Requer Python 3.10+.

```bash
pip install numpy matplotlib networkx
python tests/test_corretude.py           # ~5 s
python experimentos/exp_estatico.py      # ~30-40 min (use --rapido para um teste)
python experimentos/exp_incremental.py   # ~10 min
python experimentos/exp_memoria.py       # ~5 min
python experimentos/exp_localidade.py    # ~10 min (controle de localidade)
# rede real (opcional; precisa baixar ~30 MB):
mkdir -p dados
curl -L -o dados/roadNet-PA.txt.gz https://snap.stanford.edu/data/roadNet-PA.txt.gz
python experimentos/exp_rede_real.py
python experimentos/analise.py           # gera figuras e resultados/tex/
```

No Windows (PowerShell): use `python` em vez de `python3` e `curl.exe` em vez de
`curl`. A1 roda numa thread com pilha ampliada; no Windows o máximo aceito pelo
CPython é 255 MiB, e o código escolhe sozinho o maior tamanho permitido.

`resultados/` contém a rodada do PC do grupo (Ryzen 9 9900X, Windows 11,
CPython 3.14); `resultados_nuvem/` contém a réplica na máquina virtual
(Xeon 2 núcleos, Linux, CPython 3.13), usada na Tabela 4.

Depois, compile o artigo (pasta `artigo/`) com `xelatex artigo.tex` duas vezes;
ele inclui `../resultados/tex/*.tex` e `../resultados/fig_*.pdf`, então todas as
tabelas, figuras e números citados no texto são atualizados automaticamente.

Protocolo de medição (em `experimentos/comum.py`): instância gerada fora da
região cronometrada, 3 execuções de aquecimento descartadas, 30 medidas até
n+m = 2^18 e 10 nos tamanhos 2^19 a 2^21, ordem das execuções sorteada, coleta
de lixo desligada durante cada medida; reporta-se a mediana. Todas as sementes
são fixas (a semente de cada instância é o seu tamanho N).

## Resultado-chave verificável

A contagem instrumentada de A1 e A2 é exatamente
`f(n,m) = 17n + 28m + 2c + 2B + 8` em todas as instâncias (testes e
experimentos); na instância de rastreio (n=7, m=8, c=1, B=2) vale 357 u.t.
