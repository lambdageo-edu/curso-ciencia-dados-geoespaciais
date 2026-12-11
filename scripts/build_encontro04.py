"""Gera o notebook do encontro 4: dados vetoriais, com a malha municipal 2025 e os focos de calor do MA."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 4 — Dados vetoriais

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro04_vetor") + """

Os focos de calor dos encontros 1 e 3 voltam, agora junto com os limites dos 217 municípios do Maranhão, da Malha Municipal 2025 do IBGE. O notebook segue cinco passos:

1. **geometrias:** ponto, linha e polígono, e como o computador os escreve;
2. **a malha:** ler a camada de municípios e o seu sistema de referência;
3. **área e projeção:** a mesma área calculada em três sistemas diferentes;
4. **junção espacial:** em que município cai cada foco;
5. **contagem × taxa:** dois mapas dos mesmos focos que contam histórias diferentes.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import sys
if "google.colab" in sys.modules:    # no Colab, instala o que falta (menos de 1 minuto)
    %pip install -q "mapclassify==2.11.0"

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely import wkt
from shapely.geometry import LineString, Point, Polygon"""))

cells.append(md("""A célula abaixo baixa os dados conferindo o hash, como no encontro 3. A malha vem primeiro do site do IBGE; se ele não responder, ou devolver um arquivo diferente, vem da cópia idêntica guardada no repositório da disciplina."""))

cells.append(code(celula("MA_Municipios_2025.zip", "bdqueimadas_ma.csv")))

cells.append(md("""## 1. Geometrias

No modelo vetorial, cada objeto tem uma **geometria**: um ponto (uma estação, um foco), uma linha (um rio, uma estrada) ou um polígono (um município, um lago). O padrão *Simple Features*, da OGC, define esses tipos e um jeito de escrevê-los como texto, o **WKT** (*Well-Known Text*). É o mesmo formato que o livro de geoprocessamento usa no Google Earth Engine e que o PostGIS usa no banco de dados."""))

cells.append(code("""estacao = Point(-44.30, -2.53)
rio = LineString([(-44.4, -2.6), (-44.3, -2.55), (-44.2, -2.58)])
lote = Polygon([(0, 0), (4, 0), (4, 3), (0, 3)])

for g in (estacao, rio, lote):
    print(g.geom_type, "|", g.wkt)

print("área do lote:", lote.area, "| perímetro:", lote.length)
print(wkt.loads("POINT (-44.3 -2.53)").equals(estacao))   # do texto de volta à geometria"""))

cells.append(md("""Repare que `lote.area` deu 12 sem dizer em que unidade. A geometria só guarda números; **o que eles significam** (graus? metros?) é dito pelo sistema de referência da camada. É o assunto da seção 3.

## 2. A malha municipal

`gpd.read_file` lê o *shapefile* direto de dentro do zip. O resultado é um `GeoDataFrame`: uma tabela do pandas, com tudo o que vimos nos encontros 2 e 3, mais uma coluna `geometry`."""))

cells.append(code("""municipios = gpd.read_file(baixar_conferido("MA_Municipios_2025.zip"))
print(len(municipios), "municípios")
print("sistema de referência:", municipios.crs)
municipios.drop(columns="geometry").head()"""))

cells.append(code("""municipios.geom_type.value_counts()"""))

cells.append(md("""Quase todos são `Polygon`; os 15 `MultiPolygon` são municípios com mais de uma parte, todos no litoral, com ilhas (São Luís, Alcântara, Cururupu...).

✏️ **Pergunta 1.** `CD_MUN` é texto ou número? Para juntar com as tabelas do PIB do encontro 2, que guardam o código como número, o que você precisa fazer?"""))

cells.append(code("""fig, ax = plt.subplots(figsize=(6, 7))
municipios.plot(ax=ax, color="#f2efe9", edgecolor="#777777", linewidth=0.4)
municipios[municipios.geom_type == "MultiPolygon"].plot(ax=ax, color="steelblue")
ax.set_title("Municípios do Maranhão (azul: mais de uma parte)")
ax.set_axis_off()"""))

cells.append(md("""## 3. Área e projeção

A malha está em SIRGAS 2000 **geográfico** (EPSG:4674): as coordenadas são longitude e latitude, em graus. Para medir área é preciso passar a um sistema **projetado**, em metros. Mas toda projeção distorce alguma coisa. Vamos calcular a área de cada município de três formas e comparar com a coluna `AREA_KM2`, a área oficial do IBGE:

- **UTM, fuso 23S** (EPSG:31983): projeção **conforme**, que preserva as formas; é a mais usada em mapeamento de detalhe;
- **Albers equivalente do Brasil**: projeção **equivalente**, que preserva as áreas. Os parâmetros abaixo são os que o IBGE e o Brazil Data Cube usam para o país inteiro;
- **Web Mercator** (EPSG:3857): a projeção dos mapas da web, conforme e feita para navegação, não para medir."""))

