"""Gera o notebook do encontro 8: vizinhança e autocorrelação, com a participação da agropecuária nos municípios do MA."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 8 — Vizinhança e autocorrelação

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro08_autocorrelacao") + """

No encontro 7 a pergunta era se **pontos** se agrupam. Hoje a pergunta é a mesma para um valor já agregado por município: municípios vizinhos se parecem mais do que o acaso explicaria? A variável é a participação da agropecuária no valor adicionado em 2021, a mesma dos encontros 2 e 3. Quatro passos:

1. **vizinhança:** quem é vizinho de quem, em quatro definições;
2. **defasagem espacial:** a média dos vizinhos;
3. **I de Moran:** um número para a autocorrelação do estado inteiro, e o seu teste;
4. **LISA:** onde estão os agrupamentos, e quantos deles o acaso também produziria.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import sys
if "google.colab" in sys.modules:    # no Colab, instala o que falta (menos de 1 minuto)
    %pip install -q "libpysal==4.15.1" "esda==2.10.0"

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from libpysal.weights import KNN, DistanceBand, Queen, Rook, lag_spatial
from esda.moran import Moran, Moran_Local

SEMENTE = 8"""))

cells.append(code(celula("MA_Municipios_2025.zip", "pib_municipios_ma.csv")))

cells.append(md("""Juntamos a malha com o PIB de 2021 pelo **código do IBGE**, e não pelo nome (encontro 3). O código vem como texto na malha e como número na tabela, então convertemos antes de juntar, e conferimos que os 217 casaram."""))

cells.append(code("""municipios = gpd.read_file(baixar_conferido("MA_Municipios_2025.zip"))
municipios["CD_MUN"] = municipios["CD_MUN"].astype(int)

pib = pd.read_csv(baixar_conferido("pib_municipios_ma.csv"))
p21 = pib[pib["ano"] == 2021].assign(agro=lambda t: t["va_agropecuaria"] / t["va"])

ma = municipios.merge(p21[["id_municipio", "agro"]], left_on="CD_MUN", right_on="id_municipio",
                      how="left", validate="one_to_one")
print(ma["agro"].isna().sum(), "municípios sem par")

ax = ma.plot(column="agro", cmap="YlGn", legend=True, figsize=(6, 7),
             edgecolor="#999999", linewidth=0.3, legend_kwds={"shrink": 0.6})
ax.set_title("Participação da agropecuária no valor adicionado, 2021")
ax.set_axis_off()"""))

cells.append(md("""✏️ **Pergunta 1.** Olhando só o mapa: os valores altos estão espalhados ou juntos? Guarde a resposta; daqui a pouco um número vai responder por você.

## 1. Vizinhança

Antes de perguntar se vizinhos se parecem, é preciso dizer **quem é vizinho**. A resposta fica numa **matriz de pesos espaciais** *W*: para cada par de municípios, o peso diz se (e quanto) um é vizinho do outro. Quatro definições comuns:

- **contiguidade rainha** (*queen*): vizinhos se compartilham pelo menos um ponto da fronteira;
- **contiguidade torre** (*rook*): vizinhos só se compartilham um trecho de fronteira (um ponto só não basta);
- **k vizinhos mais próximos** (KNN): os *k* municípios com o centroide mais perto; todos têm o mesmo número de vizinhos;
- **faixa de distância**: todos os municípios a até *d* metros.

As duas últimas usam distâncias, então os centroides vão para UTM 23S. A malha **não** é simplificada antes: simplificar cada polígono separadamente abre frestas entre vizinhos (ver `dados/README.md`)."""))

cells.append(code("""centroides = ma.to_crs("EPSG:31983").centroid
coords = np.column_stack([centroides.x, centroides.y])

