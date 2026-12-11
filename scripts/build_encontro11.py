"""Gera o notebook do encontro 11: autômatos celulares no DisSModel, do Jogo da Vida ao fogo do encontro 1 e à vizinhança dos municípios do MA."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 11 — Autômatos celulares

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro11_automatos_celulares") + """

No encontro 10 cada modelo era um único lugar. Agora o espaço entra: uma grade de células, cada uma com um **estado**, que muda a cada passo conforme o estado das **vizinhas**. É o **autômato celular**, e ele tem quatro ingredientes:

| Ingrediente | Pergunta |
|---|---|
| Espaço celular | Que células existem? |
| Estado | Que valor cada célula guarda? |
| Vizinhança | Quem influencia cada célula? |
| Regra | Como o estado muda a cada passo? |

O encontro 1 já tinha um: o fogo que se espalha pela vegetação, escrito à mão. Hoje:

1. o cuidado que toda regra exige: ler o passado e escrever o presente;
2. espaço, vizinhança e borda, com as vizinhanças do encontro 8;
3. o Jogo da Vida no DisSModel;
4. o mesmo modelo sobre matrizes (raster);
5. o fogo do encontro 1 reescrito no DisSModel, com várias sementes e uma animação;
6. um autômato sobre os municípios do Maranhão, onde as células não são quadradas.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("""## 0. Preparação

No Colab, a primeira célula instala o DisSModel e o pacote de autômatos celulares (cerca de 1 minuto)."""))

cells.append(code("""import sys
if "google.colab" in sys.modules:
    %pip install -q "dissmodel==0.7.0" "dissmodel-ca @ git+https://github.com/DisSModel/dissmodel-ca.git@v0.2.0"

import contextlib
import hashlib
import io
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.colors import ListedColormap
from IPython.display import HTML
from libpysal.weights import Queen, Rook
from dissmodel.core import Environment, Model
from dissmodel.geo import vector_grid, parse_idx, CellularAutomaton, RasterCellularAutomaton
from dissmodel.geo.raster.backend import RasterBackend, DIRS_MOORE, DIRS_VON_NEUMANN
from dissmodel_ca.models import GameOfLife, GameOfLifeRaster, PATTERNS
from dissmodel_ca.models._neighborhood import grid_neighbors"""))

cells.append(md("""Três funções de apoio: `rodar` roda um modelo guardando "fotos" da grade em alguns passos, `mostrar` desenha essas fotos e `como_matriz` passa uma grade vetorial para uma matriz. Você só vai usá-las."""))

cells.append(code("""def rodar(criar_modelo, ler_grade, passos, fotos):
    \"\"\"Roda até `passos`, guardando a grade (lida por `ler_grade`) nos passos de `fotos`.\"\"\"
    env = Environment(start_time=1, end_time=passos)
    criar_modelo()
    album = {0: ler_grade()}

    class Fotografo(Model):              # criado depois do modelo, roda depois dele a cada passo
        def execute(self):
            t = int(self.env.now())
            if t in fotos:
                album[t] = ler_grade()

    Fotografo()
    with contextlib.redirect_stdout(io.StringIO()):    # o Environment escreve uma linha ao começar
        env.run()
    return album


def mostrar(album, cores=("white", "black"), vmax=1, tamanho=2.6):
    fig, eixos = plt.subplots(1, len(album), figsize=(tamanho * len(album), tamanho))
    for ax, (t, grade) in zip(np.atleast_1d(eixos), album.items()):
        ax.imshow(grade, cmap=ListedColormap(cores), vmin=0, vmax=vmax, origin="lower", interpolation="nearest")
        ax.set_title(t if isinstance(t, str) else f"passo {t}")
        ax.set_xticks([]); ax.set_yticks([])
    plt.tight_layout()


def como_matriz(gdf, coluna="state"):
    \"\"\"Converte a grade vetorial (uma linha por célula) numa matriz linha × coluna.\"\"\"
    pos = [parse_idx(i) for i in gdf.index]
    m = np.zeros((max(p.row for p in pos) + 1, max(p.col for p in pos) + 1), dtype=int)
    for p, v in zip(pos, gdf[coluna]):
        m[p.row, p.col] = v
    return m"""))

