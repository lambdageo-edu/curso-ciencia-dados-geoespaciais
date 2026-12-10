"""Gera o notebook do encontro 3: limpeza, análise exploratória e reprodutibilidade, com os focos de calor do MA."""
import sys
import nbformat as nbf
from colab import selo

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell


def erro(src):
    c = code(src)
    c.metadata["tags"] = ["raises-exception"]
    return c


LIVRO = ("https://raw.githubusercontent.com/LambdaGeo/geospatial-modeling-python/"
         "893b27046bdfac620eaaad14926fe2c3897d681b/docs/part2/")
NOMES = ("https://raw.githubusercontent.com/kelvins/municipios-brasileiros/"
         "503e2f70bbf1b4b7ec0b1f68b09086ccc38fe861/csv/municipios.csv")

cells = []

cells.append(md("""# Encontro 3 — Limpeza, exploração e reprodutibilidade

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro03_limpeza_exploracao") + """

O dado é de novo a tabela de focos de calor do Maranhão do encontro 1, agora olhada com atenção. O notebook segue quatro passos:

1. **baixar conferindo**: o arquivo é mesmo o que esperamos?
2. **limpar**: tipos, valores ausentes, duplicatas e chaves de junção;
3. **explorar**: a distribuição da potência do fogo e a relação entre focos e economia;
4. **registrar o ambiente**: versões e semente.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("## 0. Preparação"))

cells.append(code("""import hashlib
import platform
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt"""))

cells.append(md("""## 1. Baixar conferindo

Um **hash** SHA-256 é uma "impressão digital" de um arquivo: 64 caracteres calculados a partir de todos os bytes. Se um único byte mudar, o hash muda inteiro. Veja com duas frases quase iguais:"""))

cells.append(code("""print(hashlib.sha256("focos de calor no Maranhao".encode()).hexdigest())
print(hashlib.sha256("focos de calor no Maranhão".encode()).hexdigest())   # só o acento mudou"""))

cells.append(md("""A função abaixo baixa um arquivo uma vez, guarda numa pasta `dados/` e confere o hash. Se o hash não for o esperado, ela **para o notebook** com um erro, em vez de seguir com um dado diferente. Os hashes esperados foram registrados quando este notebook foi escrito."""))

cells.append(code(f"""ARQUIVOS = {{
    "bdqueimadas_ma.csv": ("{LIVRO}bdqueimadas_ma.csv",
                           "f0413cf693d81ec8950e3edb858f3c1735216019aa65b387c739f981c4254dbf"),
    "pib_municipios_ma.csv": ("{LIVRO}pib_municipios_ma.csv",
                              "4f8b8b9ebae0d0a52cee669ec16980e5ef0ecd8eed72f07445f4a6c5e57837b2"),
    "municipios.csv": ("{NOMES}",
                       "22bd03d004361329f69ddfa3f6c99cd53012aa53972a172e10b141288ad0b1fe"),
}}


def baixar_conferido(nome):
    \"\"\"Baixa (uma vez) e confere o SHA-256; devolve o caminho local.\"\"\"
    url, esperado = ARQUIVOS[nome]
    caminho = Path("dados") / nome
    if not caminho.exists():
        caminho.parent.mkdir(exist_ok=True)
        caminho.write_bytes(urllib.request.urlopen(url).read())
    obtido = hashlib.sha256(caminho.read_bytes()).hexdigest()
    if obtido != esperado:
        raise ValueError(f"{{nome}}: hash diferente do esperado. O arquivo mudou; confira a fonte antes de continuar.")
    print(f"{{nome}}: ok ({{obtido[:12]}}...)")
    return caminho


focos = pd.read_csv(baixar_conferido("bdqueimadas_ma.csv"))
pib = pd.read_csv(baixar_conferido("pib_municipios_ma.csv"))
municipios = pd.read_csv(baixar_conferido("municipios.csv"))"""))

cells.append(md("""✏️ **Pergunta 1.** Por que conferir o hash, se o endereço já aponta para um *commit* fixo? Pense no que acontece se você trabalhar com uma cópia local que alguém editou, ou se a fonte for um site que troca o arquivo sem avisar."""))

cells.append(md("""## 2. Limpar

### 2.1 Tipos

Comece sempre pelos tipos das colunas."""))

cells.append(code("""focos.dtypes"""))

cells.append(md("""`DataHora` é texto. Com texto não dá para extrair a hora nem ordenar no tempo de forma confiável. `pd.to_datetime` converte, e o `format` diz exatamente como o texto está escrito: se alguma linha não seguir o formato, a conversão falha em vez de adivinhar."""))

cells.append(code("""focos["DataHora"] = pd.to_datetime(focos["DataHora"], format="%Y/%m/%d %H:%M:%S")
focos["hora"] = focos["DataHora"].dt.hour
focos["minuto"] = focos["DataHora"].dt.minute
print(focos["DataHora"].min(), "a", focos["DataHora"].max())"""))

cells.append(md("""### 2.2 Valores ausentes

Quantos faltam, e onde?"""))

cells.append(code("""focos.isna().sum()"""))

cells.append(md("""Só a potência radiativa do fogo (`FRP`, em megawatts) tem valores ausentes. A pergunta seguinte é **por que** faltam. Uma forma de investigar é ver se a falta depende de outra variável, como a hora da detecção:"""))

cells.append(code("""por_hora = focos.groupby("hora")["FRP"].agg(focos="size", sem_FRP=lambda s: s.isna().sum())
por_hora[por_hora["focos"] >= 15]"""))

cells.append(md("""Quase toda a falta está à meia-noite e às 23h. Não é ao acaso: a falta depende do horário, e provavelmente do satélite que passou nesse horário. Veja o que acontece com a média se preenchermos os ausentes com a média dos outros, um atalho comum:"""))

cells.append(code("""print(f"média sem os ausentes:        {focos['FRP'].mean():.1f} MW")
preenchido = focos["FRP"].fillna(focos["FRP"].mean())
print(f"média depois de preencher:     {preenchido.mean():.1f} MW")
print(f"desvio padrão sem os ausentes: {focos['FRP'].std():.1f}")
print(f"desvio padrão preenchido:      {preenchido.std():.1f}")"""))

cells.append(md("""A média não muda (por construção), mas a dispersão cai: o preenchimento inventou 141 valores idênticos que nenhum sensor mediu. **Decisão de hoje:** nas análises de potência, usamos só os focos que têm FRP e dizemos isso no texto.

✏️ **Pergunta 2.** Em que situação descartar as linhas com valor ausente distorceria a análise? (Pense na hora da detecção: se o fogo noturno for diferente do diurno...)"""))

cells.append(md("""### 2.3 Duplicatas

Não há linhas inteiramente repetidas. Mas há pontos com a **mesma coordenada** em horários diferentes:"""))

cells.append(code("""print("linhas idênticas:", focos.duplicated().sum())
por_ponto = focos.groupby(["Latitude", "Longitude"]).size()
print("coordenadas detectadas mais de uma vez:", (por_ponto > 1).sum())
print("a mais repetida aparece", por_ponto.max(), "vezes")
por_ponto.value_counts().sort_index()"""))

cells.append(md("""São duplicatas? Depende da pergunta. Se a pergunta é "quantas **detecções** os satélites fizeram", não. Se é "quantos **fogos** houve", sim: o mesmo fogo foi visto várias vezes. Um foco não é um incêndio; o encontro 7 trata disso com cuidado. **Decisão de hoje:** contamos detecções e dizemos isso.

### 2.4 Chaves de junção

Para cruzar os focos com o PIB, a chave é o nome do município. Mas os nomes estão escritos de formas diferentes nas duas tabelas:"""))

cells.append(code("""ma = municipios[municipios["codigo_uf"] == 21]
print(focos["Municipio"].iloc[0], "|", ma["nome"].iloc[0])

sem_par = set(focos["Municipio"]) - set(ma["nome"])
print(len(sem_par), "de", focos["Municipio"].nunique(), "nomes dos focos sem par na lista de municípios")"""))

cells.append(md("""Nenhum casa. Normalizamos os dois lados da mesma forma (maiúsculas, sem espaços nas pontas) e conferimos de novo. **A conferência depois da junção é obrigatória**: nomes que não casam somem em silêncio."""))

cells.append(code("""def normalizar(nome):
    return nome.strip().upper()


ma = ma.assign(chave=ma["nome"].map(normalizar))
focos["chave"] = focos["Municipio"].map(normalizar)

sem_par = set(focos["chave"]) - set(ma["chave"])
print(len(sem_par), "nomes sem par:", sorted(sem_par))"""))

cells.append(md("""Aqui bastou maiúsculas. Em outras fontes é comum precisar tirar acentos, trocar "D'" por "D" ou corrigir grafias antigas, e é por isso que **juntar por código do IBGE é sempre melhor que por nome**, quando as duas tabelas têm o código.

## 3. Explorar

### 3.1 A distribuição da potência"""))

cells.append(code("""frp = focos["FRP"].dropna()
print(f"média {frp.mean():.1f} MW | mediana {frp.median():.1f} MW | quartis {frp.quantile(0.25):.1f} e {frp.quantile(0.75):.1f}")

fig, eixos = plt.subplots(1, 2, figsize=(11, 3.5))
eixos[0].hist(frp, bins=50)
eixos[0].set_title("escala linear")
eixos[1].hist(frp, bins=np.logspace(np.log10(0.3), np.log10(600), 50))
eixos[1].set_xscale("log")
eixos[1].set_title("escala logarítmica")
for ax in eixos:
    ax.set_xlabel("FRP (MW)")
eixos[0].set_ylabel("focos");"""))

cells.append(md("""A média é mais de quatro vezes a mediana: a distribuição é muito assimétrica. Na escala logarítmica aparece outra coisa: **dois picos**. Uma distribuição com dois picos costuma ser a mistura de dois grupos. Que grupos?

### 3.2 Dois grupos escondidos

Os horários das detecções dão uma pista. Alguns focos são registrados em minutos "redondos" (00, 10, 20...) e outros em minutos quaisquer (16:37, 04:19...). Satélites geoestacionários fazem imagens em intervalos regulares; satélites de órbita polar passam em horários que variam. Separando por esse critério:"""))

cells.append(code("""focos["grupo"] = np.where(focos["minuto"] % 10 == 0, "minuto múltiplo de 10", "outros minutos")
focos.groupby("grupo")["FRP"].describe().round(1)"""))

cells.append(code("""fig, ax = plt.subplots(figsize=(8, 3.5))
bins = np.logspace(np.log10(0.3), np.log10(600), 50)
for grupo, dados in focos.groupby("grupo"):
    ax.hist(dados["FRP"].dropna(), bins=bins, alpha=0.6, label=grupo)
ax.set_xscale("log"); ax.set_xlabel("FRP (MW)"); ax.set_ylabel("focos"); ax.legend();"""))

cells.append(md("""Os dois picos são os dois grupos, com medianas que diferem em cerca de dez vezes. A hipótese é que sejam sensores diferentes, com pixels de tamanhos diferentes; ela precisa ser conferida na documentação do INPE (é o primeiro exercício para casa). Se for confirmada, **a média do FRP da tabela inteira não descreve nada**: mistura medidas que não são comparáveis.

✏️ **Pergunta 3.** Repare que os ausentes de FRP da seção 2.2 também se concentram em certos horários. O que isso sugere sobre os sensores?

### 3.3 Focos e economia

Por fim, uma relação entre duas variáveis: municípios mais agropecuários têm mais focos? Contamos os focos por município, juntamos com a participação da agropecuária no valor adicionado em 2021 (encontro 2) e olhamos o gráfico **antes** de qualquer coeficiente."""))

cells.append(code("""contagem = focos.groupby("chave").size().rename("focos")

p21 = pib[pib["ano"] == 2021].merge(ma, left_on="id_municipio", right_on="codigo_ibge")
p21["agro"] = p21["va_agropecuaria"] / p21["va"]
tabela = p21.merge(contagem, left_on="chave", right_index=True, how="left")
tabela["focos"] = tabela["focos"].fillna(0)     # municípios sem foco no período: zero, não ausente
print(len(tabela), "municípios;", (tabela["focos"] > 0).sum(), "com pelo menos um foco")

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(tabela["agro"], tabela["focos"], s=15, alpha=0.6)
for _, linha in tabela.nlargest(5, "focos").iterrows():
    ax.annotate(linha["nome"], (linha["agro"], linha["focos"]), fontsize=8)
ax.set_xlabel("participação da agropecuária no valor adicionado, 2021")
ax.set_ylabel("focos em 5 e 6 set. 2026");"""))

cells.append(md("""Repare no `fillna(0)` acima: aqui o ausente **tem** significado. Um município que não aparece na tabela de focos teve zero focos no período, e não um valor desconhecido. A mesma função, `fillna`, era errada na seção 2.2 e é certa aqui; o que decide é o porquê da falta."""))

cells.append(code("""print("Pearson: ", round(tabela["agro"].corr(tabela["focos"]), 2))
postos = tabela[["agro", "focos"]].rank()     # Spearman = Pearson calculado sobre as ordens
print("Spearman:", round(postos["agro"].corr(postos["focos"]), 2))"""))

cells.append(md("""✏️ **Pergunta 4.** A relação é fraca. Liste três razões, olhando para o próprio dado, pelas quais esta comparação é frágil. (Pistas: quantos dias de focos temos? Um município grande tem mais área para queimar? O ano do PIB e o dos focos é o mesmo? Um foco é um fogo?)

As duas primeiras razões voltam nos encontros 4 (contagem × taxa por área) e 7 (padrões de pontos).

## 4. Registrar o ambiente

Um resultado depende das versões do Python e das bibliotecas. Imprimir as versões no notebook deixa esse registro junto com o resultado:"""))

cells.append(code("""print("Python", platform.python_version())
for biblioteca in (np, pd, plt.matplotlib):
    print(biblioteca.__name__, biblioteca.__version__)"""))

cells.append(md("""Para fixar as versões, o projeto tem um `requirements.txt` com uma linha por biblioteca (`pandas==2.2.3`, por exemplo), e `pip install -r requirements.txt` instala exatamente aquelas.

Quando o código sorteia algo, a **semente** torna o sorteio repetível. Com a mesma semente, os mesmos números; sem ela, números diferentes a cada execução:"""))

cells.append(code("""SEMENTE = 42    # 🔧 troque e rode de novo

print(np.random.default_rng(SEMENTE).random(3))
print(np.random.default_rng(SEMENTE).random(3))   # igual à linha de cima
print(np.random.default_rng().random(3))           # sem semente: muda a cada execução"""))

cells.append(md("""## Checklist da disciplina

Todo notebook entregue, do exercício ao projeto, deve:

- [ ] rodar do começo ao fim com *Reiniciar e executar tudo*, sem nenhum passo manual;
- [ ] baixar os dados de endereços fixos e conferir o hash;
- [ ] imprimir as versões das bibliotecas, e fixá-las num `requirements.txt`;
- [ ] fixar e registrar a semente de qualquer sorteio;
- [ ] dizer, em texto, cada decisão de limpeza (o que foi descartado, preenchido ou juntado, e por quê).

## Para casa

1. Procure na documentação do Programa Queimadas do INPE em que fuso horário está a coluna de data e hora, e que satélites passam sobre o Maranhão perto das 4h, das 16h e das 23h. A hipótese dos dois grupos de sensores se confirma?
2. Refaça a seção 3.3 usando só os focos do grupo "outros minutos". O coeficiente muda?
3. Escreva um parágrafo com as decisões de limpeza deste notebook, no formato de uma seção de métodos.

## Referências

ANSCOMBE, F. J. Graphs in statistical analysis. *The American Statistician*, v. 27, n. 1, p. 17–21, 1973.

RUBIN, D. B. Inference and missing data. *Biometrika*, v. 63, n. 3, p. 581–592, 1976.

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.

TUKEY, J. W. *Exploratory Data Analysis*. Reading: Addison-Wesley, 1977.

WOOSTER, M. J. et al. Retrieval of biomass combustion rates and totals from fire radiative power observations. *Journal of Geophysical Research*, v. 110, D24311, 2005."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro03_limpeza_exploracao.ipynb")