pesos = {
    "rainha": Queen.from_dataframe(ma, use_index=False),
    "torre": Rook.from_dataframe(ma, use_index=False),
    "6 mais próximos": KNN.from_array(coords, k=6),
    "até 60 km": DistanceBand.from_array(coords, threshold=60_000, binary=True, silence_warnings=True),
}
pd.DataFrame({nome: pd.Series(w.cardinalities).describe()[["mean", "min", "max"]]
              for nome, w in pesos.items()}).T.round(1).rename(
    columns={"mean": "vizinhos (média)", "min": "mínimo", "max": "máximo"})"""))

cells.append(code("""for nome, w in pesos.items():
    print(f"{nome:16s} ilhas (sem nenhum vizinho): {len(w.islands)}")"""))

cells.append(md("""A rainha e a torre quase não diferem numa malha municipal real: dois municípios raramente se tocam só num ponto. A faixa de 60 km deixa quatro municípios grandes do sul sem vizinho nenhum (as **ilhas**) e dá quase 20 vizinhos a municípios pequenos do litoral, porque os municípios do Maranhão têm tamanhos muito diferentes.

Veja os vizinhos de um município em cada definição:"""))

cells.append(code("""MUNICIPIO = "Balsas"    # 🔧 experimente "São Luís" ou "Imperatriz"

i = ma.index[ma["NM_MUN"] == MUNICIPIO][0]
fig, eixos = plt.subplots(1, 4, figsize=(16, 5))
for ax, (nome, w) in zip(eixos, pesos.items()):
    ma.plot(ax=ax, color="#f2efe9", edgecolor="#bbbbbb", linewidth=0.3)
    ma.iloc[w.neighbors[i]].plot(ax=ax, color="steelblue")
    ma.iloc[[i]].plot(ax=ax, color="firebrick")
    n = len(w.neighbors[i])
    ax.set_title(f"{nome}: {n} vizinho{'s' if n != 1 else ''}")
    ax.set_axis_off()"""))

cells.append(md("""✏️ **Pergunta 2.** Rode a célula acima com `MUNICIPIO = "São Luís"`. A capital fica numa ilha, mas pela rainha dois dos seus três vizinhos estão no continente. O que isso diz sobre a malha do IBGE? Na faixa de 60 km, Alcântara, do outro lado da baía, também vira vizinha: para comparar economias municipais, qual das definições você usaria?

## 2. Defasagem espacial

Com *W* **padronizada por linha** (cada linha soma 1), multiplicar *W* pelos valores dá, para cada município, a **média dos vizinhos**. Essa média é a **defasagem espacial** (*spatial lag*), e é a peça de que o I de Moran, o LISA e a regressão espacial do encontro 9 são feitos. Daqui em diante usamos a rainha."""))

cells.append(code("""w = pesos["rainha"]
w.transform = "r"                  # padronização por linha
ma["agro_viz"] = lag_spatial(w, ma["agro"].values)

fig, eixos = plt.subplots(1, 2, figsize=(11, 6))
for ax, coluna, titulo in zip(eixos, ["agro", "agro_viz"], ["o próprio município", "média dos vizinhos"]):
    ma.plot(column=coluna, cmap="YlGn", vmin=0, vmax=ma["agro"].max(), ax=ax,
            edgecolor="#999999", linewidth=0.3)
    ax.set_title(titulo); ax.set_axis_off()"""))

cells.append(md("""O mapa da direita é uma versão "suavizada" do da esquerda: cada município recebe a média do entorno.

## 3. I de Moran global

O **I de Moran** resume num número o quanto o valor de cada município acompanha a média dos seus vizinhos. Com *z* o valor centrado na média e *W* padronizada por linha, ele é a inclinação da reta de *Wz* contra *z*:

$$I = \\frac{\\sum_i \\sum_j w_{ij} z_i z_j}{\\sum_i z_i^2}$$

Perto de 0: sem padrão espacial. Positivo: vizinhos parecidos (agrupamento). Negativo: vizinhos diferentes (como um tabuleiro de xadrez). O **diagrama de espalhamento de Moran** mostra a mesma conta: o valor padronizado no eixo x, a média padronizada dos vizinhos no eixo y."""))

cells.append(code("""np.random.seed(SEMENTE)            # o teste de permutação sorteia
moran = Moran(ma["agro"].values, w, permutations=999)
print(f"I de Moran = {moran.I:.3f}   esperado sem padrão = {moran.EI:.3f}   p (permutação) = {moran.p_sim:.3f}")