# ---------------------------------------------------------------- 1. passado e presente
cells.append(md("""## 1. Ler o passado, escrever o presente

O **Jogo da Vida**, criado por John Conway e divulgado por Gardner (1970), tem duas regras, aplicadas a todas as células **ao mesmo tempo**, contando as 8 células em volta:

- uma célula **viva** continua viva se tiver 2 ou 3 vizinhas vivas; senão, morre;
- uma célula **morta** nasce se tiver exatamente 3 vizinhas vivas.

"Ao mesmo tempo" é a parte difícil. Escrita à mão, com dois laços, a regra visita as células uma por uma. Se a nova grade for escrita **por cima** da que está sendo lida, uma célula visitada depois já vê as vizinhas no estado novo, e o resultado passa a depender da ordem da visita (Costa, 2026a, cap. 18). A função abaixo faz os dois jeitos: `no_lugar=False` escreve numa grade nova; `no_lugar=True` escreve na mesma."""))

cells.append(code("""def vizinhas_vivas(g, r, c):
    n = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr, dc) != (0, 0) and 0 <= r + dr < g.shape[0] and 0 <= c + dc < g.shape[1]:
                n += g[r + dr, c + dc]
    return n


def passo_vida(g, no_lugar=False):
    nova = g if no_lugar else g.copy()
    for r in range(g.shape[0]):
        for c in range(g.shape[1]):
            n = vizinhas_vivas(g, r, c)             # lê de g
            nova[r, c] = 1 if n == 3 or (g[r, c] == 1 and n == 2) else 0
    return nova


planador = np.array(PATTERNS["glider"])
print(planador)"""))

cells.append(md("""O padrão acima é o **planador** (*glider*). Rodamos 4 passos dos dois jeitos, a partir da mesma grade:"""))

cells.append(code("""inicio = np.zeros((10, 10), dtype=int)
inicio[5:8, 1:4] = planador

album = {}
for no_lugar in (False, True):
    g = inicio.copy()
    for _ in range(4):
        g = passo_vida(g, no_lugar)
    album["escrevendo por cima" if no_lugar else "grade nova"] = g
mostrar({"início": inicio, **album}, tamanho=3)"""))

cells.append(md("""Com a grade nova, depois de 4 passos o planador tem a mesma forma, uma célula para a direita e uma para cima. Escrevendo por cima, a regra é a mesma e o resultado é outro: o planador vira um quadrado de 2 × 2 células, que não se move mais.

O DisSModel cuida disso sozinho: a cada passo, a regra de **todas** as células lê o estado do fim do passo anterior, e só depois a grade é atualizada.

## 2. Espaço, vizinhança e borda

No DisSModel, uma grade vetorial é uma tabela do GeoPandas: **uma linha por célula**, com a geometria (um quadrado) e os atributos. O identificador de cada célula é `"linha-coluna"`."""))

cells.append(code("""grade = vector_grid(dimension=(5, 5), resolution=1, attrs={"state": 0})
ax = grade.plot(facecolor="white", edgecolor="gray", figsize=(4, 4))
for idx, centro in zip(grade.index, grade.geometry.centroid):
    ax.annotate(idx, (centro.x, centro.y), ha="center", va="center", fontsize=8)
ax.set_axis_off()"""))

cells.append(md("""Como a grade é uma tabela de polígonos, as vizinhanças do **encontro 8** servem sem mudança. Numa grade regular, a contiguidade **rainha** é a vizinhança de **Moore** (as 8 células em volta) e a **torre** é a de **von Neumann** (as 4 que tocam por um lado):"""))

cells.append(code("""grade = vector_grid(dimension=(7, 7), resolution=1)
rainha = Queen.from_dataframe(grade, use_index=True)
torre = Rook.from_dataframe(grade, use_index=True)
print("célula 3-3:  rainha", len(rainha["3-3"]), "vizinhas,  torre", len(torre["3-3"]))
print("célula 0-0:  rainha", len(rainha["0-0"]), "vizinhas,  torre", len(torre["0-0"]))"""))

cells.append(md("""A célula do canto tem menos vizinhas. Essa é uma decisão que quase sempre passa despercebida: o que acontece **na borda**? A grade pode ser **fechada** (a borda é o fim do mundo) ou **periódica** (o que sai por um lado entra pelo outro, como na superfície de uma rosca). A rainha e a torre só sabem fazer a fechada, porque procuram polígonos que se tocam. A função `grid_neighbors` do `dissmodel-ca` monta as mesmas vizinhanças pelo identificador `"linha-coluna"`, e por isso também sabe fazer a periódica:"""))

