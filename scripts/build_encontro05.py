"""Gera o notebook do encontro 5: raster, com o MapBiomas da Ilha do Maranhão lido por janela."""
import sys
import nbformat as nbf
from colab import selo

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []


def rede(src):
    """Célula que lê o MapBiomas pela internet: no site, aparece sem saída."""
    c = code(src)
    c.metadata["tags"] = ["sem-saida-no-site"]
    return c


cells.append(md("""# Encontro 5 — Raster: o MapBiomas da Ilha do Maranhão

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro05_raster") + """

Os encontros 2 a 4 trabalharam com tabelas e vetores. Um **raster** é outra forma de guardar o espaço: uma grade regular de pixels, cada um com um valor. O mapa de uso e cobertura do MapBiomas é um raster em que o valor de cada pixel é o código de uma classe (floresta, pastagem, área urbana...). Hoje lemos só o pedaço da Ilha do Maranhão e calculamos a área de cada classe.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
%matplotlib inline"""))

cells.append(md("""## 1. Ler só a janela que interessa

O MapBiomas publica um mapa de uso e cobertura do Brasil inteiro por ano, com pixels de 30 m: um único arquivo com mais de 10 bilhões de pixels. Não é preciso baixá-lo: o `rasterio` lê **só a janela** que interessa, direto do servidor.

As células deste notebook precisam de internet, e por isso aparecem sem saída no site. Sem rede, use o recorte salvo pela última célula (`mapbiomas_ilha_2024.tif`), que o professor distribui."""))

cells.append(rede("""import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds

ANO = 2024    # 🔧
URL_MAPBIOMAS = ("https://storage.googleapis.com/mapbiomas-public/initiatives/brasil/collection11/"
                 f"lulc/coverage/brazil_coverage/brazil_coverage-col11_{ANO}.tif")
ILHA = (-44.45, -2.80, -43.95, -2.45)        # oeste, sul, leste, norte, em graus

with rasterio.open(URL_MAPBIOMAS) as fonte:
    print("Brasil inteiro:", fonte.width, "×", fonte.height, "pixels;", fonte.crs)
    janela = from_bounds(*transform_bounds("EPSG:4326", fonte.crs, *ILHA), transform=fonte.transform)
    janela = janela.round_offsets().round_lengths()
    classes = fonte.read(1, window=janela)
    transformacao = fonte.window_transform(janela)
    crs = fonte.crs

print("recorte da Ilha:", classes.shape, "pixels")"""))

cells.append(md("""## 2. Área de cada classe

`classes` agora é uma matriz do NumPy, com cerca de 2,5 milhões de células. Contamos os pixels de cada classe e convertemos em área. Os nomes vêm da legenda da Coleção 11 (só as classes mais comuns; para as demais, consulte a [legenda oficial](https://brasil.mapbiomas.org/codigos-de-legenda/))."""))

cells.append(rede("""LEGENDA = {3: "Formação Florestal", 4: "Formação Savânica", 5: "Mangue", 9: "Silvicultura",
           11: "Campo Alagado e Área Pantanosa", 12: "Formação Campestre", 15: "Pastagem",
           21: "Mosaico de Usos", 23: "Praia, Duna e Areal", 24: "Área Urbanizada",
           25: "Outras Áreas não Vegetadas", 32: "Apicum", 33: "Rio, Lago e Oceano"}

codigos, contagens = np.unique(classes, return_counts=True)
tabela = pd.DataFrame({"código": codigos, "pixels": contagens})
tabela = tabela[tabela["código"] != 0]                       # 0 = sem dado
tabela["classe"] = tabela["código"].map(LEGENDA).fillna("outra (ver legenda)")
tabela["área (km²)"] = (tabela["pixels"] * 30 * 30 / 1e6).round(1)   # pixel de cerca de 30 × 30 m
tabela.sort_values("pixels", ascending=False)"""))

cells.append(rede("""principais = tabela.sort_values("pixels", ascending=False)["código"].head(8).tolist()
mapa = np.full(classes.shape, len(principais))                # "outras" por padrão
for i, c in enumerate(principais):
    mapa[classes == c] = i
paleta = ListedColormap(plt.cm.tab10.colors[: len(principais)] + ((0.85, 0.85, 0.85),))

plt.figure(figsize=(9, 6))
plt.imshow(mapa, cmap=paleta, vmin=-0.5, vmax=len(principais) + 0.5)
barra = plt.colorbar(ticks=range(len(principais) + 1))
barra.ax.set_yticklabels([LEGENDA.get(c, str(c)) for c in principais] + ["outras"])
plt.title(f"MapBiomas Coleção 11, {ANO}: Ilha do Maranhão"); plt.xticks([]); plt.yticks([]);"""))

cells.append(md("""Por fim, salvamos o recorte como GeoTIFF, para usar sem internet:"""))

cells.append(rede("""perfil = {"driver": "GTiff", "dtype": classes.dtype, "count": 1, "crs": crs, "transform": transformacao,
          "width": classes.shape[1], "height": classes.shape[0], "compress": "deflate", "nodata": 0}
with rasterio.open(f"mapbiomas_ilha_{ANO}.tif", "w", **perfil) as destino:
    destino.write(classes, 1)

# Sem internet, comece por aqui:
# with rasterio.open("mapbiomas_ilha_2024.tif") as fonte:
#     classes = fonte.read(1)"""))

cells.append(md("""✏️ **Pergunta 1.** Que classe ocupa mais área na Ilha, sem contar a água? A área da tabela é exata? (Dica: o pixel do MapBiomas tem 30 m na direção norte-sul, mas é definido em graus.)

## Para casa

1. 🔧 Troque `ANO` para 1985 e refaça a tabela. Quanto a Área Urbanizada cresceu entre 1985 e 2024?
2. Some a Formação Florestal e o Mangue nos dois anos. A vegetação nativa da Ilha diminuiu? Onde (compare os dois mapas)?
3. Leia o capítulo 8 do livro (Costa, 2026a) e refaça a área de uma classe com uma máscara booleana (`classes == 5`) em vez da tabela.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Cap. 8.

MAPBIOMAS. Coleção 11 da Série Anual de Mapas de Uso e Cobertura da Terra do Brasil. Disponível em: <https://brasil.mapbiomas.org/>. **(a conferir)**"""))

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
print("ok", len(cells), "células")
