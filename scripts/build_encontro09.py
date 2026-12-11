"""Gera o notebook do encontro 9: regressão espacial, com o PIB per capita do MA e o potencial do lab01 do LuccME."""
import sys
import nbformat as nbf
from colab import selo
from fontes import celula

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 9 — Regressão espacial

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro09_regressao") + """

No encontro 8 medimos a autocorrelação de **uma** variável. Hoje a pergunta é o que ela faz com uma **regressão**: se o que o modelo não explica também se agrupa no mapa, os erros não são independentes, e a regressão comum (mínimos quadrados, MQO) passa a errar no tamanho dos coeficientes, na confiança que dá a eles, ou nos dois. Dois exemplos:

1. **PIB per capita dos municípios do Maranhão em 2021** contra a participação da agropecuária: o diagnóstico, os modelos de defasagem e de erro espacial, o modelo de Durbin e, no fim, a história que muda quando se olha melhor;
2. **o desmatamento no Acre**, do lab01 do LuccME: a regressão que vira o **potencial** do modelo de mudança de uso da terra do encontro 12.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import sys
if "google.colab" in sys.modules:    # no Colab, instala o que falta (menos de 1 minuto)
    %pip install -q "libpysal==4.15.1" "esda==2.10.0" "spreg==1.9.2"

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import spreg
from libpysal.weights import Queen
from esda.moran import Moran
import warnings

warnings.filterwarnings("ignore", module="spreg")   # avisos numéricos internos do spreg
# O spreg 1.9 também imprime o nome do modelo (ML_Lag, ML_Error) ao ajustá-lo: pode ignorar.
SEMENTE = 9"""))

cells.append(code(celula("MA_Municipios_2025.zip", "pib_municipios_ma.csv", "populacao_municipios_ma.csv",
                         "csAC.shp", "csAC.dbf", "csAC.shx", "csAC.prj")))

cells.append(md("""O PIB per capita é o PIB dividido pela população do mesmo ano (encontro 2). As participações da agropecuária e da indústria são calculadas sobre o valor adicionado, como nos encontros 3 e 8. Usamos o **logaritmo** do PIB per capita, porque alguns municípios têm valores muito acima dos outros."""))

cells.append(code("""municipios = gpd.read_file(baixar_conferido("MA_Municipios_2025.zip"))
municipios["CD_MUN"] = municipios["CD_MUN"].astype(int)
pib = pd.read_csv(baixar_conferido("pib_municipios_ma.csv"))
pop = pd.read_csv(baixar_conferido("populacao_municipios_ma.csv"))

t = pib[pib["ano"] == 2021].merge(pop[pop["ano"] == 2021], on=["id_municipio", "ano"], validate="one_to_one")
t["pib_pc"] = t["pib"] / t["populacao"]
t["agro"] = t["va_agropecuaria"] / t["va"]
t["ind"] = t["va_industria"] / t["va"]

ma = municipios.merge(t[["id_municipio", "pib_pc", "agro", "ind"]], left_on="CD_MUN",
                      right_on="id_municipio", how="left", validate="one_to_one")
ma["log_pib_pc"] = np.log(ma["pib_pc"])
print(ma[["pib_pc", "agro", "ind"]].isna().sum().sum(), "valores ausentes")

w = Queen.from_dataframe(ma, use_index=False)
w.transform = "r"
y = ma[["log_pib_pc"]].values

fig, eixos = plt.subplots(1, 2, figsize=(11, 6))
for ax, coluna, titulo in zip(eixos, ["log_pib_pc", "agro"], ["log do PIB per capita, 2021", "participação da agropecuária, 2021"]):
    ma.plot(column=coluna, cmap="viridis", legend=True, ax=ax, legend_kwds={"shrink": 0.5})
    ax.set_title(titulo); ax.set_axis_off()"""))

cells.append(md("""!!! note "Um exemplo de método, não um estudo econômico"
    Um ano, uma ou duas variáveis explicativas, nenhuma teoria de crescimento regional por trás. O objetivo é ver como os diagnósticos e os modelos se comportam em dados reais, e quão fácil é a história de um modelo espacial mudar quando a especificação muda. Leia os números como ilustração do método.