cells.append(code("""def desenhar_vizinhos(ax, celula, estrategia, periodica, n=7):
    viz = grid_neighbors(vector_grid(dimension=(n, n), resolution=1).index, estrategia, wrap=periodica)[celula]
    m = np.zeros((n, n))
    for v in viz:
        p = parse_idx(v); m[p.row, p.col] = 1
    p = parse_idx(celula); m[p.row, p.col] = 2
    ax.imshow(m, cmap=ListedColormap(["white", "#90caf9", "#0d47a1"]), vmin=0, vmax=2, origin="lower")
    ax.set_xticks(np.arange(-.5, n), minor=True); ax.set_yticks(np.arange(-.5, n), minor=True)
    ax.grid(which="minor", color="gray"); ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
    nome = {"moore": "Moore", "vonneumann": "von Neumann"}[estrategia]
    ax.set_title(f"{nome}, {'periódica' if periodica else 'fechada'}\\n{len(viz)} vizinhas", fontsize=9)

fig, eixos = plt.subplots(1, 4, figsize=(11, 3))
desenhar_vizinhos(eixos[0], "3-3", "vonneumann", False)
desenhar_vizinhos(eixos[1], "3-3", "moore", False)
desenhar_vizinhos(eixos[2], "0-0", "moore", False)
desenhar_vizinhos(eixos[3], "0-0", "moore", True)
plt.tight_layout()

moore = grid_neighbors(grade.index, "moore", wrap=False)
print("Moore fechada igual à rainha em todas as células:",
      all(set(moore[i]) == set(rainha.neighbors[i]) for i in grade.index))"""))

cells.append(md("""✏️ **Pergunta 1.** Num modelo de desmatamento sobre o Maranhão, faz sentido uma borda periódica? Que borda você usaria, e o que deveria acontecer com as células da divisa com o Pará, onde o desmatamento também avança?

## 3. O Jogo da Vida no DisSModel

Um autômato no DisSModel é uma classe filha de `CellularAutomaton` com dois métodos: `setup`, que monta a vizinhança, e `rule`, que diz o próximo estado de **uma** célula. A vizinhança é a rainha do encontro 8, agora usada como regra de simulação:"""))

cells.append(code("""class Vida(CellularAutomaton):
    def setup(self):
        self.create_neighborhood(strategy=Queen, use_index=True)     # rainha: Moore, borda fechada

    def rule(self, idx):
        viva = self.gdf.loc[idx, "state"] == 1
        n = self.neighbor_values(idx, "state").sum()
        return 1 if n == 3 or (viva and n == 2) else 0"""))

cells.append(md("""Para rodar: a grade, o planador no canto, o relógio do encontro 10 e o modelo. A função `rodar` guarda fotos de alguns passos."""))

cells.append(code("""N = 12

def grade_com_planador():
    g = vector_grid(dimension=(N, N), resolution=1, attrs={"state": 0})
    for i, linha in enumerate(PATTERNS["glider"]):
        for j, v in enumerate(linha):
            g.loc[f"{1 + i}-{1 + j}", "state"] = v
    return g

modelo = {}
album = rodar(lambda: modelo.update(m=Vida(gdf=grade_com_planador())),
              lambda: como_matriz(modelo["m"].gdf), passos=8, fotos={1, 2, 4, 8})
mostrar(album)"""))

cells.append(md("""A cada 4 passos o planador volta à mesma forma, uma célula adiante na diagonal. Nada no código diz "ande na diagonal": o movimento **emerge** da regra local.

🔧 **Borda fechada × periódica.** Em menos de 40 passos o planador chega à borda. A classe `GameOfLife` do `dissmodel-ca` tem a mesma regra que a nossa `Vida`, mas usa a vizinhança periódica. Rode as duas:"""))

cells.append(code("""for nome, Classe in [("fechada (a nossa Vida)", Vida), ("periódica (GameOfLife do dissmodel-ca)", GameOfLife)]:
    album = rodar(lambda: modelo.update(m=Classe(gdf=grade_com_planador())),
                  lambda: como_matriz(modelo["m"].gdf), passos=48, fotos={24, 36, 40, 48})
    mostrar(album)
    plt.suptitle(nome, y=1.14)"""))

cells.append(md("""✏️ **Pergunta 2.** O que aconteceu com o planador na grade fechada? A regra foi a mesma nas duas rodadas; o que mudou?

## 4. O mesmo modelo sobre matrizes

A grade vetorial serve para qualquer polígono, mas a regra roda célula por célula, em Python. O DisSModel tem também a grade **raster**: os estados ficam numa matriz, e a regra atualiza a matriz inteira de uma vez (Costa, 2026a, cap. 24). A regra do Jogo da Vida é a mesma; muda o substrato. Comparamos o tempo de um passo numa grade de 30 × 30:"""))