cells.append(code("""ALBERS_BR = ("+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
             "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs")

SISTEMAS = {"UTM 23S": "EPSG:31983", "Albers": ALBERS_BR, "Web Mercator": "EPSG:3857"}

areas = municipios[["NM_MUN", "AREA_KM2"]].copy()
for nome, crs in SISTEMAS.items():
    areas[nome] = municipios.to_crs(crs).area / 1e6          # m² → km²

erro = areas[list(SISTEMAS)].sub(areas["AREA_KM2"], axis=0).div(areas["AREA_KM2"], axis=0) * 100
erro.describe().loc[["mean", "min", "max"]].round(3)"""))

cells.append(md("""A tabela mostra o erro relativo, em %, de cada cálculo em relação à área oficial. O Albers coincide com o IBGE porque é com ele que o IBGE calcula. A UTM erra pouco, mas erra, e o erro cresce com a distância ao meridiano central do fuso (45° O). O fuso 23 vai de 48° O a 42° O, e o Maranhão passa um pouco dos dois lados: o extremo oeste já fica no fuso 22. O Web Mercator infla as áreas, e infla mais quanto mais longe do equador.

E se ninguém projetar? O geopandas calcula assim mesmo, e avisa:"""))

cells.append(code("""municipios.area.head(3)     # em graus quadrados: um número sem sentido físico"""))

cells.append(md("""🔧 Troque `"EPSG:31983"` por `"EPSG:31982"` (fuso 22S) ou `"EPSG:31984"` (fuso 24S) e rode a célula das áreas de novo. O que acontece com o erro da UTM?

✏️ **Pergunta 2.** O Web Mercator erra em que direção, e por quê? Olhe o mínimo e o máximo do erro e lembre que o Maranhão vai de cerca de 1° S a 10° S.

**Regra prática:** guarde e desenhe em geográfico; meça área em projeção equivalente, e distância numa projeção local, como a UTM do fuso certo.

## 4. Junção espacial

O INPE já diz em que município está cada foco (coluna `Municipio`). Vamos fazer a conta nós mesmos, pela geometria: uma **junção espacial** (`sjoin`) casa cada ponto com o polígono que o contém. Não há chave em comum: o critério é a posição."""))

cells.append(code("""focos = pd.read_csv(baixar_conferido("bdqueimadas_ma.csv"))
pontos = gpd.GeoDataFrame(focos, geometry=gpd.points_from_xy(focos.Longitude, focos.Latitude),
                          crs="EPSG:4674")     # mesmo sistema da malha: confira sempre antes de juntar

casados = gpd.sjoin(pontos, municipios[["CD_MUN", "NM_MUN", "geometry"]],
                    how="left", predicate="within")
print(len(pontos), "focos;", len(casados), "linhas depois da junção")
print(casados["CD_MUN"].isna().sum(), "focos fora de qualquer município")"""))

cells.append(md("""Duas conferências, como no encontro 3: o número de linhas não pode crescer (um ponto em dois municípios ao mesmo tempo indicaria polígonos sobrepostos) e os focos sem par precisam de explicação. Agora comparamos o município da junção com o que o INPE atribuiu:"""))

cells.append(code("""def normalizar(nome):
    return str(nome).strip().upper()


casados["mesmo"] = casados["NM_MUN"].map(normalizar) == casados["Municipio"].map(normalizar)
print((~casados["mesmo"]).sum(), "focos em que a junção e o INPE discordam")
casados.loc[~casados["mesmo"], ["Municipio", "NM_MUN", "Latitude", "Longitude"]].head(10)"""))

cells.append(md("""✏️ **Pergunta 3.** Por que os dois podem discordar? Pense em que malha o INPE usa, em focos perto da divisa e no tamanho do pixel do sensor, que tem centenas de metros a quilômetros.

**Decisão de hoje:** usamos o município da junção espacial com a Malha 2025, porque é a malha que vamos usar no resto da disciplina, e dizemos isso.

## 5. Contagem × taxa

Contamos os focos por município. Municípios sem nenhum foco ficam com zero, não com ausente (o mesmo `fillna(0)` do encontro 3)."""))

cells.append(code("""contagem = casados.groupby("CD_MUN").size().rename("focos")
mapa = municipios.merge(contagem, on="CD_MUN", how="left")
mapa["focos"] = mapa["focos"].fillna(0).astype(int)
mapa["por_mil_km2"] = mapa["focos"] / mapa["AREA_KM2"] * 1000     # área oficial, em Albers

print(mapa["focos"].sum(), "focos em", (mapa["focos"] > 0).sum(), "municípios")
mapa.nlargest(5, "focos")[["NM_MUN", "focos", "AREA_KM2", "por_mil_km2"]].round(1)"""))

cells.append(code("""mapa.nlargest(5, "por_mil_km2")[["NM_MUN", "focos", "AREA_KM2", "por_mil_km2"]].round(1)"""))