z = (ma["agro"] - ma["agro"].mean()) / ma["agro"].std()
wz = lag_spatial(w, z.values)
fig, eixos = plt.subplots(1, 2, figsize=(12, 4.5))
eixos[0].scatter(z, wz, s=12, alpha=0.6)
eixos[0].axhline(0, color="gray", lw=0.8); eixos[0].axvline(0, color="gray", lw=0.8)
eixos[0].plot([-2, 3], [-2 * moran.I, 3 * moran.I], color="firebrick", label=f"inclinação = I = {moran.I:.2f}")
eixos[0].set_xlabel("agropecuária (padronizada)"); eixos[0].set_ylabel("média dos vizinhos (padronizada)")
eixos[0].legend()
eixos[1].hist(moran.sim, bins=40, color="#bbbbbb")
eixos[1].axvline(moran.I, color="firebrick")
eixos[1].set_title("I com os valores embaralhados entre os municípios (999 vezes)")
eixos[1].set_xlabel("I de Moran");"""))

cells.append(md("""O teste é por **permutação**: embaralhamos os valores entre os municípios, mantendo o mapa, e calculamos o I de novo, 999 vezes. Embaralhar destrói qualquer padrão espacial; o histograma mostra os valores de I que o acaso produz nesse mapa. O p-valor é a fração dos embaralhamentos com I pelo menos tão grande quanto o observado (o mínimo possível com 999 é 0,001).

### A definição de vizinho muda o resultado?"""))

cells.append(code("""np.random.seed(SEMENTE)
linhas = []
for nome, wi in pesos.items():
    if wi.islands:                              # ilhas não têm média de vizinhos
        linhas.append({"pesos": nome, "I": np.nan, "p": np.nan, "obs.": f"{len(wi.islands)} ilhas"})
        continue
    wi.transform = "r"
    m = Moran(ma["agro"].values, wi, permutations=999)
    linhas.append({"pesos": nome, "I": round(m.I, 3), "p": m.p_sim, "obs.": ""})
pd.DataFrame(linhas)"""))

cells.append(md("""🔧 Troque `threshold=60_000` por um valor maior na seção 1 e rode de novo esta tabela. Alto Parnaíba, no extremo sul, só ganha um vizinho com 140 km, e nessa distância a média passa de 40 vizinhos por município.

✏️ **Pergunta 3.** O I muda de uma definição para outra. A conclusão (há agrupamento ou não) muda? A escolha de *W* é parte da hipótese: escreva, em uma frase, que hipótese a rainha representa.

## 4. LISA: onde estão os agrupamentos

O I global diz se há agrupamento **em algum lugar**; não diz **onde**. Os **indicadores locais de associação espacial** (LISA; Anselin, 1995) calculam um I para cada município. Cada um cai num dos quatro quadrantes do diagrama de Moran:

- **alto-alto (AA):** valor alto cercado de valores altos;
- **baixo-baixo (BB):** valor baixo cercado de valores baixos;
- **alto-baixo (AB)** e **baixo-alto (BA):** discrepantes, diferentes do entorno.

Só pintamos os municípios cujo I local é significativo pelo teste de permutação, com o p **bilateral** (`alternative="two-sided"`). O padrão do `esda` é outro, um p *direcional*, calculado só na cauda em que o valor caiu. Ele é metade do bilateral, e com ele um limiar de 0,05 se comporta como 0,10 (Costa, 2026a, cap. 12)."""))