cells.append(code("""def cronometrar(criar, passos=20):
    env = Environment(start_time=1, end_time=passos)
    criar()
    t = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        env.run()
    return (time.perf_counter() - t) / passos

n = 30
vetor = cronometrar(lambda: GameOfLife(gdf=vector_grid(dimension=(n, n), resolution=1, attrs={"state": 0})))

def raster_vazio():
    b = RasterBackend(shape=(n, n))
    b.set("state", np.zeros((n, n), dtype=np.int8))
    return GameOfLifeRaster(backend=b)
raster = cronometrar(raster_vazio)

print(f"grade {n}×{n}, segundos por passo:  vetor {vetor:.3f}   raster {raster:.5f}   (raster ≈ {vetor / raster:.0f}× mais rápido)")"""))

cells.append(md("""Com essa velocidade, uma grade de 200 × 200 (40 mil células), começando com 30% de células vivas sorteadas, roda 200 passos em poucos segundos:"""))

cells.append(code("""n = 200
rng = np.random.default_rng(11)
b = RasterBackend(shape=(n, n))
b.set("state", (rng.random((n, n)) < 0.3).astype(np.int8))     # 🔧 troque 0.3 por 0.1 ou 0.5
album = rodar(lambda: GameOfLifeRaster(backend=b), lambda: b.arrays["state"].copy(),
              passos=200, fotos={10, 50, 200})
mostrar(album, tamanho=3.2)
print("células vivas no passo 200:", int(album[200].sum()))"""))

# ---------------------------------------------------------------- 5. fogo
cells.append(md("""## 5. O fogo do encontro 1, agora no DisSModel

No encontro 1 o fogo foi escrito à mão, com NumPy: cada célula é vazia ou tem vegetação, o fogo começa na borda esquerda e, a cada passo, a vegetação ao lado de uma célula em chamas (von Neumann) pega fogo, e a célula em chamas vira cinza. Esta é a função daquele encontro, sem as fotos:"""))

cells.append(code("""VAZIO, VEGETACAO, FOGO, CINZA = 0, 1, 2, 3


def grade_inicial(densidade, tamanho=100, semente=1):
    rng = np.random.default_rng(semente)
    grade = np.where(rng.random((tamanho, tamanho)) < densidade, VEGETACAO, VAZIO)
    grade[:, 0] = np.where(grade[:, 0] == VEGETACAO, FOGO, VAZIO)     # acende a borda esquerda
    return grade


def queimar_encontro1(densidade, tamanho=100, semente=1):
    grade = grade_inicial(densidade, tamanho, semente)
    while (grade == FOGO).any():
        em_chamas = grade == FOGO
        vizinho_em_chamas = np.zeros_like(em_chamas)
        vizinho_em_chamas[1:, :] |= em_chamas[:-1, :]
        vizinho_em_chamas[:-1, :] |= em_chamas[1:, :]
        vizinho_em_chamas[:, 1:] |= em_chamas[:, :-1]
        vizinho_em_chamas[:, :-1] |= em_chamas[:, 1:]
        grade[em_chamas] = CINZA
        grade[(grade == VEGETACAO) & vizinho_em_chamas] = FOGO
    return grade"""))

cells.append(md("""No DisSModel, o mesmo modelo é uma classe filha de `RasterCellularAutomaton`. A regra recebe a matriz do passo anterior e devolve a nova, de uma vez. A soma focal (`focal_sum_mask`) conta, para cada célula, quantas vizinhas estão em chamas:"""))

cells.append(code("""class Fogo(RasterCellularAutomaton):
    def setup(self, backend, vizinhanca=DIRS_VON_NEUMANN):
        super().setup(backend)
        self.vizinhanca = vizinhanca

    def rule(self, arrays):
        s = arrays["state"]
        perto_do_fogo = self.backend.focal_sum_mask(s == FOGO, self.vizinhanca) > 0
        nova = np.where(s == FOGO, CINZA, s)
        nova = np.where((s == VEGETACAO) & perto_do_fogo, FOGO, nova)
        return {"state": nova}


def queimar(densidade, semente=1, tamanho=100, vizinhanca=DIRS_VON_NEUMANN, fotos=()):
    \"\"\"Roda o Fogo até 4 × tamanho passos (o fogo apaga antes); devolve as fotos e a fração queimada.\"\"\"
    b = RasterBackend(shape=(tamanho, tamanho))
    b.set("state", grade_inicial(densidade, tamanho, semente))
    album = rodar(lambda: Fogo(backend=b, vizinhanca=vizinhanca), lambda: b.arrays["state"].copy(),
                  passos=4 * tamanho, fotos=set(fotos))
    final = b.arrays["state"]
    return album, final, (final == CINZA).sum() / ((final == VEGETACAO) | (final == CINZA)).sum()"""))

