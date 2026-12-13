"""Gera o notebook do encontro 13: validação do lab01 (Acre) contra os mapas observados e cenários com o erro em mente."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 13 — Validação e cenários

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro13_validacao_cenarios") + """

No encontro 12, o modelo do Acre desmatou a área que a demanda pedia e produziu dois cenários para 2030. Falta a pergunta que decide se esses mapas servem para alguma coisa: **o modelo se parece com o mundo?** Isso é **validação**: comparar o mapa simulado com um mapa **observado** do mesmo ano. É diferente de **verificação**, que pergunta se o programa faz as contas que o modelo diz (por exemplo, se o DisSLUCC dá o mesmo resultado que o LuccME). Um modelo pode estar perfeitamente verificado e mal validado.

O lab01 traz os mapas observados de 2011 e 2014, que o encontro 12 deixou de lado. Hoje:

1. simulado × observado: o mapa da mudança;
2. quantidade e localização;
3. acertos, omissões e falsos alarmes, contra modelos nulos;
4. em mais de uma resolução;
5. calibrar num período e validar no outro;
6. cenários, sabendo o tamanho do erro.

O mesmo roteiro, em inglês e com o código completo, está no [capítulo 26b do livro](https://lambdageo.github.io/geospatial-modeling-python/part5/ch26b_validation/) (Costa, 2026a), que valida também o lab15, um modelo de alocação discreta.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("""## 0. Preparação

No Colab, a primeira célula instala o DisSModel, o DisSLUCC e as bibliotecas de regressão espacial (cerca de 1 minuto)."""))

cells.append(code("""import sys
if "google.colab" in sys.modules:
    %pip install -q "dissmodel==0.7.0" "disslucc==0.6.0" "libpysal==4.15.1" "spreg==1.9.2"

import contextlib
import hashlib
import io
import urllib.request
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import libpysal
import spreg
from dissmodel.core import Environment, Model
from dissmodel.geo.raster.backend import RasterBackend
from disslucc import (AllocationClueLike, AllocationSpec, DemandPreComputedValues,
                      PotentialLinearRegression, RegressionSpec)
from disslucc.validation import pontius_millones

warnings.filterwarnings("ignore", module="spreg")"""))

cells.append(code(celula("csAC.shp", "csAC.dbf", "csAC.shx", "csAC.prj")))

cells.append(code("""for extensao in ("shx", "dbf", "prj", "shp"):
    baixar_conferido(f"csAC.{extensao}")
acre = gpd.read_file(Path("dados") / "csAC.shp")
print(len(acre), "células de 25 km²")"""))

cells.append(md("""A célula abaixo repete, sem mudanças, o que o encontro 12 construiu: a tabela de demanda, o potencial ajustado por regressão e a função `simular`. Não é preciso lê-la de novo; basta rodá-la."""))

cells.append(code("""# ---- do encontro 12 ----
USOS = ["f", "d", "outros"]
TENDENCIA = pd.DataFrame([
    [137878.1691, 19982.62882, 6489.202049], [137622.2199, 20238.57805, 6489.202049],
    [137366.2707, 20494.52729, 6489.202049], [137110.3214, 20750.47652, 6489.202049],
    [136824.6853, 21036.11265, 6489.202049], [136539.0492, 21321.74879, 6489.202049],
    [136253.4130, 21607.38493, 6489.202049]], index=range(2008, 2015), columns=USOS)
VARIAVEIS_D = ["rodovias", "assentamen", "uc_us", "dist_riobr", "fertilidad"]
VARIAVEIS_F = ["assentamen", "uc_us", "uc_pi", "ti", "dist_riobr", "fertilidad"]
VARIAVEIS = sorted(set(VARIAVEIS_D + VARIAVEIS_F))
TOLERANCIA = 200    # km²


def regressao(classe, variaveis):
    return spreg.OLS(acre[[classe]].astype(float).values, acre[variaveis].astype(float).values,
                     name_y=classe, name_x=variaveis)


def como_spec(betas, variaveis):
    b = np.ravel(betas)
    return RegressionSpec(const=float(b[0]), betas={v: float(x) for v, x in zip(variaveis, b[1:])})


POTENCIAL_D = como_spec(regressao("d", VARIAVEIS_D).betas, VARIAVEIS_D)
POTENCIAL_F = como_spec(regressao("f", VARIAVEIS_F).betas, VARIAVEIS_F)
POTENCIAL_OUTROS = RegressionSpec(const=0.0)

linhas, colunas = acre["row"].astype(int).values, acre["col"].astype(int).values
FORMA = (linhas.max() + 1, colunas.max() + 1)


def simular(demanda, max_difference=TOLERANCIA, potencial_d=None):
    \"\"\"Roda o lab01; devolve (mapa de cada ano, iterações da alocação em cada ano).\"\"\"
    grade = RasterBackend(shape=FORMA)
    mascara = np.zeros(FORMA, dtype=np.float32); mascara[linhas, colunas] = 1
    grade.set("mask", mascara)
    for c in USOS + VARIAVEIS:
        a = np.zeros(FORMA, dtype=np.float32); a[linhas, colunas] = acre[c].astype(float).values
        grade.set(c, a)
    env = Environment(end_time=len(demanda) - 1)
    dem = DemandPreComputedValues(annual_demand=demanda[USOS].values.tolist(), land_use_types=USOS)
    pot = PotentialLinearRegression(backend=grade, demand=dem, land_use_types=USOS, land_use_no_data="outros",
                                    potential_data=[[POTENCIAL_F, potencial_d or POTENCIAL_D, POTENCIAL_OUTROS]])
    alo = AllocationClueLike(
        backend=grade, demand=dem, potential=pot, land_use_types=USOS,
        static={"f": -1, "d": -1, "outros": 1}, complementar_lu="f", cell_area=25.0,
        allocation_data=[AllocationSpec(static=s, min_value=0, max_value=1, min_change=0, max_change=1)
                         for s in (-1, -1, 1)],
        max_difference=max_difference, cell_correction=False)
    mapas = []
    class Fotografo(Model):
        def execute(self):
            mapas.append({c: np.asarray(grade.get(c), dtype=np.float64)[linhas, colunas].copy()
                          for c in ["f", "d", "d_pot"]})
    Fotografo()
    with contextlib.redirect_stdout(io.StringIO()):
        env.run()
    return dict(zip(demanda.index, mapas)), list(alo.iterations_per_step)


def mapa(valores, titulo, ax, **kw):
    acre.assign(v=valores).plot(column="v", ax=ax, legend=True, legend_kwds={"shrink": 0.7}, **kw)
    ax.set_title(titulo, fontsize=10)
    ax.set_axis_off()"""))

cells.append(md("""Rodamos o lab01 de 2008 a 2014, com a tolerância de 200 km² do encontro 12, e conferimos a área desmatada contra os mapas observados:"""))

cells.append(code("""simulado, _ = simular(TENDENCIA)
D2008, D2011, D2014 = (acre[c].values.astype(float) for c in ("d", "d2011", "d2014"))
F2008, F2011 = acre["f"].values.astype(float), acre["f2011"].values.astype(float)

pd.DataFrame({"observado (km²)": [D2011.sum() * 25, D2014.sum() * 25],
              "simulado (km²)": [simulado[2011]["d"].sum() * 25, simulado[2014]["d"].sum() * 25]},
             index=[2011, 2014]).round(0)"""))

cells.append(md("""Os totais batem, mas não por mérito do modelo: a demanda do lab01 **foi tirada** dos mapas observados de 2011 e 2014. A quantidade estava dada. O que resta validar é a **localização**.

## 1. Simulado × observado

Comparar os mapas de desmatado de 2014 diretamente engana: a maior parte do desmatado de 2014 já existia em 2008, e qualquer modelo que não apague o passado acerta essa parte. A comparação que interessa é a da **mudança**: o ganho de desmatado de 2008 a 2014, observado e simulado."""))

cells.append(code("""ganho_obs = D2014 - D2008
ganho_sim = simulado[2014]["d"] - D2008
for nome, g in (("observado", ganho_obs), ("simulado", ganho_sim)):
    print(f"{nome:>9}: {g.sum() * 25:6.0f} km²; células que ganharam mais de 0,001: {(g > 0.001).sum():4d}; "
          f"maior ganho numa célula: {g.max():.2f}")

fig, eixos = plt.subplots(1, 2, figsize=(11, 4))
mapa(ganho_obs, "ganho de desmatado observado, 2008 a 2014", eixos[0], cmap="Reds", vmin=0, vmax=0.1)
mapa(ganho_sim, "ganho de desmatado simulado, 2008 a 2014", eixos[1], cmap="Reds", vmin=0, vmax=0.1)
plt.tight_layout()"""))

cells.append(md("""Os dois mapas usam a mesma escala (até 0,1; acima disso, a cor é a mesma). O observado é **concentrado**: poucas células ganham muito, ao longo das frentes de desmatamento. O simulado é **espalhado**: quase todas as células ganham um pouco, como o encontro 12 já tinha mostrado.

✏️ **Pergunta 1.** As manchas fortes do mapa observado coincidem com as do simulado? Se o modelo tivesse acertado, como os dois mapas deveriam ficar?

## 2. Quantidade e localização

O erro de um mapa simulado tem duas origens (Pontius e Millones, 2011):

- **quantidade**: o modelo mudou mais ou menos área do que o observado?
- **localização**: com a quantidade certa, mudou nos lugares errados?

O erro total é a soma das diferenças, em módulo, célula a célula. O DisSLUCC tem a decomposição pronta, `pontius_millones`, que funciona com frações (e se reduz à fórmula clássica quando o mapa é de 0 e 1). Ela devolve médias por célula; multiplicamos por 25 km² e pelo número de células para ler em km².

Comparamos o modelo com o modelo nulo mais simples, a **persistência**: "nada muda", o mapa de 2008 repetido em 2014."""))

cells.append(code("""def erro_km2(previsto, observado):
    r = pontius_millones(previsto, observado)
    return {"total": r["mae"] * r["n"] * 25, "quantidade": r["quantity_disagreement"] * r["n"] * 25,
            "localização": r["allocation_disagreement"] * r["n"] * 25}

pd.DataFrame({"modelo (lab01)": erro_km2(simulado[2014]["d"], D2014),
              "persistência": erro_km2(D2008, D2014)}).T.round(0)"""))

cells.append(md("""✏️ **Pergunta 2.** O modelo erra **mais** que "nada muda". Como pode? Olhe de onde vem o erro de cada um. (Dica: quem não desmata nada não pode desmatar no lugar errado.)

## 3. Acertos, omissões e falsos alarmes

A persistência não é um adversário justo: ela erra a quantidade de propósito. Para avaliar só a localização, olhamos a mudança e a separamos em três partes, célula a célula, em km²:

- **acerto**: a parte da mudança que está nos dois mapas, `min(simulado, observado)`;
- **omissão**: a mudança observada que o modelo não previu;
- **falso alarme**: a mudança simulada que não aconteceu.

A **figura de mérito** (Pontius et al., 2008) é a fração de acertos em toda a mudança, simulada ou observada: acerto / (acerto + omissão + falso alarme). 1 seria acertar tudo; 0, não acertar nada. Aqui ela está escrita para frações; com mapas de 0 e 1, é a fórmula de sempre."""))

cells.append(code("""def merito(previsto, observado):
    \"\"\"Acerto, omissão e falso alarme da mudança (km²) e a figura de mérito.\"\"\"
    p, o = np.clip(previsto, 0, None), np.clip(observado, 0, None)
    acerto = np.minimum(p, o).sum() * 25
    omissao = np.clip(o - p, 0, None).sum() * 25
    falso = np.clip(p - o, 0, None).sum() * 25
    return {"acerto": acerto, "omissão": omissao, "falso alarme": falso,
            "figura de mérito": acerto / (acerto + omissao + falso)}

pd.Series(merito(ganho_sim, ganho_obs)).round(3)"""))

cells.append(md("""Uma figura de mérito de 0,12 é pouco ou muito? Depende do que se consegue **sem** o modelo. Dois modelos nulos que acertam a quantidade e não sabem nada do lugar:

- **uniforme**: cada célula perde a mesma fração da floresta que tem;
- **sorteio**: a mesma área, distribuída ao acaso entre as células de floresta (20 sorteios, cada um com a sua semente).

Se o modelo não for melhor que eles, o potencial não está ajudando a escolher o lugar."""))

cells.append(code("""total = ganho_obs.sum()
uniforme = F2008 / F2008.sum() * total

sorteios = []
for semente in range(20):    # 🔧 mais sorteios deixam a média mais estável
    peso = np.random.default_rng(semente).dirichlet(np.ones(len(acre))) * F2008
    sorteios.append(merito(np.minimum(peso / peso.sum() * total, F2008), ganho_obs)["figura de mérito"])

tabela = pd.DataFrame({"modelo (lab01)": merito(ganho_sim, ganho_obs), "uniforme": merito(uniforme, ganho_obs)}).T
tabela.loc["sorteio (média de 20)"] = [np.nan, np.nan, np.nan, np.mean(sorteios)]
print(f"sorteio: figura de mérito de {min(sorteios):.3f} a {max(sorteios):.3f}")
tabela.round({"acerto": 0, "omissão": 0, "falso alarme": 0, "figura de mérito": 3})"""))

cells.append(code("""p, o = ganho_sim, ganho_obs
fig, eixos = plt.subplots(1, 3, figsize=(15, 4))
mapa(np.minimum(p, o), "acerto", eixos[0], cmap="Greens", vmin=0, vmax=0.05)
mapa(np.clip(o - p, 0, None), "omissão (observado, não simulado)", eixos[1], cmap="Blues", vmin=0, vmax=0.05)
mapa(np.clip(p - o, 0, None), "falso alarme (simulado, não observado)", eixos[2], cmap="Oranges", vmin=0, vmax=0.05)
plt.tight_layout()"""))

cells.append(md("""✏️ **Pergunta 3.** O modelo é melhor que distribuir a mudança por igual? E que o sorteio? Olhando os três mapas: os falsos alarmes estão longe das omissões, ou do lado delas?

## 4. Em mais de uma resolução

Errar uma célula de 5 km pela vizinha conta como erro inteiro. Agrupando as células em blocos de 2 × 2, 4 × 4 e assim por diante, comparamos a mudança **por bloco**: um erro "ao lado" deixa de contar. Pontius et al. (2004) chamam de **resolução nula** aquela a partir da qual o modelo erra menos que a persistência.

A grade do lab01 tem linhas e colunas (`row`, `col`); o bloco de uma célula é a divisão inteira delas pelo tamanho do bloco."""))

cells.append(code("""def erro_por_bloco(previsto, observado, k):
    \"\"\"Soma de |previsto - observado| (km²) depois de somar a mudança em blocos de k × k células.\"\"\"
    bloco = (linhas // k) * 1000 + colunas // k
    p = pd.Series(previsto).groupby(bloco).sum()
    o = pd.Series(observado).groupby(bloco).sum()
    return (p - o).abs().sum() * 25

candidatos = {"modelo (lab01)": ganho_sim, "uniforme": uniforme, "persistência": np.zeros_like(ganho_obs)}
resolucao = pd.DataFrame({nome: {5 * k: erro_por_bloco(v, ganho_obs, k) for k in (1, 2, 4, 8, 16, 32)}
                          for nome, v in candidatos.items()})
resolucao.index.name = "lado do bloco (km)"

ax = resolucao.plot(marker="o", logx=True, figsize=(6.5, 4))
ax.set(ylabel="erro na mudança (km²)", title="Erro em várias resoluções, 2008 a 2014")
ax.set_xticks(resolucao.index, labels=resolucao.index)
resolucao.round(0)"""))

cells.append(md("""O erro da persistência é sempre a mudança inteira (1.625 km²), em qualquer resolução: ela não erra o lugar, erra tudo. O modelo erra mais que ela nas células de 5 km e passa a errar menos a partir dos blocos de 40 km.

✏️ **Pergunta 4.** Qual é a resolução nula do lab01? O que você diria a quem quer usar o modelo para decidir **qual propriedade** fiscalizar? E **qual região** do estado priorizar?

## 5. Calibrar num período, validar no outro

Até aqui, o modelo foi comparado com dados que ajudaram a construí-lo, ao menos em parte:

| Peça | Ajustada com | Usada para validar |
|---|---|---|
| demanda | os totais de 2011 e 2014 | 2011 e 2014 |
| potencial | o **estoque** de desmatado de 2008 | a **mudança** de 2008 a 2014 |

A demanda torna o erro de quantidade quase zero por construção. O potencial tem outro problema: a regressão explica **onde já está** o desmatamento, não **onde ele cresce**. Uma validação honesta separa os dados em dois períodos: **calibra** com 2008 a 2011 e **valida** com 2011 a 2014, que não entrou no ajuste.

Três maneiras de prever a mudança de 2011 a 2014, todas com a área certa:

- **repetir o passado:** a mudança de 2011 a 2014 cai onde caiu a de 2008 a 2011, proporcionalmente;
- **regressão da mudança:** uma regressão (como a do encontro 9) da mudança de 2008 a 2011 sobre as mesmas variáveis, mais o desmatado da própria célula e a média das 8 vizinhas;
- **o lab01:** o mapa simulado de 2014 menos o de 2011.

Antes, a vizinhança: a média das 8 células em volta (vizinhança de Moore, encontro 11), lida na grade."""))

cells.append(code("""def media_vizinhas(valores):
    \"\"\"Média das vizinhas de Moore que existem (as do Acre), célula a célula.\"\"\"
    v = np.zeros(FORMA); existe = np.zeros(FORMA)
    v[linhas, colunas] = valores; existe[linhas, colunas] = 1
    soma, n = np.zeros(FORMA), np.zeros(FORMA)
    for dl in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dl, dc) != (0, 0):
                soma += np.roll(v, (dl, dc), axis=(0, 1))
                n += np.roll(existe, (dl, dc), axis=(0, 1))
    return (soma / np.maximum(n, 1))[linhas, colunas]


def distribuir(peso, total, teto):
    \"\"\"Distribui `total` em proporção ao peso positivo, sem passar do teto (a floresta) de cada célula.\"\"\"
    peso = np.clip(peso, 0, None); saida = np.zeros_like(peso)
    for _ in range(50):
        livre = saida < teto - 1e-12
        falta = total - saida.sum()
        if falta <= 1e-9 or not (peso * livre).any():
            break
        saida = np.minimum(saida + peso * livre / (peso * livre).sum() * falta, teto)
    return saida"""))

cells.append(code("""mudanca_1 = D2011 - D2008          # calibração
mudanca_2 = D2014 - D2011          # validação: não entra em nenhum ajuste abaixo
COLUNAS = ["d", "viz_d"] + VARIAVEIS_D

def explicativas(desmatado):
    return acre[VARIAVEIS_D].astype(float).assign(d=desmatado, viz_d=media_vizinhas(desmatado))[COLUNAS]

mqo_mudanca = spreg.OLS(mudanca_1.reshape(-1, 1), explicativas(D2008).values, name_x=COLUNAS)
print(f"regressão da mudança de 2008 a 2011: R² = {mqo_mudanca.r2:.2f}")
prevista = mqo_mudanca.betas[0, 0] + explicativas(D2011).values @ mqo_mudanca.betas[1:, 0]   # aplicada a 2011

previsoes = {
    "repetir o passado": distribuir(mudanca_1, mudanca_2.sum(), F2011),
    "regressão da mudança": distribuir(prevista, mudanca_2.sum(), F2011),
    "lab01": simulado[2014]["d"] - simulado[2011]["d"],
    "uniforme": distribuir(F2011, mudanca_2.sum(), F2011),
}
pd.DataFrame({nome: merito(v, mudanca_2) for nome, v in previsoes.items()}).T.round(
    {"acerto": 0, "omissão": 0, "falso alarme": 0, "figura de mérito": 3})"""))

cells.append(md("""A regressão da mudança tem R² baixo (a mudança de três anos é um alvo difícil), mas acerta o dobro do lab01, e repetir o passado acerta quase quatro vezes mais. O desmatamento do Acre avança nas frentes onde já estava avançando: a vizinhança e a inércia explicam mais que as variáveis fixas.

Isso não quer dizer que o CLUE contínuo não preste. Quer dizer que **este** potencial, ajustado ao estoque, não serve para prever mudança. O DisSLUCC traz também um potencial com vizinhança, a regressão com defasagem espacial do LuccME (`PotentialSpatialLagRegression`), o mesmo tipo de modelo de defasagem do encontro 9.

✏️ **Pergunta 5.** "Repetir o passado" não usa nenhuma variável explicativa e ganhou de todos. Por que, então, alguém faria um modelo com potencial? Pense num cenário em que o passado **não** se repete: uma rodovia nova, uma área protegida criada em 2012.

## 6. Cenários, sabendo o tamanho do erro

O encontro 12 comparou um cenário de tendência com um de governança. Agora sabemos que o modelo acerta a quantidade (por construção) e erra muito o lugar abaixo de uns 40 km. Que diferenças entre cenários merecem confiança?

Rodamos até 2030 quatro variações, sempre a partir de 2008:

- **tendência:** a cada ano se desmata a mesma fração da floresta, a taxa de 2008 a 2011 (encontro 10);
- **tendência 2011–14:** a mesma regra, com a taxa de 2011 a 2014, um pouco maior;
- **governança:** a tendência com metade do desmatamento de cada ano;
- **outro potencial:** a tendência, com o potencial do modelo de erro espacial do encontro 9 (`spreg.ML_Error`) no lugar do de mínimos quadrados.

As três primeiras mudam a **demanda**; a última, o **potencial**. O ajuste do modelo de erro espacial e as quatro rodadas levam menos de meio minuto."""))

cells.append(code("""def demanda(ano_final, taxa, reducao=0.0, inicio=TENDENCIA.loc[2008]):
    \"\"\"A floresta perde a fração `taxa` por ano; uma política evita a fração `reducao` dessa perda.\"\"\"
    anos = range(2008, ano_final + 1)
    perda = (inicio["f"] - inicio["f"] * (1 - taxa) ** np.arange(len(anos))) * (1 - reducao)
    return pd.DataFrame({"f": inicio["f"] - perda, "d": inicio["d"] + perda, "outros": inicio["outros"]},
                        index=anos)

TAXA_2008_11 = 256 / 137_878
TAXA_2011_14 = (TENDENCIA.loc[2014, "d"] - TENDENCIA.loc[2011, "d"]) / 3 / TENDENCIA.loc[2011, "f"]
print(f"taxas anuais: {TAXA_2008_11:.3%} e {TAXA_2011_14:.3%}")

pesos = libpysal.weights.Queen.from_dataframe(acre, use_index=False)
pesos.transform = "r"                 # como no encontro 9
with contextlib.redirect_stdout(io.StringIO()):
    erro_espacial = spreg.ML_Error(acre[["d"]].astype(float).values, acre[VARIAVEIS_D].astype(float).values,
                                   w=pesos, method="LU", name_x=VARIAVEIS_D)
print(f"modelo de erro espacial: λ = {erro_espacial.lam:.2f}")
POTENCIAL_D_ERRO = como_spec(erro_espacial.betas[:-1], VARIAVEIS_D)    # sem o λ, que é o último

rodadas = {
    "tendência": (demanda(2030, TAXA_2008_11), None),
    "tendência 2011–14": (demanda(2030, TAXA_2011_14), None),
    "governança": (demanda(2030, TAXA_2008_11, reducao=0.5), None),
    "outro potencial": (demanda(2030, TAXA_2008_11), POTENCIAL_D_ERRO),
}
ganho_2030 = {nome: simular(dem, potencial_d=pot)[0][2030]["d"] - D2008 for nome, (dem, pot) in rodadas.items()}"""))

cells.append(md("""Comparamos cada variação com a tendência: quanto muda o total, e quanto muda o **lugar**. Para o lugar, usamos a correlação entre os mapas de ganho, célula a célula e em blocos de 40 km (8 × 8 células), e a soma das diferenças por célula, em módulo."""))

cells.append(code("""def por_bloco(v, k=8):
    return pd.Series(v).groupby((linhas // k) * 1000 + colunas // k).sum()

base = ganho_2030["tendência"]
comparacao = pd.DataFrame({
    nome: {"ganho até 2030 (km²)": g.sum() * 25,
           "diferença no total (km²)": (g - base).sum() * 25,
           "soma das diferenças por célula (km²)": np.abs(g - base).sum() * 25,
           "correlação, células de 5 km": np.corrcoef(g, base)[0, 1],
           "correlação, blocos de 40 km": np.corrcoef(por_bloco(g), por_bloco(base))[0, 1]}
    for nome, g in ganho_2030.items() if nome != "tendência"}).T
comparacao.round(2)"""))

cells.append(code("""fig, eixos = plt.subplots(1, 2, figsize=(11, 4))
mapa(ganho_2030["tendência"], "ganho até 2030: tendência\\n(potencial de mínimos quadrados)", eixos[0],
     cmap="Reds", vmin=0, vmax=0.15)
mapa(ganho_2030["outro potencial"], "ganho até 2030: mesma demanda\\n(potencial do modelo de erro espacial)", eixos[1],
     cmap="Reds", vmin=0, vmax=0.15)
plt.tight_layout()"""))

cells.append(md("""As variações de demanda têm correlação 1 com a tendência: o padrão é o mesmo, com mais ou menos intensidade. Elas só mudam **quanto**: a governança evita cerca de 2.760 km² até 2030, e trocar a taxa de 2008 a 2011 pela de 2011 a 2014 acrescenta cerca de 660 km². Trocar o potencial, com a mesma demanda, quase não muda o total, mas move cerca de 1.660 km² de lugar: mais que o dobro da incerteza da taxa e cerca de 60% da diferença entre os dois cenários. Nos blocos de 40 km a correlação sobe pouco, de 0,91 para 0,94.

✏️ **Pergunta 6.** Um secretário de meio ambiente pergunta: "com a política, **onde** se evita o desmatamento?". O que este modelo permite responder, e o que não permite? Como você apresentaria o resultado sem esconder a incerteza?

## Para casa

1. 🔧 Rode a seção 2 com a tolerância do script original do lab01 (`simular(TENDENCIA, max_difference=5000)`). Que parte do erro aparece agora, e de que tamanho?
2. Faça a análise em várias resoluções da seção 4 para as quatro previsões da seção 5 (mudança de 2011 a 2014). Em que resolução o lab01 passa a ganhar da persistência nesse período? E a regressão da mudança?
3. Tire `viz_d` e `d` da regressão da mudança (seção 5) e calcule de novo a figura de mérito. Quanto do acerto vinha da vizinhança?

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 26 e 30.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Encontro 13.

PONTIUS JR., R. G.; HUFFAKER, D.; DENMAN, K. Useful techniques of validation for spatially explicit land-change models. *Ecological Modelling*, v. 179, n. 4, p. 445–461, 2004. **(a conferir)**

PONTIUS JR., R. G. et al. Comparing the input, output, and validation maps for several models of land change. *The Annals of Regional Science*, v. 42, n. 1, p. 11–37, 2008. DOI: 10.1007/s00168-007-0138-2.

PONTIUS JR., R. G.; MILLONES, M. Death to Kappa: birth of quantity disagreement and allocation disagreement for accuracy assessment. *International Journal of Remote Sensing*, v. 32, n. 15, p. 4407–4429, 2011. **(a conferir)**"""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro13_validacao_cenarios.ipynb")