cells.append(code("""ALFA = 0.05     # 🔧 experimente 0.01

np.random.seed(SEMENTE)
lisa = Moran_Local(ma["agro"].values, w, permutations=999, alternative="two-sided")   # p bilateral
ROTULOS = {1: "alto-alto", 2: "baixo-alto", 3: "baixo-baixo", 4: "alto-baixo"}
CORES = {"alto-alto": "#d7191c", "baixo-baixo": "#2c7bb6", "baixo-alto": "#abd9e9",
         "alto-baixo": "#fdae61", "não significativo": "#eeeeee"}
ma["lisa"] = [ROTULOS[q] if p < ALFA else "não significativo" for q, p in zip(lisa.q, lisa.p_sim)]

fig, ax = plt.subplots(figsize=(6, 7))
ma.plot(ax=ax, color=ma["lisa"].map(CORES), edgecolor="#999999", linewidth=0.3)
ax.legend(handles=[Patch(color=c, label=r) for r, c in CORES.items()], loc="center left", bbox_to_anchor=(1, 0.5), fontsize=8)
ax.set_title(f"LISA da participação da agropecuária (p < {ALFA})")
ax.set_axis_off()
ma["lisa"].value_counts()"""))

cells.append(code("""for rotulo in ["alto-alto", "baixo-baixo"]:
    nomes = ma.loc[ma["lisa"] == rotulo].sort_values("agro", ascending=(rotulo == "baixo-baixo"))["NM_MUN"]
    print(f"{rotulo}: {', '.join(nomes.head(8))}{' ...' if len(nomes) > 8 else ''}")"""))

cells.append(md("""✏️ **Pergunta 4.** Em que regiões do estado ficam as manchas baixo-baixo? Faz sentido que a participação da agropecuária seja baixa ali? E a mancha alto-alto, no sul, coincide com que atividade?

### Quantos agrupamentos o acaso também produz?

Cada município é um teste. Com 217 testes a 5%, cerca de 11 dariam "significativos" mesmo sem padrão nenhum. Para ver isso, embaralhamos os valores entre os municípios (agora não há padrão, por construção), rodamos o LISA de novo e repetimos 99 vezes, contando os "significativos" com o p bilateral e com o direcional:"""))

cells.append(code("""rng = np.random.default_rng(SEMENTE)
contagens = {"bilateral": [], "direcional (padrão do esda)": []}
for r in range(99):                                 # 99 mapas sem padrão
    embaralhado = rng.permutation(ma["agro"].values)
    for nome, alternativa in [("bilateral", "two-sided"), ("direcional (padrão do esda)", None)]:
        l = Moran_Local(embaralhado, w, permutations=999, seed=r, alternative=alternativa)
        contagens[nome].append(int((l.p_sim < ALFA).sum()))
for nome, n in contagens.items():
    print(f"{nome:28s} média {np.mean(n):4.1f} de {len(ma)}; em 90% dos mapas, entre {np.percentile(n, 5):.0f} e {np.percentile(n, 95):.0f}")
print(f"{'no mapa real (bilateral)':28s} {(lisa.p_sim < ALFA).sum()}")"""))

cells.append(md("""Com o p bilateral, o acaso marca cerca de 5% dos municípios, como o limiar promete; com o direcional, o dobro. Mesmo assim o mapa LISA se lê com cuidado: municípios significativos isolados podem ser acaso; manchas de vários municípios vizinhos, num mapa cujo I global também é significativo, são mais convincentes. Baixar o limiar (🔧 `ALFA = 0.01`) reduz os falsos positivos, ao custo de perder agrupamentos reais.

## Para casa

1. Repita o I de Moran e o LISA com o logaritmo do PIB per capita de 2021 (você vai precisar de `populacao_municipios_ma.csv`, encontro 2). É a variável do encontro 9.
2. Repita com a taxa de focos por mil km² do encontro 4. O fogo, agregado por município, é autocorrelacionado?
3. Construa uma grade 10 × 10 em xadrez (valores 0 e 1 alternados) e calcule o I de Moran com a rainha e com a torre. Por que dão tão diferentes?

## Referências

ANSELIN, L. Local indicators of spatial association: LISA. *Geographical Analysis*, v. 27, n. 2, p. 93–115, 1995.

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 10 e 12.

IBGE. *Produto Interno Bruto dos Municípios*. Rio de Janeiro: IBGE, 2023.

MORAN, P. A. P. Notes on continuous stochastic phenomena. *Biometrika*, v. 37, n. 1/2, p. 17–23, 1950.

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Caps. 4, 6 e 7."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro08_autocorrelacao.ipynb")