cells.append(md("""Antes de usar a versão nova, conferimos que ela faz o mesmo que a antiga: a mesma grade inicial, rodada pelas duas, tem de terminar igual em todas as células."""))

cells.append(code("""for densidade in (0.55, 0.60, 0.65):
    _, final, fracao = queimar(densidade)
    igual = np.array_equal(final, queimar_encontro1(densidade))
    print(f"densidade {densidade}: queimou {fracao:.0%} da vegetação; igual ao encontro 1: {igual}")"""))

cells.append(md("""Reescrever um modelo é um bom momento para errar sem perceber; a comparação célula a célula mostra que a regra é a mesma. Ela só é possível porque, dada a grade inicial, este modelo não sorteia nada.

Uma animação mostra o fogo avançando. Ela guarda uma foto a cada 3 passos e leva alguns segundos para montar:"""))

cells.append(code("""DENSIDADE = 0.60    # 🔧 experimente 0.55 e 0.65

album, final, fracao = queimar(DENSIDADE, fotos=range(0, 400, 3))
cores_fogo = ListedColormap(["white", "#2e7d32", "#ff6f00", "#424242"])   # vazio, vegetação, fogo, cinza
ultimo = max(t for t, g in album.items() if (g == FOGO).any()) + 3        # a foto depois que o fogo apaga
quadros = [t for t in album if t <= ultimo]

fig, ax = plt.subplots(figsize=(3.6, 3.6), dpi=72)
imagem = ax.imshow(album[0], cmap=cores_fogo, vmin=0, vmax=3, interpolation="nearest")
ax.set_axis_off()

def quadro(t):
    imagem.set_data(album[t])
    ax.set_title(f"densidade {DENSIDADE}, passo {t}")
    return [imagem]

filme = animation.FuncAnimation(fig, quadro, frames=quadros, interval=120)
plt.close(fig)
HTML(filme.to_jshtml())"""))

cells.append(md("""O encontro 1 rodou cada densidade com uma semente só. Com o modelo no DisSModel, rodamos 10 sementes por densidade (cerca de 10 segundos) e desenhamos a média e a faixa entre a menor e a maior fração queimada:"""))

cells.append(code("""linhas = []
for p in np.arange(0.40, 0.81, 0.025):
    for semente in range(10):
        linhas.append({"p": round(p, 3), "semente": semente, "queimada": queimar(p, semente)[2]})
curva = pd.DataFrame(linhas).groupby("p")["queimada"].agg(["mean", "min", "max"])

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(curva.index, curva["mean"], "o-", color="#ff6f00")
ax.fill_between(curva.index, curva["min"], curva["max"], color="#ff6f00", alpha=0.2)
ax.axvline(0.5927, color="gray", linestyle="--")
ax.set(xlabel="densidade da vegetação", ylabel="fração da vegetação que queimou",
       title="Fogo a partir da borda, grade 100 × 100, 10 sementes")
curva.round(2).loc[[0.5, 0.55, 0.575, 0.6, 0.625, 0.65, 0.7]]"""))

cells.append(md("""Abaixo de cerca de 0,59 a vegetação está em **fragmentos** desconectados e o fogo para cedo; acima, há um caminho contínuo de lado a lado e quase tudo queima. Esse limiar de **percolação** (cerca de 0,5927 para esta vizinhança, valor estimado numericamente; Stauffer e Aharony, 1992) não está escrito em lugar nenhum do código: emerge da regra local e da estrutura do espaço.

✏️ **Pergunta 3.** A faixa sombreada mostra a variação entre as 10 sementes. Onde ela é mais larga, e por quê? O que isso diz sobre tirar conclusões de uma rodada só de um modelo, como fizemos no encontro 1?

## 6. Células que não são quadradas

Nada no `CellularAutomaton` exige uma grade: qualquer tabela de polígonos serve, com a vizinhança do encontro 8. Para ver o que muda, rodamos um contágio simples sobre os 217 municípios do Maranhão: começa em Balsas e, a cada passo, um município é alcançado se algum vizinho (rainha) já foi."""))