cells.append(md("""As duas listas são diferentes. A contagem favorece os municípios grandes: mais área, mais lugar para o fogo. A **taxa** (focos por mil km²) divide pela área e responde a outra pergunta: onde o fogo é mais **denso**. Lado a lado:"""))

cells.append(code("""ESQUEMA = "quantiles"    # 🔧 experimente "equalinterval" ou "naturalbreaks"
K = 5                   # 🔧 número de classes

com_foco = mapa[mapa["focos"] > 0]
print((mapa["focos"] == 0).sum(), "municípios sem foco ficam em cinza, fora das classes")

fig, eixos = plt.subplots(1, 2, figsize=(12, 7))
for ax, coluna, titulo in zip(eixos, ["focos", "por_mil_km2"],
                              ["contagem de focos", "focos por mil km²"]):
    mapa.plot(ax=ax, color="#e8e8e8", edgecolor="#999999", linewidth=0.3)
    com_foco.plot(column=coluna, ax=ax, scheme=ESQUEMA, k=K, cmap="YlOrRd",
                  edgecolor="#999999", linewidth=0.3, legend=True,
                  legend_kwds={"loc": "lower left", "fontsize": 7, "title": titulo, "fmt": "{:.0f}"})
    ax.set_title(f"{titulo} ({ESQUEMA}, {K} classes)")
    ax.set_axis_off()"""))

cells.append(md("""Um **mapa coroplético** pinta cada polígono pela classe do seu valor. Três escolhas mudam o que o leitor vê:

- **o que é mapeado:** uma contagem num mapa coroplético engana, porque o olho lê a cor como intensidade e a área grande como importante ao mesmo tempo. Mapeie taxas, proporções ou densidades; contagens ficam melhor como símbolos proporcionais;
- **os zeros:** 97 dos 217 municípios não tiveram nenhum foco nesses dois dias. Se entrassem nas classes, os quantis não conseguiriam separar 5 grupos (vários limites seriam zero). Por isso ficam numa cor própria, cinza, e dizemos isso na legenda ou no texto;
- **as classes:** quantis põem o mesmo número de municípios em cada cor; intervalos iguais dividem a faixa de valores em partes iguais; quebras naturais (Jenks) procuram os saltos da distribuição. Com dados assimétricos, como estes, os intervalos iguais deixam quase tudo na primeira cor;
- **a paleta:** valores que vão de pouco a muito pedem uma paleta **sequencial**, de uma só cor que escurece.

✏️ **Pergunta 4.** Com `"equalinterval"`, quantos municípios ficam na classe mais clara? Que esquema você usaria num relatório, e por quê?

## 6. Agregar: de municípios a regiões

`dissolve` é o `groupby` das geometrias: junta os polígonos de cada grupo num só. A malha traz as 5 regiões geográficas intermediárias do IBGE (`NM_RGINT`); somamos focos e áreas por região e recalculamos a taxa."""))

cells.append(code("""regioes = mapa.dissolve(by="NM_RGINT", aggfunc={"focos": "sum", "AREA_KM2": "sum"})
regioes["por_mil_km2"] = regioes["focos"] / regioes["AREA_KM2"] * 1000

ax = regioes.plot(column="por_mil_km2", cmap="YlOrRd", edgecolor="black", legend=True,
                  figsize=(6, 7), legend_kwds={"label": "focos por mil km²", "shrink": 0.6})
ax.set_title("Focos por mil km², por região intermediária")
ax.set_axis_off()
regioes[["focos", "AREA_KM2", "por_mil_km2"]].round(1)"""))

cells.append(md("""Repare que a taxa da região **não é a média** das taxas dos municípios: é o total de focos dividido pela área total. Municípios grandes pesam mais.

✏️ **Pergunta 5.** A região com mais focos por mil km² é a mesma em que estava a maioria dos municípios da lista de maiores taxas? Mudar a unidade de agregação (município, região) muda a conclusão? Esse efeito tem nome, *problema da unidade de área modificável*, e volta no encontro 6.

## Para casa

1. Refaça a seção 5 só com os focos do grupo "outros minutos" do encontro 3. O mapa de taxa muda?
2. Use `buffer` e `gpd.overlay` (Costa, 2026a, cap. 7) para achar que parte de cada município fica a menos de 50 km de São Luís. Em que sistema de referência o *buffer* deve ser calculado, e por quê?
3. Escolha um esquema de classes e escreva duas frases justificando a escolha para um leitor que não conhece o dado.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 6, 7 e 15.

COSTA, S. S. *Introdução ao Geoprocessamento e Sensoriamento Remoto*. São Luís: LambdaGeo/UFMA, 2026b. Caps. 1, 4, 5 e 7.

IBGE. *Malha Municipal 2025*. Rio de Janeiro: IBGE, 2025.

OPENSHAW, S. *The Modifiable Areal Unit Problem*. Norwich: Geo Books, 1984. (Concepts and Techniques in Modern Geography, 38).

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro04_vetor.ipynb")
