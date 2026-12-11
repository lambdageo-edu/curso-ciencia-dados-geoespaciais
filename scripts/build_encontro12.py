"""Gera o notebook do encontro 12: mudança de uso da terra no Acre (lab01 do LuccME) com o DisSLUCC, alocação contínua."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 12 — Mudança de uso da terra

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro12_mudanca_uso_terra") + """

Este encontro junta três peças que o curso já construiu. O encontro 10 deu um modelo para **quanto** a floresta do Acre perde por ano; o encontro 9 deu uma regressão que diz **onde** o desmatamento é mais provável; o encontro 11 mostrou como uma regra roda célula a célula sobre uma grade. Um **modelo de mudança de uso da terra** (em inglês, LUCC) combina as três:

| Peça | Pergunta | No lab01 |
|---|---|---|
| **demanda** | quanto muda, em cada ano? | uma tabela de área por classe |
| **potencial** | onde a mudança é mais provável? | a regressão do encontro 9 |
| **alocação** | onde a mudança de fato acontece? | o algoritmo do CLUE, contínuo |

Usamos o **lab01** do LuccME, o mesmo Acre de células de 5 km do encontro 9, rodado com o DisSLUCC, a versão em Python do LuccME. Hoje:

1. os dados;
2. a demanda;
3. o potencial, a partir da regressão;
4. a alocação, e a tolerância que decide se a demanda é atendida;
5. o desmatamento ano a ano;
6. dois cenários até 2030.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("""## 0. Preparação

No Colab, a primeira célula instala o DisSModel, o DisSLUCC e as bibliotecas de regressão espacial (cerca de 1 minuto)."""))

cells.append(code("""import sys
if "google.colab" in sys.modules:
    %pip install -q "dissmodel==0.7.0" "disslucc==0.6.0" "libpysal==4.15.1" "spreg==1.9.2"

import contextlib
import hashlib
import io
import time
import urllib.request
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import spreg
from dissmodel.core import Environment, Model
from dissmodel.geo.raster.backend import RasterBackend
from disslucc import (AllocationClueLike, AllocationSpec, DemandPreComputedValues,
                      PotentialLinearRegression, RegressionSpec)

warnings.filterwarnings("ignore", module="spreg")"""))

cells.append(code(celula("csAC.shp", "csAC.dbf", "csAC.shx", "csAC.prj")))

# ---------------------------------------------------------------- 1. dados
cells.append(md("""## 1. Os dados

Cada célula do lab01 tem 5 km × 5 km (25 km²) e guarda a **fração** de cada classe de uso em 2008 (floresta `f`, desmatado `d`, outros usos `outros`, que somam 1), as variáveis explicativas do encontro 9 e os mapas observados de 2011 e 2014 (`f2011`, `d2011`, `f2014`, `d2014`). Hoje o modelo parte de 2008; os mapas observados ficam para o encontro 13."""))

cells.append(code("""for extensao in ("shx", "dbf", "prj", "shp"):     # o shapefile precisa dos quatro arquivos
    baixar_conferido(f"csAC.{extensao}")
acre = gpd.read_file(Path("dados") / "csAC.shp")
print(len(acre), "células;", acre.crs.name)

area = (acre[["f", "d", "outros", "d2011", "d2014"]].sum() * 25).round(0)
print("área em km²:"); print(area.to_string())"""))

cells.append(code("""def mapa(valores, titulo, ax, **kw):
    acre.assign(v=valores).plot(column="v", ax=ax, legend=True, legend_kwds={"shrink": 0.7}, **kw)
    ax.set_title(titulo, fontsize=10)
    ax.set_axis_off()

fig, eixos = plt.subplots(1, 3, figsize=(15, 4))
mapa(acre["d"], "desmatado em 2008 (fração)", eixos[0], cmap="YlOrBr", vmin=0, vmax=1)
mapa(acre["rodovias"] / 1000, "distância a rodovias (km)", eixos[1], cmap="viridis_r")
mapa(acre["assentamen"], "assentamentos (fração)", eixos[2], cmap="Purples")
plt.tight_layout()"""))

# ---------------------------------------------------------------- 2. demanda
cells.append(md("""## 2. Quanto: a demanda

A demanda do lab01 é uma tabela com a área de cada classe em cada ano. Ela não sabe nada do espaço: só diz o total. Os valores de 2008, 2011 e 2014 são as áreas dos mapas observados (compare com a tabela acima), e os anos do meio estão numa reta entre eles."""))