cells.append(code(celula("MA_Municipios_2025.zip")))

cells.append(code("""ma = gpd.read_file(baixar_conferido("MA_Municipios_2025.zip")).set_index("NM_MUN")


class Contagio(CellularAutomaton):
    def setup(self, origem):
        self.create_neighborhood(strategy=Queen, use_index=True)
        self.gdf["state"] = 0
        self.gdf.loc[origem, "state"] = 1

    def rule(self, idx):
        if self.gdf.loc[idx, "state"] == 1 or (self.neighbor_values(idx, "state") == 1).any():
            return 1
        return 0


ORIGEM = "Balsas"     # 🔧 experimente "São Luís" ou "Imperatriz"

modelo = {}
alcance = {}

def anotar():
    estado = modelo["m"].gdf["state"]
    return estado[estado == 1].index

album = rodar(lambda: modelo.update(m=Contagio(gdf=ma.copy(), origem=ORIGEM)), anotar,
              passos=25, fotos=set(range(1, 26)))
for t in sorted(album, reverse=True):          # o passo em que cada município foi alcançado
    for nome in album[t]:
        alcance[nome] = t
ma["passo"] = pd.Series(alcance)
print("passos até alcançar todos:", int(ma["passo"].max()))
print(ma.loc[["Alto Parnaíba", "Carolina", "Imperatriz", "São Luís"], "passo"].astype(int).to_string())"""))

cells.append(code("""ax = ma.plot(column="passo", cmap="viridis_r", legend=True, figsize=(6, 7),
             edgecolor="#999999", linewidth=0.3, legend_kwds={"shrink": 0.6, "label": "passo em que foi alcançado"})
ma.loc[[ORIGEM]].plot(ax=ax, facecolor="none", edgecolor="red", linewidth=1.5)
ax.set_title(f"Contágio pela vizinhança rainha a partir de {ORIGEM}")
ax.set_axis_off()"""))

cells.append(md("""O passo em que cada município é alcançado é o número de fronteiras que se cruzam para chegar a ele, o caminho mais curto na matriz de vizinhança. A biblioteca `scipy` calcula esse caminho direto na matriz *W*, e os dois têm de coincidir:"""))

cells.append(code("""from scipy.sparse.csgraph import shortest_path

w = Queen.from_dataframe(ma, use_index=True)
caminho = shortest_path(w.sparse, unweighted=True)[w.id_order.index(ORIGEM)]
print("igual ao caminho mais curto em W:", all(ma.loc[nome, "passo"] == d for nome, d in zip(w.id_order, caminho)))"""))

cells.append(md("""✏️ **Pergunta 4.** Alto Parnaíba, a 140 km de Balsas (de centro a centro), é alcançado no primeiro passo; São Luís, a 660 km, no décimo segundo. Quantos quilômetros "anda" um passo deste modelo? Por que os modelos de mudança de uso da terra (encontro 12) usam uma grade regular, e não os municípios?

## Para casa

1. Refaça a curva da seção 5 com a vizinhança de Moore: na célula da curva, troque `queimar(p, semente)` por `queimar(p, semente, vizinhanca=DIRS_MOORE)`. O limiar sobe ou desce? Por quê?
2. No Jogo da Vida em raster, comece com 10%, 30% e 50% de células vivas. Quantas sobram no passo 200? Faça uma tabela.
3. No contágio da seção 6, troque `Queen` por `Rook` na classe `Contagio`. Algum município passa a ser alcançado mais tarde, ou nunca? Use o encontro 8 para explicar.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 18 e 24.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Encontro 6.

COSTA, S. S.; SANTOS JUNIOR, N. J.; SOUSA, F. M.; BEZERRA, D. S. DisSModel: a Python framework for spatially explicit dynamic modeling. *Journal of Open Source Software*, v. 11, n. 128, 10827, 2026.

GARDNER, M. Mathematical games: the fantastic combinations of John Conway's new solitaire game "life". *Scientific American*, v. 223, n. 4, p. 120–123, 1970.

STAUFFER, D.; AHARONY, A. *Introduction to Percolation Theory*. 2. ed. London: Taylor & Francis, 1992."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro11_automatos_celulares.ipynb")