## 1. MQO e o diagnóstico dos resíduos

Primeiro a regressão comum, com o `spreg`. O argumento `spat_diag=True` pede, junto, os testes de dependência espacial que usaremos na seção 2."""))

cells.append(code("""mqo = spreg.OLS(y, ma[["agro"]].values, w=w, spat_diag=True, moran=True,
                name_y="log_pib_pc", name_x=["agro"])
print(f"constante = {mqo.betas[0, 0]:.3f}   agro = {mqo.betas[1, 0]:.3f}   R² = {mqo.r2:.2f}")

np.random.seed(SEMENTE)
moran_res = Moran(mqo.u.ravel(), w, permutations=999)
print(f"I de Moran dos resíduos = {moran_res.I:.3f}   p = {moran_res.p_sim:.3f}")

ax = ma.assign(residuo=mqo.u.ravel()).plot(column="residuo", cmap="RdBu", vmin=-1.5, vmax=1.5,
                                           legend=True, figsize=(6, 7), legend_kwds={"shrink": 0.6})
ax.set_title("Resíduos do MQO (azul: PIB acima do previsto)"); ax.set_axis_off()"""))

cells.append(md("""A participação da agropecuária explica pouco (R² perto de 0,12), e o coeficiente é positivo: municípios mais agrícolas têm PIB per capita mais alto, puxados por alguns municípios do sul, de pouca população e muita soja. O mais importante, porém, é o I de Moran dos **resíduos**: eles se agrupam no mapa. O modelo deixou de fora alguma coisa com forma espacial.

Isso tem duas consequências possíveis (Anselin, 1988):

- se o próprio PIB de um município depende do PIB dos vizinhos (transbordamento), falta no modelo a defasagem *Wy*, e os coeficientes do MQO são **viesados**;
- se só o que ficou de fora (solo, infraestrutura, história) varia suavemente no espaço, os coeficientes do MQO estão certos em média, mas os **erros-padrão são pequenos demais**, e os valores-p, otimistas demais.

## 2. Qual modelo? Os testes do multiplicador de Lagrange

Os dois casos acima correspondem a dois modelos:

- **defasagem espacial** (*spatial lag*, SAR): $y = \\rho Wy + X\\beta + \\varepsilon$;
- **erro espacial** (*spatial error*, SEM): $y = X\\beta + u$, com $u = \\lambda Wu + \\varepsilon$.

Os testes do multiplicador de Lagrange (LM), calculados sobre o MQO, indicam qual deles os dados pedem. A regra usual (Anselin, 2005) tem quatro ramos: se nenhum LM simples for significativo, fique com o MQO; se só um for, ajuste esse modelo; se os dois forem, olhe as versões **robustas** e fique com o modelo cujo teste robusto continua significativo; se os dois robustos continuarem significativos, nenhum dos dois basta, e o candidato é um modelo com mais termos, como o de **Durbin espacial**."""))

cells.append(code("""inicio = mqo.summary.find("DIAGNOSTICS FOR SPATIAL DEPENDENCE")
print(mqo.summary[inicio:mqo.summary.find("END OF REPORT")])"""))

cells.append(md("""✏️ **Pergunta 1.** Em que ramo da regra estamos? Qual dos dois robustos é o maior?

## 3. O modelo de defasagem espacial e os impactos

Como *y* aparece dos dois lados da equação, o MQO não serve: o `ML_Lag` estima o modelo por máxima verossimilhança.

O coeficiente β do modelo de defasagem **não** é o efeito de *x* sobre *y*. Aumentar *x* num município aumenta o seu *y*, que aumenta o *y* dos vizinhos, que volta para ele... O efeito completo é β vezes o multiplicador $(I - \\rho W)^{-1}$, e se resume em três **impactos** (LeSage e Pace, 2009):