cells.append(code("""USOS = ["f", "d", "outros"]
TENDENCIA = pd.DataFrame([
    [137878.1691, 19982.62882, 6489.202049], [137622.2199, 20238.57805, 6489.202049],
    [137366.2707, 20494.52729, 6489.202049], [137110.3214, 20750.47652, 6489.202049],
    [136824.6853, 21036.11265, 6489.202049], [136539.0492, 21321.74879, 6489.202049],
    [136253.4130, 21607.38493, 6489.202049]], index=range(2008, 2015), columns=USOS)
TENDENCIA.assign(**{"desmatado no ano": TENDENCIA["d"].diff()}).round(1)"""))

cells.append(md("""Cerca de 256 km² desmatados por ano até 2011 e 286 km² a partir daí. A floresta perde exatamente o que o desmatado ganha, e `outros` não muda.

A tabela só vai até 2014. Para ir além, a demanda precisa de uma hipótese, e o encontro 10 tem uma: a cada ano se desmata a mesma fração da floresta que resta, 256/137.878 ≈ 0,19%. A função abaixo escreve a tabela com essa hipótese, de 2008 até o ano que se pedir:"""))

cells.append(code("""def demanda_do_encontro10(ano_final, taxa=256 / 137_878, inicio=TENDENCIA.loc[2008]):
    \"\"\"Floresta perde a fração `taxa` por ano (modelo do encontro 10); o desmatado ganha o que ela perde.\"\"\"
    anos = range(2008, ano_final + 1)
    floresta = inicio["f"] * (1 - taxa) ** np.arange(len(anos))
    return pd.DataFrame({"f": floresta, "d": inicio["d"] + (inicio["f"] - floresta),
                         "outros": inicio["outros"]}, index=anos)

TENDENCIA_2030 = demanda_do_encontro10(2030)
TENDENCIA_2030.loc[[2008, 2014, 2020, 2030]].round(0)"""))

# ---------------------------------------------------------------- 3. potencial
cells.append(md("""## 3. Onde: o potencial

O potencial de cada classe numa célula vem de uma regressão linear sobre as variáveis explicativas. A do desmatado é a do encontro 9; a da floresta usa outras variáveis (terras indígenas e unidades de conservação de proteção integral entram, rodovias não). Ajustamos as duas sobre o mapa de 2008:"""))

cells.append(code("""VARIAVEIS_D = ["rodovias", "assentamen", "uc_us", "dist_riobr", "fertilidad"]
VARIAVEIS_F = ["assentamen", "uc_us", "uc_pi", "ti", "dist_riobr", "fertilidad"]

def regressao(classe, variaveis):
    return spreg.OLS(acre[[classe]].astype(float).values, acre[variaveis].astype(float).values,
                     name_y=classe, name_x=variaveis)

mqo_d, mqo_f = regressao("d", VARIAVEIS_D), regressao("f", VARIAVEIS_F)
print(f"R²: desmatado {mqo_d.r2:.2f}, floresta {mqo_f.r2:.2f}")

SCRIPT_D = {"CONSTANT": 0.267, "rodovias": -0.0000009922, "assentamen": 0.2294, "uc_us": -0.09867,
            "dist_riobr": -0.0000003216, "fertilidad": 0.1281}     # coeficientes do script do lab01
pd.DataFrame({"ajustado agora": mqo_d.betas.ravel(), "no script do lab01": SCRIPT_D.values()},
             index=SCRIPT_D.keys())"""))

cells.append(md("""Os coeficientes batem com os do script até a quarta casa: os autores do lab01 fizeram esta mesma regressão. Passamos os ajustes para o formato do DisSLUCC (`RegressionSpec`). A classe `outros` tem potencial zero, porque não muda."""))

cells.append(code("""def como_spec(mqo, variaveis):
    b = mqo.betas.ravel()
    return RegressionSpec(const=float(b[0]), betas={v: float(x) for v, x in zip(variaveis, b[1:])})

POTENCIAL_D = como_spec(mqo_d, VARIAVEIS_D)
POTENCIAL_F = como_spec(mqo_f, VARIAVEIS_F)
POTENCIAL_OUTROS = RegressionSpec(const=0.0)
POTENCIAL_D"""))

