"""Gera o notebook do encontro 1: do dado ao processo em quatro passos (vitrine da disciplina)."""
import sys
import nbformat as nbf
from colab import selo

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

QUEIMADAS = ("https://raw.githubusercontent.com/LambdaGeo/geospatial-modeling-python/"
             "893b27046bdfac620eaaad14926fe2c3897d681b/docs/part2/bdqueimadas_ma.csv")
UFS = ("https://raw.githubusercontent.com/lambdageo-edu/book-geoprocessamento-e-sensoriamento-remoto/"
       "f1531f2aaba8c86d1a9a79c1eae9880f029c4648/docs/dados/BR_UF.zip")

cells.append(md("""# Encontro 1 — Do dado ao processo em quatro passos

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro01_vitrine") + """

Este notebook mostra, em pequeno, o que a disciplina inteira vai fazer. O dado são os focos de calor detectados por satélite no Maranhão em dois dias de setembro de 2026, do Banco de Dados de Queimadas do INPE (Setzer, Morelli e Souza, 2019). Em quatro passos:

1. **o dado:** uma tabela em que cada linha tem um lugar;
2. **o padrão:** onde os focos se concentram;
3. **a grade:** os focos contados em células, e o que muda com o tamanho da célula;
4. **o processo:** um modelo de fogo que se espalha, e o limiar em que ele deixa de se apagar sozinho.

Você não precisa entender o código hoje. Rode as células em ordem (Shift+Enter) e leia os resultados.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap"""))

cells.append(md("""## 1. O dado

Cada linha da tabela é um foco de calor: quando foi detectado, em que município e bioma, a latitude e a longitude, e a potência radiativa do fogo (FRP, em megawatts). A localização está nas colunas `Latitude` e `Longitude`."""))

cells.append(code(f"""focos = pd.read_csv("{QUEIMADAS}")
print(len(focos), "focos")
focos.head()"""))

cells.append(md("""Uma tabela com coordenadas vira uma **camada de pontos** quando dizemos ao Python qual coluna é a longitude, qual é a latitude e em que sistema de referência elas estão (o encontro 4 explica o que é isso). Para ter onde desenhar, lemos também o contorno dos estados, do IBGE, e separamos o Maranhão."""))

cells.append(code(f"""pontos = gpd.GeoDataFrame(focos, geometry=gpd.points_from_xy(focos.Longitude, focos.Latitude), crs="EPSG:4674")
estados = gpd.read_file("{UFS}")
maranhao = estados[estados["SIGLA_UF"] == "MA"]

BIOMA = "todos"    # 🔧 experimente "Cerrado" ou "Amazônia"

selecao = pontos if BIOMA == "todos" else pontos[pontos["Bioma"] == BIOMA]
fig, ax = plt.subplots(figsize=(6, 7))
maranhao.plot(ax=ax, color="#f2efe9", edgecolor="#555555")
selecao.plot(ax=ax, markersize=4, color="firebrick", alpha=0.6)
ax.set_title(f"Focos de calor no Maranhão, 5 e 6 set. 2026 ({{BIOMA}}: {{len(selecao)}})")
ax.set_axis_off()"""))

cells.append(md("""✏️ **Pergunta 1.** Em que parte do estado está a maioria dos focos? Isso tem a ver com o bioma?"""))

cells.append(md("""## 2. O padrão

Com mais de mil pontos, muitos ficam uns sobre os outros. Um mapa de **densidade** conta os pontos em hexágonos e pinta cada hexágono pela contagem."""))

cells.append(code("""fig, ax = plt.subplots(figsize=(6, 7))
maranhao.plot(ax=ax, color="#f2efe9", edgecolor="#555555")
hb = ax.hexbin(focos.Longitude, focos.Latitude, gridsize=25, mincnt=1, cmap="YlOrRd")
fig.colorbar(hb, ax=ax, shrink=0.6, label="focos por hexágono")
ax.set_title("Densidade de focos")
ax.set_axis_off()"""))

cells.append(md("""O mapa mostra agrupamentos, como a primeira lei da geografia faria esperar: coisas próximas tendem a ser parecidas (Tobler, 1970). Mas será que eles são reais, ou pontos espalhados ao acaso também formariam manchas parecidas? E um mesmo incêndio, visto por vários satélites, conta uma vez ou várias? Essas perguntas são o tema do **encontro 7**.

✏️ **Pergunta 2.** Por que um município grande tende a ter mais focos, mesmo que o fogo não seja mais frequente nele?"""))

cells.append(md("""## 3. A grade

Para cruzar os focos com outros dados (floresta, estradas, chuva), é comum contá-los numa **grade regular**: o estado dividido em células do mesmo tamanho. O tamanho da célula é uma escolha, e ela muda o mapa."""))

cells.append(code("""CELULA = 0.5    # graus (0,5° ≈ 55 km); 🔧 experimente 0.25 e 1.0

x0, y0, x1, y1 = maranhao.total_bounds
bordas_x = np.arange(x0, x1 + CELULA, CELULA)
bordas_y = np.arange(y0, y1 + CELULA, CELULA)
contagem, _, _ = np.histogram2d(focos.Longitude, focos.Latitude, bins=[bordas_x, bordas_y])
contagem[contagem == 0] = np.nan          # células sem foco ficam em branco

fig, ax = plt.subplots(figsize=(6, 7))
maranhao.plot(ax=ax, color="#f2efe9", edgecolor="#555555")
m = ax.pcolormesh(bordas_x, bordas_y, contagem.T, cmap="YlOrRd", alpha=0.85)
maranhao.boundary.plot(ax=ax, color="#555555", linewidth=0.8)
fig.colorbar(m, ax=ax, shrink=0.6, label="focos por célula")
ax.set_title(f"Focos por célula de {CELULA}°  (máximo: {np.nanmax(contagem):.0f})")
ax.set_axis_off()"""))

cells.append(md("""✏️ **Pergunta 3.** Compare os mapas com células de 0,25°, 0,5° e 1°. A região "mais crítica" continua a mesma? O que acontece com o valor máximo?

Esse efeito tem nome, **problema da unidade de área modificável** (Openshaw, 1984), e aparece sempre que agregamos dados em áreas. A grade volta no **encontro 6**, onde montamos uma com várias variáveis para os modelos."""))

cells.append(md("""## 4. O processo

Os passos 1 a 3 descrevem um **padrão**. Um modelo tenta reproduzir o **processo** que o gera. O mais simples para o fogo é um **autômato celular**, o mesmo que a física usa para estudar a percolação (Stauffer e Aharony, 1992):

- cada célula de uma grade é vazia ou tem vegetação;
- o fogo começa na borda esquerda;
- a cada passo, a vegetação ao lado de uma célula em chamas pega fogo, e a célula em chamas vira cinza.

O único parâmetro é a **densidade** da vegetação: a fração de células que têm o que queimar."""))

cells.append(code("""VAZIO, VEGETACAO, FOGO, CINZA = 0, 1, 2, 3


def queimar(densidade, tamanho=100, semente=1):
    \"\"\"Roda o modelo até o fogo apagar; devolve a grade em quatro momentos.\"\"\"
    rng = np.random.default_rng(semente)
    grade = np.where(rng.random((tamanho, tamanho)) < densidade, VEGETACAO, VAZIO)
    grade[:, 0] = np.where(grade[:, 0] == VEGETACAO, FOGO, VAZIO)
    retratos = [grade.copy()]
    while (grade == FOGO).any():
        em_chamas = grade == FOGO
        vizinho_em_chamas = np.zeros_like(em_chamas)
        vizinho_em_chamas[1:, :] |= em_chamas[:-1, :]
        vizinho_em_chamas[:-1, :] |= em_chamas[1:, :]
        vizinho_em_chamas[:, 1:] |= em_chamas[:, :-1]
        vizinho_em_chamas[:, :-1] |= em_chamas[:, 1:]
        grade[em_chamas] = CINZA
        grade[(grade == VEGETACAO) & vizinho_em_chamas] = FOGO
        retratos.append(grade.copy())
    return retratos


DENSIDADE = 0.60    # 🔧 experimente 0.50, 0.55 e 0.70

retratos = queimar(DENSIDADE)
cores = ListedColormap(["white", "#2e7d32", "#ff6f00", "#424242"])
momentos = np.linspace(0, len(retratos) - 1, 4).astype(int)
fig, eixos = plt.subplots(1, 4, figsize=(13, 3.5))
for ax, t in zip(eixos, momentos):
    ax.imshow(retratos[t], cmap=cores, vmin=0, vmax=3, interpolation="nearest")
    ax.set_title(f"passo {t}")
    ax.set_axis_off()
final = retratos[-1]
queimada = (final == CINZA).sum() / max(((final == VEGETACAO) | (final == CINZA)).sum(), 1)
fig.suptitle(f"densidade {DENSIDADE}: {queimada:.0%} da vegetação queimou em {len(retratos) - 1} passos")"""))

cells.append(md("""Rodando o modelo para várias densidades, aparece o comportamento mais interessante dele:"""))

cells.append(code("""densidades = np.arange(0.40, 0.81, 0.02)
fracao = []
for d in densidades:
    final = queimar(d)[-1]
    fracao.append((final == CINZA).sum() / ((final == VEGETACAO) | (final == CINZA)).sum())

fig, ax = plt.subplots(figsize=(6, 3.5))
ax.plot(densidades, fracao, "o-", color="#ff6f00")
ax.set_xlabel("densidade da vegetação")
ax.set_ylabel("fração da vegetação que queimou")
ax.set_title("Um limiar: abaixo dele o fogo apaga sozinho");"""))

cells.append(md("""✏️ **Pergunta 4.** Em que densidade o comportamento muda? Uma pequena mudança na vegetação perto desse ponto tem efeito pequeno ou grande no fogo?

Esse limiar não está escrito em nenhuma regra do modelo: ele surge da interação entre as células. Numa grade infinita, ele fica em torno de 0,593 (Stauffer e Aharony, 1992); numa grade de 100 × 100 a transição é mais suave e aparece um pouco antes. Os **encontros 10 a 13** constroem modelos assim com o DisSModel, até um modelo de desmatamento sobre dados reais, comparado com o mapa observado.

## O que vem pela frente

| Passo de hoje | Onde a disciplina aprofunda |
| --- | --- |
| 1. o dado: tabelas, coordenadas, mapas | encontros 2 a 5 |
| 2. o padrão: é real ou é acaso? | encontros 7 a 9 |
| 3. a grade: juntar dados numa mesma unidade | encontro 6 |
| 4. o processo: simular e comparar com o observado | encontros 10 a 13 |

## Referências

OPENSHAW, S. *The Modifiable Areal Unit Problem*. Norwich: Geo Books, 1984. (Concepts and Techniques in Modern Geography, 38).

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.

STAUFFER, D.; AHARONY, A. *Introduction to Percolation Theory*. 2. ed. London: Taylor & Francis, 1992.

TOBLER, W. R. A computer movie simulating urban growth in the Detroit region. *Economic Geography*, v. 46, supl., p. 234–240, 1970. DOI: 10.2307/143141."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro01_vitrine.ipynb")