- **direto:** o efeito de *x* de um município no próprio *y*, com a volta incluída (a média da diagonal do multiplicador);
- **total:** β / (1 − ρ), para *W* padronizada por linha;
- **indireto:** a diferença entre os dois, o que transborda para os vizinhos.

É o impacto total que se compara com a inclinação do MQO, nunca o β cru."""))

cells.append(code("""defasagem = spreg.ML_Lag(y, ma[["agro"]].values, w=w, name_y="log_pib_pc", name_x=["agro"])
rho, beta = defasagem.rho, defasagem.betas[1, 0]

n = len(ma)
multiplicador = np.linalg.inv(np.eye(n) - rho * w.full()[0])
direto = beta * np.trace(multiplicador) / n
total = beta / (1 - rho)
print(f"ρ = {rho:.3f}   β (cru) = {beta:.3f}")
print(f"impactos: direto {direto:.3f}   indireto {total - direto:.3f}   total {total:.3f}")
print(f"inclinação do MQO: {mqo.betas[1, 0]:.3f}")"""))

cells.append(md("""Com ρ perto de 0,6, o impacto total da agropecuária fica bem abaixo da inclinação do MQO: dentro desta especificação, o MQO exagera a associação. E mais da metade do total é **indireta**.

Por comparação, o modelo de erro espacial:"""))

cells.append(code("""erro = spreg.ML_Error(y, ma[["agro"]].values, w=w, name_y="log_pib_pc", name_x=["agro"])
z, p = erro.z_stat[1]
print(f"λ = {erro.lam:.3f}   agro = {erro.betas[1, 0]:.3f}   z = {z:.2f}   p = {p:.3f}")"""))

cells.append(md("""No modelo de erro, o coeficiente da agropecuária fica negativo, mas não se distingue de zero. Isso é sinal de que o modelo de erro é a especificação errada aqui, e não de que exista um efeito negativo. Os testes apontavam um passo além.

## 4. O modelo de Durbin espacial

O modelo de Durbin acrescenta a defasagem das **variáveis explicativas**, *WX*: a participação da agropecuária dos vizinhos. No `spreg`, é o `ML_Lag` com `slx_lags=1`. O teste de razão de verossimilhança (LR) compara os dois modelos ajustados: com um parâmetro a mais, um LR acima de 3,84 já é significativo a 5%."""))

cells.append(code("""durbin = spreg.ML_Lag(y, ma[["agro"]].values, w=w, slx_lags=1, spat_impacts="simple",
                      name_y="log_pib_pc", name_x=["agro"])
for nome, b, (z, p) in zip(durbin.name_x, durbin.betas.ravel(), durbin.z_stat):
    print(f"{nome:10s} {b:7.3f}   z = {z:6.2f}   p = {p:.4f}")
print(f"\\nLR, Durbin contra defasagem: {2 * (durbin.logll - defasagem.logll):.1f} (1 grau de liberdade)")"""))

cells.append(md("""Com a agropecuária dos vizinhos (`W_agro`) no modelo, a do próprio município fica **negativa**, e a dos vizinhos, fortemente positiva. O LR prefere o modelo de Durbin. Dá vontade de contar uma história geográfica: estar **cercado** de agronegócio conta, ser agrícola não. Antes de acreditar nela, duas conferências que todo analista faz.

## 5. Conferindo a história

### Municípios influentes