cells.append(md("""O encontro 9 mostrou que os resíduos desta regressão têm forte autocorrelação espacial (I de Moran de 0,70), e que o modelo de erro espacial muda bastante a confiança nos coeficientes. Para a alocação, o potencial serve para **ordenar** as células: o que importa é se ele põe na frente as células certas. O encontro 13 confere isso com o mapa observado.

## 4. Como: a alocação contínua

A alocação do CLUE, usada no lab01, distribui a demanda de um ano pelas células. O potencial que ela usa é a regressão **menos a fração que a célula já tem**: uma célula com potencial 0,6 que já está 60% desmatada não tem espaço para crescer. A cada ano, ela repete um laço (Costa, 2026a, cap. 26):

1. cada célula muda uma fração igual a potencial × **elasticidade** (começa em 0,1), só onde o potencial aponta na direção da demanda;
2. soma a área mudada e compara com a demanda;
3. se a diferença for maior que a **tolerância**, corrige a elasticidade (para mais, se faltou área; para menos, se sobrou) e volta ao passo 1.

O laço, reduzido a 20 células e uma classe:"""))

cells.append(code("""potencial = np.array([4, 3, 2, 1, .5, .3, .2, .1, .05, 0, -.1, -.2, -.3, -.4, -.5, -.6, -.7, -.8, -.9, -1.0])
demanda, tolerancia = 5.0, 0.05     # área pedida e tolerância, em células
elasticidade = 0.1

for iteracao in range(40):
    fracao = np.where(potencial > 0, np.clip(potencial * elasticidade, 0, 1), 0)
    print(f"iteração {iteracao}: elasticidade {elasticidade:.3f}, área alocada {fracao.sum():.2f}")
    if abs(fracao.sum() - demanda) <= tolerancia:
        break
    elasticidade *= demanda / fracao.sum()     # faltou área: mais elástico; sobrou: menos

fig, ax = plt.subplots(figsize=(6.5, 2.8))
ax.bar(range(20), potencial, color="lightgrey", label="potencial")
ax.bar(range(20), fracao, width=0.5, color="#c62828", label="fração alocada")
ax.set_xlabel("célula"); ax.legend();"""))

cells.append(md("""As células de maior potencial recebem mais, e as quatro primeiras chegam ao limite de 1. As de potencial negativo não recebem nada.

A função `simular` monta o lab01 inteiro: põe as colunas da tabela numa grade (`RasterBackend`, encontro 11), cria a demanda, o potencial e a alocação (`AllocationClueLike`) e roda um passo por ano da tabela de demanda, guardando o mapa de cada ano. Você só vai usá-la; repare nos parâmetros que vamos variar: a **demanda**, a **tolerância** (`max_difference`, em km²) e o potencial do desmatado."""))

cells.append(code("""linhas, colunas = acre["row"].astype(int).values, acre["col"].astype(int).values
FORMA = (linhas.max() + 1, colunas.max() + 1)
VARIAVEIS = sorted(set(VARIAVEIS_D + VARIAVEIS_F))


def simular(demanda, max_difference, potencial_d=None):
    \"\"\"Roda o lab01; devolve (mapa de cada ano, iterações da alocação em cada ano).\"\"\"
    grade = RasterBackend(shape=FORMA)
    mascara = np.zeros(FORMA, dtype=np.float32); mascara[linhas, colunas] = 1
    grade.set("mask", mascara)                         # só as células do Acre participam
    for c in USOS + VARIAVEIS:
        a = np.zeros(FORMA, dtype=np.float32); a[linhas, colunas] = acre[c].astype(float).values
        grade.set(c, a)

    env = Environment(end_time=len(demanda) - 1)       # um passo por ano da tabela
    dem = DemandPreComputedValues(annual_demand=demanda[USOS].values.tolist(), land_use_types=USOS)
    pot = PotentialLinearRegression(backend=grade, demand=dem, land_use_types=USOS, land_use_no_data="outros",
                                    potential_data=[[POTENCIAL_F, potencial_d or POTENCIAL_D, POTENCIAL_OUTROS]])
    alo = AllocationClueLike(
        backend=grade, demand=dem, potential=pot, land_use_types=USOS,
        static={"f": -1, "d": -1, "outros": 1}, complementar_lu="f", cell_area=25.0,
        allocation_data=[AllocationSpec(static=s, min_value=0, max_value=1, min_change=0, max_change=1)
                         for s in (-1, -1, 1)],                # f e d seguem a demanda; outros fica fixo
        max_difference=max_difference, cell_correction=False)

    mapas = []
    class Fotografo(Model):                            # guarda o mapa ao fim de cada ano
        def execute(self):
            mapas.append({c: np.asarray(grade.get(c), dtype=np.float64)[linhas, colunas].copy()
                          for c in ["f", "d", "d_pot"]})
    Fotografo()
    with contextlib.redirect_stdout(io.StringIO()):
        env.run()
    return dict(zip(demanda.index, mapas)), list(alo.iterations_per_step)


def area_desmatada(mapas):
    return pd.Series({ano: (m["d"] * 25).sum() for ano, m in mapas.items()})"""))

