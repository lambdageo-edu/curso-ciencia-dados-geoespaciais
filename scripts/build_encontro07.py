"""Gera o notebook do encontro 7: padrões de pontos, com os focos de calor do MA."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 7 — Padrões de pontos

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro07_pontos") + """

No encontro 1 o mapa de densidade mostrou manchas de focos de calor, e ficou a pergunta: são agrupamentos reais, ou pontos espalhados ao acaso também formariam manchas parecidas? Este notebook responde em cinco passos:

1. **detecção não é incêndio:** juntar as detecções repetidas do mesmo fogo;
2. **densidade:** hexágonos e *kernel*;
3. **centrografia:** o centro, a dispersão e a direção do padrão;
4. **o teste:** o padrão é mais agrupado que o acaso?
5. **a área de estudo:** o teste muda conforme onde se sorteia o acaso.

O exemplo serve para exercitar os métodos. Dois dias de focos são pouco para dizer qualquer coisa geral sobre o fogo no Maranhão.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import sys
if "google.colab" in sys.modules:    # no Colab, instala o que falta (menos de 1 minuto)
    %pip install -q "pointpats==2.6.0" "libpysal==4.15.1"

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.stats import gaussian_kde
from pointpats import QStatistic, centrography, l_test

SEMENTE = 7"""))

cells.append(code(celula("MA_Municipios_2025.zip", "bdqueimadas_ma.csv")))

cells.append(md("""Os focos chegam em SIRGAS 2000 geográfico. Distâncias, áreas e o tamanho dos quadrados do teste precisam estar em metros, então tudo vai para UTM 23S (EPSG:31983), como no encontro 4. O contorno do estado vem da malha municipal dissolvida."""))

cells.append(code("""focos = pd.read_csv(baixar_conferido("bdqueimadas_ma.csv"))
focos["DataHora"] = pd.to_datetime(focos["DataHora"], format="%Y/%m/%d %H:%M:%S")
pontos = gpd.GeoDataFrame(focos, geometry=gpd.points_from_xy(focos.Longitude, focos.Latitude),
                          crs="EPSG:4674").to_crs("EPSG:31983")

municipios = gpd.read_file(baixar_conferido("MA_Municipios_2025.zip")).to_crs("EPSG:31983")
estado = municipios.union_all()
print(len(pontos), "detecções; estado com", round(estado.area / 1e6), "km²")"""))

cells.append(md("""## 1. Detecção não é incêndio

Todo teste deste notebook supõe que cada ponto é um evento separado. O BDQueimadas não promete isso: ele reúne as detecções de todos os satélites que o INPE processa, e vários deles veem o mesmo fogo, passagem após passagem, no mesmo dia (encontro 3, seção 2.3)."""))

cells.append(code("""print(len(focos), "detecções em", focos["DataHora"].nunique(), "horários de passagem")
xy = np.column_stack([pontos.geometry.x, pontos.geometry.y])
distancia_vizinho, _ = cKDTree(xy).query(xy, k=2)       # k=2: o mais próximo além do próprio ponto
print("detecções com outra a menos de 1,5 km:", (distancia_vizinho[:, 1] < 1500).sum())"""))

cells.append(md("""Juntamos num só **evento** as detecções do mesmo dia que estão a menos de uma distância dada umas das outras (em cadeia: se A está perto de B e B perto de C, as três viram um evento). A posição do evento é a média das detecções. A distância de 1,5 km é uma escolha simples e ajustável, não um padrão; uma análise mais fina usaria a série do **satélite de referência** do INPE, feita para isso."""))

cells.append(code("""DISTANCIA = 1500   # 🔧 metros; experimente 500 e 5000

dia = focos["DataHora"].dt.date.to_numpy()
pares = np.array([(a, b) for a, b in cKDTree(xy).query_pairs(DISTANCIA) if dia[a] == dia[b]])
ligacoes = coo_matrix((np.ones(len(pares)), (pares[:, 0], pares[:, 1])), shape=(len(xy), len(xy)))
n_eventos, evento = connected_components(ligacoes, directed=False)

eventos = pd.DataFrame(xy, columns=["x", "y"]).groupby(evento).mean().to_numpy()
print(f"{len(xy)} detecções viraram {n_eventos} eventos")"""))

cells.append(md("""Daqui em diante analisamos **eventos**, não detecções. Se as repetições ficassem, o teste de agrupamento mediria em parte quantas vezes os satélites voltam ao mesmo fogo.

✏️ **Pergunta 1.** Com 🔧 `DISTANCIA = 5000`, quantos eventos sobram? Que risco essa distância maior traz?

## 2. Densidade

Com centenas de pontos, muitos ficam uns sobre os outros. Duas formas de resumir a densidade:

- **hexágonos** (`hexbin`): conta os pontos em cada hexágono. Fácil de ler, mas o resultado depende do tamanho do hexágono;
- **kernel** (KDE): põe uma pequena "colina" sobre cada ponto e soma as colinas, formando uma superfície contínua. O resultado depende da **largura de banda**, o raio da colina."""))

cells.append(code("""LARGURA = None     # 🔧 None = regra de Scott; experimente 0.1 e 0.5

fig, eixos = plt.subplots(1, 2, figsize=(12, 7))
for ax in eixos:
    municipios.plot(ax=ax, color="#f2efe9", edgecolor="#bbbbbb", linewidth=0.3)
    ax.set_axis_off()

hb = eixos[0].hexbin(eventos[:, 0], eventos[:, 1], gridsize=20, mincnt=1, cmap="YlOrRd")
fig.colorbar(hb, ax=eixos[0], shrink=0.5, label="eventos por hexágono")
eixos[0].set_title("hexágonos")

kde = gaussian_kde(eventos.T, bw_method=LARGURA)
x0, y0, x1, y1 = estado.bounds
gx, gy = np.mgrid[x0:x1:150j, y0:y1:150j]
dens = kde(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
dens = np.ma.masked_less(dens, dens.max() * 0.05)        # não pinta o fundo quase vazio
eixos[1].contourf(gx, gy, dens, levels=12, cmap="YlOrRd", alpha=0.8)
municipios.boundary.plot(ax=eixos[1], color="#888888", linewidth=0.2)
eixos[1].set_title(f"kernel (fator de largura {kde.factor:.2f})");"""))

cells.append(md("""✏️ **Pergunta 2.** Com largura 0.5, quantas manchas você vê? E com 0.1? Qual dos dois mapas você mostraria, e como justificaria a escolha?

## 3. Centrografia

Antes de testar, descrevemos: onde fica o centro do padrão, quanto ele se espalha, e se ele se alonga numa direção.

- **centro médio:** a média das coordenadas;
- **distância padrão:** o equivalente espacial do desvio padrão, a distância típica ao centro;
- **elipse de desvio padrão:** como a distância padrão, mas com eixos diferentes em direções diferentes."""))

cells.append(code("""centro = centrography.mean_center(eventos)
dist_padrao = centrography.std_distance(eventos)
eixo_maior, eixo_menor, angulo = centrography.ellipse(eventos)

print(f"distância padrão: {dist_padrao / 1000:.0f} km")
print(f"semieixos da elipse: {eixo_maior / 1000:.0f} e {eixo_menor / 1000:.0f} km")

fig, ax = plt.subplots(figsize=(6, 7))
municipios.plot(ax=ax, color="#f2efe9", edgecolor="#bbbbbb", linewidth=0.3)
ax.scatter(eventos[:, 0], eventos[:, 1], s=4, color="firebrick", alpha=0.5)
ax.scatter(*centro, marker="x", s=150, color="navy", label="centro médio")
ax.add_patch(plt.Circle(centro, dist_padrao, fill=False, color="navy", ls=":", label="distância padrão"))
ax.add_patch(Ellipse(centro, 2 * eixo_maior, 2 * eixo_menor, angle=np.degrees(angulo),
                     fill=False, color="navy", ls="--", label="elipse"))
ax.legend(loc="lower left")
ax.set_axis_off();"""))

cells.append(md("""O centro médio pode cair num lugar sem nenhum foco: um resumo de um ponto descreve mal um padrão com várias manchas. A elipse, alongada, mostra melhor a faixa em que os focos se distribuem do que o círculo da distância padrão, que cobre também o litoral vazio.

## 4. O padrão é aleatório?

A hipótese de referência é a **aleatoriedade espacial completa** (CSR, *complete spatial randomness*): cada ponto cai em qualquer lugar da área com a mesma probabilidade, independentemente dos outros. O **teste de quadrats** divide a área em quadrados, conta os pontos em cada um e compara a variação das contagens com a que o acaso produziria (um teste qui-quadrado). Para ter um termo de comparação, sorteamos também um padrão aleatório do mesmo tamanho, no mesmo retângulo."""))

cells.append(code("""rng = np.random.default_rng(SEMENTE)
aleatorio_retangulo = rng.uniform(eventos.min(axis=0), eventos.max(axis=0), size=eventos.shape)

for nome, pts in [("eventos", eventos), ("aleatório no retângulo", aleatorio_retangulo)]:
    q = QStatistic(pts, shape="rectangle", nx=10, ny=10)
    print(f"{nome:24s} qui² = {q.chi2:9.1f}   p = {q.chi2_pvalue:.3g}")"""))

cells.append(md("""Os eventos rejeitam a CSR com folga, e o padrão aleatório não. Parece resolvido. Mas há uma armadilha.

## 5. A área de estudo

Os pontos aleatórios foram sorteados no **retângulo** que envolve os focos, e o Maranhão não é um retângulo: boa parte da caixa é mar ou outro estado, onde nenhum foco do Maranhão pode cair. Contra um acaso que põe pontos onde eles são impossíveis, quase todo padrão real parece agrupado. Veja: sorteamos pontos **aleatórios dentro do estado** e aplicamos o mesmo teste do retângulo."""))

cells.append(code("""def sortear_dentro(poligono, n, rng):
    \"\"\"Sorteia n pontos uniformes dentro de um polígono (sorteia na caixa e descarta os de fora).\"\"\"
    x0, y0, x1, y1 = poligono.bounds
    aceitos = []
    while sum(len(a) for a in aceitos) < n:
        c = rng.uniform([x0, y0], [x1, y1], size=(4 * n, 2))
        dentro = gpd.GeoSeries(gpd.points_from_xy(c[:, 0], c[:, 1])).within(poligono).to_numpy()
        aceitos.append(c[dentro])
    return np.vstack(aceitos)[:n]


aleatorio_estado = sortear_dentro(estado, len(eventos), rng)
q = QStatistic(aleatorio_estado, shape="rectangle", nx=10, ny=10)
print(f"aleatório DENTRO do estado, teste no retângulo: p = {q.chi2_pvalue:.3g}")"""))

cells.append(md("""Pontos que **são** aleatórios dentro do Maranhão também "reprovam" no teste do retângulo, só porque o estado não é um retângulo. O teste certo sorteia o acaso dentro da área de estudo real.

A **função L de Ripley** faz isso. Para cada distância *d*, ela mede quantos vizinhos cada ponto tem a até *d* de distância, numa escala em que, sob CSR, L(*d*) ≈ *d*. O valor observado é comparado com o de muitos padrões aleatórios simulados **dentro do polígono do estado**. Como as simulações levam algum tempo, usamos 99; o p-valor mínimo possível é 1/(99+1) = 0,01."""))

cells.append(code("""distancias = np.array([5, 10, 20, 50, 100]) * 1000
dentro = gpd.GeoSeries(gpd.points_from_xy(eventos[:, 0], eventos[:, 1])).within(estado).to_numpy()
print((~dentro).sum(), "eventos caem fora do contorno (no mar ou na divisa) e ficam de fora do teste")

np.random.seed(SEMENTE)          # o l_test usa o gerador global do numpy
resultado = l_test(eventos[dentro], support=distancias, hull=estado, n_simulations=99)
print(pd.DataFrame({"d (km)": distancias / 1000,
                    "L observado (km)": (resultado.statistic / 1000).round(1),
                    "p": resultado.pvalue}).to_string(index=False))"""))

cells.append(md("""Medido dentro da área certa, o padrão continua agrupado: L(*d*) fica acima de *d*, e nenhum padrão simulado chega perto nas distâncias curtas.

O teste **não diz por quê**. Duas explicações produzem agrupamento, e estes testes não as separam:

- **efeito de primeira ordem:** a intensidade varia no espaço. Há mais fogo onde há mais para queimar ou mais gente queimando (o Cerrado, a fronteira agrícola);
- **efeito de segunda ordem:** interação. Um fogo torna mais provável outro fogo perto dele.

Para separar as duas seria preciso um modelo de intensidade: por exemplo, sortear o acaso proporcional à área de Cerrado em vez de uniforme no estado.

✏️ **Pergunta 3.** Repita a função L sem juntar as detecções (use `xy` no lugar de `eventos`). O que muda nas distâncias curtas, e por quê?

✏️ **Pergunta 4.** Que área de estudo faria sentido se a pergunta fosse só sobre o Cerrado maranhense? O que você precisaria mudar no código?

## Para casa

1. Faça o teste de quadrats com `nx=5, ny=5` e `nx=20, ny=20`. A conclusão depende do tamanho do quadrado?
2. Conte os eventos (não as detecções) por município, como no encontro 4, e compare com a contagem de detecções. Que municípios mais perdem?
3. Escreva um parágrafo de métodos dizendo como os eventos foram formados e por que o teste foi feito dentro do contorno do estado.

## Referências

BADDELEY, A.; RUBAK, E.; TURNER, R. *Spatial Point Patterns*: methodology and applications with R. Boca Raton: CRC Press, 2015.

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Cap. 11.

O'SULLIVAN, D.; UNWIN, D. J. *Geographic Information Analysis*. 2. ed. Hoboken: Wiley, 2010. Cap. 5.

RIPLEY, B. D. Modelling spatial patterns. *Journal of the Royal Statistical Society: Series B*, v. 39, n. 2, p. 172–212, 1977.

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro07_pontos.ipynb")