A **distância de Cook** mede o quanto o ajuste do MQO mudaria sem uma observação. Uma regra prática marca valores acima de 4/n."""))

cells.append(code("""ajuste = sm.OLS(ma["log_pib_pc"], sm.add_constant(ma[["agro"]])).fit()
cook = ajuste.get_influence().cooks_distance[0]
print(f"4/n = {4 / n:.3f}")
(ma.assign(cook=cook).nlargest(6, "cook")[["NM_MUN", "cook", "agro", "ind", "pib_pc"]]
   .round({"cook": 3, "agro": 2, "ind": 2, "pib_pc": 0}))"""))

cells.append(md("""Dois tipos de município lideram. Tasso Fragoso, Sambaíba e Alto Parnaíba são o padrão do agronegócio que o modelo descreve. Godofredo Viana e Santo Antônio dos Lopes quase não têm agropecuária e têm PIB per capita muito alto: a **indústria** responde por mais de 80% do valor adicionado deles (mineração e energia aparecem assim nas contas municipais). Um modelo só com a agropecuária não tem como explicá-los, e um termo espacial é exatamente onde esse sinal agrupado e não explicado vai parar.

### Uma variável que faltava

A participação da indústria vem da mesma tabela do IBGE. Veja o que muda quando ela entra:"""))

cells.append(code("""for colunas in (["agro"], ["agro", "ind"]):
    m = spreg.OLS(y, ma[colunas].values, w=w, spat_diag=True, name_x=colunas)
    d = spreg.ML_Lag(y, ma[colunas].values, w=w, slx_lags=1, name_y="log_pib_pc", name_x=colunas)
    print(f"variáveis {colunas}: R² do MQO = {m.r2:.2f}   I de Moran dos resíduos = {Moran(m.u.ravel(), w, permutations=0).I:.2f}")
    for nome, b, (z, p) in zip(d.name_x, d.betas.ravel(), d.z_stat):
        print(f"    {nome:10s} {b:7.3f}   p = {p:.3f}")"""))

cells.append(md("""Com a indústria no modelo, o R² do MQO sobe de cerca de 0,12 para 0,71, a agropecuária do próprio município volta a ser positiva e o efeito da agropecuária dos vizinhos cai à metade. O padrão "próprio negativo, vizinhos positivo" era, em boa parte, a indústria que faltava, aparecendo onde o modelo podia pô-la.

É a lição principal do encontro: **um termo espacial absorve qualquer coisa agrupada no espaço que as variáveis explicativas deixaram de fora.** Os testes disseram, corretamente, que faltava algo com forma espacial; não disseram o quê. Para isso foi preciso olhar as observações influentes e conhecer o lugar.

✏️ **Pergunta 2.** Rode a seção 2 de novo com `["agro", "ind"]`. Em que ramo da regra estamos agora?

## 6. O potencial do lab01: a regressão que vira modelo

No encontro 12, o modelo de mudança de uso da terra do LuccME decide **onde** o desmatamento acontece por um **potencial**: uma regressão linear da fração desmatada de cada célula sobre fatores como a distância às rodovias. O lab01 cobre o Acre com 6.574 células de 5 km × 5 km. A regressão abaixo é a do lab01, sobre o mapa de 2008: os coeficientes batem com os do script do LuccME (encontro 11 do curso de Modelagem Dinâmica Espacial)."""))

cells.append(code("""for extensao in ["shp", "dbf", "shx", "prj"]:     # um shapefile são vários arquivos na mesma pasta
    baixar_conferido(f"csAC.{extensao}")
acre = gpd.read_file(Path("dados") / "csAC.shp")
print(acre.crs, len(acre), "células")

VARIAVEIS = ["rodovias", "assentamen", "uc_us", "dist_riobr", "fertilidad"]
w_acre = Queen.from_dataframe(acre, use_index=False)
w_acre.transform = "r"
y_acre = acre[["d"]].astype(float).values
X_acre = acre[VARIAVEIS].astype(float).values

mqo_acre = spreg.OLS(y_acre, X_acre, w=w_acre, spat_diag=True, moran=True, name_y="d", name_x=VARIAVEIS)
print(f"R² = {mqo_acre.r2:.2f}   I de Moran dos resíduos = {mqo_acre.moran_res[0]:.2f}")