cells.append(md("""Rodamos com a tolerância do script do lab01, 5.000 km², e conferimos se a área desmatada do mapa simulado é a que a demanda pede:"""))

cells.append(code("""lab01, iteracoes = simular(TENDENCIA, max_difference=5000)
print("iterações da alocação por ano:", iteracoes)
pd.DataFrame({"demanda (km²)": TENDENCIA["d"], "simulado (km²)": area_desmatada(lab01)}).assign(
    excesso=lambda t: t["simulado (km²)"] - t["demanda (km²)"]).round(0)"""))

cells.append(md("""Com 5.000 km² de tolerância, o laço aceita a primeira tentativa todo ano (0 iterações), e em 2014 o modelo desmata quase 3.000 km² a mais do que a demanda pede, mais do que a própria mudança pedida em seis anos (cerca de 1.600 km²).

✏️ **Pergunta 1.** O lab01 é um exemplo publicado, e o LuccME dá o mesmo resultado que o DisSLUCC com esses parâmetros. Isso torna o resultado certo? O que a tolerância deveria ter, comparada com a mudança anual?

Daqui em diante usamos 200 km², menos que a mudança de um ano, o que obriga o laço a iterar até chegar perto da demanda (cerca de um segundo):"""))

cells.append(code("""TOLERANCIA = 200    # km²; 🔧 experimente 1000 ou 50
inicio = time.perf_counter()
tendencia, iteracoes = simular(TENDENCIA, max_difference=TOLERANCIA)
print(f"rodou em {time.perf_counter() - inicio:.1f} s; iterações por ano: {iteracoes}")
pd.DataFrame({"demanda (km²)": TENDENCIA["d"], "simulado (km²)": area_desmatada(tendencia)}).round(0)"""))

cells.append(code("""fig, eixos = plt.subplots(1, 2, figsize=(11, 4))
mapa(tendencia[2009]["d_pot"], "potencial do desmatado em 2009\\n(regressão menos a fração atual)", eixos[0],
     cmap="RdBu_r", vmin=-0.6, vmax=0.6)
mapa(tendencia[2014]["d"] - tendencia[2008]["d"], "ganho de desmatado, 2008 a 2014 (fração)", eixos[1],
     cmap="Reds", vmin=0)
plt.tight_layout()"""))

cells.append(md("""O potencial é negativo (azul) ao longo das estradas, onde já está quase tudo desmatado: ali não há espaço para crescer. O ganho se concentra em poucas manchas de potencial alto, mas um pouco de desmatamento aparece em quase todas as células: a alocação contínua muda frações, e espalha frações pequenas por onde o potencial é positivo.

✏️ **Pergunta 2.** Compare o mapa do ganho com o de assentamentos da seção 1. Que variável do potencial explica o que você vê?

O DisSLUCC tem também a alocação **discreta** (o CLUE-S, de Verburg et al., 2002), para dados em que cada célula é de uma classe só, como um mapa do MapBiomas: em vez de mudar frações, ela troca a classe da célula inteira, e o potencial costuma ser uma regressão logística. Ela fica para o curso de Modelagem Dinâmica Espacial (Costa, 2026c, encontro 11).

## 5. Ano a ano

O modelo guarda o mapa de cada ano. Lado a lado, com a mesma escala de cores, o ganho de desmatado em cada ano:"""))

cells.append(code("""anos = list(range(2009, 2015))
fig, eixos = plt.subplots(1, len(anos), figsize=(3 * len(anos), 3.2))
for ax, ano in zip(eixos, anos):
    acre.assign(v=tendencia[ano]["d"] - tendencia[ano - 1]["d"]).plot(column="v", cmap="Reds", vmin=0, vmax=0.015, ax=ax)
    ax.set_title(f"{ano}: {area_desmatada(tendencia)[ano] - area_desmatada(tendencia)[ano - 1]:.0f} km²", fontsize=10)
    ax.set_axis_off()
fig.suptitle("ganho de desmatado em cada ano (fração da célula; escala de 0 a 0,015)", y=1.02)
plt.tight_layout()"""))