fig, eixos = plt.subplots(1, 2, figsize=(13, 4.5))
acre.plot(column="d", cmap="YlOrBr", legend=True, ax=eixos[0], legend_kwds={"shrink": 0.6})
eixos[0].set_title("fração desmatada em 2008")
acre.assign(r=mqo_acre.u.ravel()).plot(column="r", cmap="RdBu_r", vmin=-0.5, vmax=0.5, legend=True,
                                       ax=eixos[1], legend_kwds={"shrink": 0.6})
eixos[1].set_title("resíduos do MQO (vermelho: mais desmatado que o previsto)")
for ax in eixos:
    ax.set_axis_off()"""))

cells.append(md("""Os resíduos de células vizinhas de 5 km são quase iguais: o I de Moran deles é o mais alto que vimos no curso. Com essa dependência, cada célula não é uma observação independente, e os erros-padrão do MQO ficam pequenos demais. O modelo de erro espacial mostra quanto (com 6.574 células, o `method="LU"` usa matrizes esparsas e leva alguns segundos):"""))

cells.append(code("""erro_acre = spreg.ML_Error(y_acre, X_acre, w=w_acre, method="LU", name_y="d", name_x=VARIAVEIS)
print(f"λ = {erro_acre.lam:.2f}\\n")
pd.DataFrame({
    "MQO (lab01)": mqo_acre.betas.ravel(),
    "z do MQO": [z for z, p in mqo_acre.t_stat],
    "erro espacial": erro_acre.betas.ravel()[:-1],
    "z do erro espacial": [z for z, p in erro_acre.z_stat[:-1]],
}, index=["constante"] + VARIAVEIS).round({"z do MQO": 1, "z do erro espacial": 1})"""))

cells.append(md("""Três leituras:

- a **distância às rodovias** mantém o coeficiente quase igual, mas o seu z cai muito: o efeito existe, com menos certeza do que o MQO dizia;
- o coeficiente dos **assentamentos** cai à metade;
- a **fertilidade** perde o efeito: o coeficiente vai para perto de zero e deixa de ser significativo. No MQO, ela "explicava" parte de um padrão espacial que tem outras causas.

O LuccME usa o potencial para **ordenar** as células: onde ele é maior, o desmatamento vai primeiro. Não precisa dos valores-p, e pode ser bom em ordenar mesmo com coeficientes imprecisos. Mas quem escolhe as variáveis do potencial pelos valores-p do MQO, ou interpreta os coeficientes como efeitos, está sendo otimista demais. O encontro 13 volta ao lab01 para ver se o modelo acerta onde o desmatamento aconteceu.

✏️ **Pergunta 3.** A célula de 5 km é uma escolha. O que você espera que aconteça com o I de Moran dos resíduos se as células fossem de 25 km? E de 1 km?

## Para casa

1. No exemplo do Maranhão, troque a rainha pelos 6 vizinhos mais próximos (encontro 8) e refaça o modelo de Durbin com `["agro", "ind"]`. Os coeficientes mudam muito?
2. Ajuste o modelo de defasagem (`spreg.ML_Lag`, com `method="LU"`) ao lab01. Compare o seu ρ com o λ do modelo de erro. Por que o β cru da defasagem não se compara com o do MQO?
3. Escreva um parágrafo de métodos para o modelo final do Maranhão: variáveis, matriz de pesos, testes que levaram a ele, e o que ele **não** permite afirmar.

## Referências

ANSELIN, L. *Spatial Econometrics*: methods and models. Dordrecht: Kluwer, 1988.

ANSELIN, L. *Exploring Spatial Data with GeoDa*: a workbook. Urbana: University of Illinois, 2005. **(a conferir)**

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Cap. 13.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Encontro 11.

LESAGE, J.; PACE, R. K. *Introduction to Spatial Econometrics*. Boca Raton: CRC Press, 2009.

LAMBDAGEO. *luccme-goldens*: saídas de referência do LuccME. Versão 1.1.0. Zenodo, 2026. DOI: 10.5281/zenodo.23161342. **(a conferir)**"""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro09_regressao.ipynb")