cells.append(md("""✏️ **Pergunta 3.** O padrão muda de um ano para outro, ou é o mesmo mapa com mais ou menos intensidade? Por que, olhando como o potencial é calculado?

## 6. Dois cenários até 2030

Um **cenário** é uma história plausível sobre o futuro, escrita de um jeito que o modelo entende. Aqui, os dois cenários mudam só a demanda:

- **tendência:** a demanda do encontro 10 até 2030, a mesma fração da floresta desmatada a cada ano;
- **governança:** uma política reduz à metade o desmatamento de cada ano.

O potencial, a alocação e os dados são os mesmos. As duas rodadas levam uns 10 segundos."""))

cells.append(code("""REDUCAO = 0.5    # 🔧 fração do desmatamento anual que a política evita

ganho = (TENDENCIA_2030["d"] - TENDENCIA_2030["d"].iloc[0]) * (1 - REDUCAO)
GOVERNANCA_2030 = TENDENCIA_2030.assign(d=TENDENCIA_2030["d"].iloc[0] + ganho,
                                        f=TENDENCIA_2030["f"].iloc[0] - ganho)

cenarios = {"tendência": simular(TENDENCIA_2030, TOLERANCIA)[0],
            "governança": simular(GOVERNANCA_2030, TOLERANCIA)[0]}

fig, ax = plt.subplots(figsize=(6.5, 4))
for (nome, mapas), demanda, cor in zip(cenarios.items(), (TENDENCIA_2030, GOVERNANCA_2030), ("#c62828", "#2e7d32")):
    ax.plot(area_desmatada(mapas), "o-", color=cor, markersize=3, label=f"{nome}: simulado")
    ax.plot(demanda["d"], "--", color=cor, alpha=0.6, label=f"{nome}: demanda")
ax.set(xlabel="ano", ylabel="área desmatada (km²)", title="Desmatamento no Acre, dois cenários")
ax.legend();"""))

cells.append(md("""As curvas mostram **quanto**. Para saber **onde** os cenários diferem, comparamos os mapas de 2030:"""))

cells.append(code("""evitado = cenarios["tendência"][2030]["d"] - cenarios["governança"][2030]["d"]
print(f"desmatamento evitado em 2030: {(evitado * 25).sum():,.0f} km²")
print(f"células com mais de 1 ponto percentual de diferença: {(np.abs(evitado) > 0.01).sum()} de {len(acre)}")

fig, eixos = plt.subplots(1, 2, figsize=(11, 4))
mapa(cenarios["tendência"][2030]["d"] - acre["d"], "ganho de desmatado até 2030: tendência", eixos[0],
     cmap="Reds", vmin=0)
mapa(evitado, "desmatamento evitado pela governança (2030)", eixos[1], cmap="Greens", vmin=0)
plt.tight_layout()"""))

cells.append(md("""✏️ **Pergunta 4.** O desmatamento evitado está espalhado pelo estado ou concentrado? Por que ele aparece justamente ali? Uma política real (fiscalização, crédito, áreas protegidas) mudaria só a demanda, ou também o potencial?

## Para casa

1. 🔧 Dobre o coeficiente de `rodovias` no potencial do desmatado e rode o cenário de tendência até 2014. A área desmatada em 2014 muda? E o mapa? Use o resultado para explicar a frase "a demanda decide quanto, o potencial decide onde". O esqueleto:

    ```python
    dobrado = RegressionSpec(const=POTENCIAL_D.const, betas={**POTENCIAL_D.betas, "rodovias": 2 * POTENCIAL_D.betas["rodovias"]})
    outro, _ = simular(TENDENCIA, TOLERANCIA, potencial_d=dobrado)
    ```

2. Use como potencial do desmatado os coeficientes do modelo de erro espacial do encontro 9 (`spreg.ML_Error`, sem o λ). Em quantas células o ganho de 2008 a 2014 muda mais de 1 ponto percentual?
3. Faça um cenário intermediário (`REDUCAO = 0.25`) e acrescente a curva ao gráfico dos cenários.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 26 e 31.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Encontros 9 e 11.

VERBURG, P. H.; SOEPBOER, W.; VELDKAMP, A.; LIMPIADA, R.; ESPALDON, V.; MASTURA, S. S. A. Modeling the spatial dynamics of regional land use: the CLUE-S model. *Environmental Management*, v. 30, n. 3, p. 391–405, 2002. DOI: 10.1007/s00267-002-2630-x.

AGUIAR, A. P. D.; CARNEIRO, T.; ANDRADE, P.; ASSIS, T. LuccME-TerraME: an open-source framework for spatially explicit land use change modelling. *GLP News*, v. 8, p. 21–23, 2012."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro12_mudanca_uso_terra.ipynb")
