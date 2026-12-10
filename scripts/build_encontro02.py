"""Gera o notebook do encontro 2: Python do zero e pandas com o PIB dos municípios do Maranhão."""
import sys
import nbformat as nbf
from colab import selo

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell


def erro(src):
    """Célula que mostra um erro de propósito."""
    c = code(src)
    c.metadata["tags"] = ["raises-exception"]
    return c


LIVRO = ("https://raw.githubusercontent.com/LambdaGeo/geospatial-modeling-python/"
         "893b27046bdfac620eaaad14926fe2c3897d681b/docs/part2/")
NOMES = ("https://raw.githubusercontent.com/kelvins/municipios-brasileiros/"
         "503e2f70bbf1b4b7ec0b1f68b09086ccc38fe861/csv/municipios.csv")

cells = []

cells.append(md("""# Encontro 2 — Python e pandas

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro02_python_pandas") + """

A **Parte 1** apresenta o Python para quem nunca programou: células, variáveis, listas, laços, funções e mensagens de erro. A **Parte 2** usa o pandas, a biblioteca de tabelas do Python (McKinney, 2010), para responder a duas perguntas sobre os 217 municípios do Maranhão:

1. quais têm o maior e o menor PIB per capita, e por quê?
2. a economia do estado está ficando mais ou menos concentrada na capital?

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

# ---------------------------------------------------------------- Parte 1
cells.append(md("""# Parte 1 — Python

## 1. Células

Um notebook é uma sequência de **células** de texto (como esta) e de código. Para rodar uma célula de código, clique nela e aperte **Shift + Enter**. A última linha de uma célula é mostrada automaticamente."""))

cells.append(code("""2 + 3"""))

cells.append(md("""As operações usuais são `+`, `-`, `*`, `/` e `**` (potência). O texto depois de `#` é um **comentário**: o Python ignora."""))

cells.append(code("""583.063 * 100     # área de São Luís em km², convertida em hectares"""))

cells.append(md("""## 2. Variáveis e tipos

Uma **variável** guarda um valor com um nome. O sinal `=` quer dizer "guarde", não "é igual". Cada valor tem um **tipo**: inteiro (`int`), decimal (`float`, com **ponto**), texto (`str`, entre aspas) ou lógico (`bool`: `True` ou `False`)."""))

cells.append(code("""municipio = "São Luís"
ano = 2022
area_km2 = 583.063        # malha municipal do IBGE
capital = True

print(type(municipio), type(ano), type(area_km2), type(capital))"""))

cells.append(md("""Uma *f-string* monta frases com valores: um `f` antes das aspas e os nomes entre chaves. Depois dos dois-pontos vem o formato: `,.0f` separa os milhares e não mostra decimais."""))

cells.append(code("""populacao = 1_084_310       # estimativa do IBGE para 2021 (a mesma da Parte 2); o _ separa os milhares
densidade = populacao / area_km2
print(f"{municipio} tem {densidade:,.0f} habitantes por km²")"""))

cells.append(md("""🔧 Troque a população por outro valor e rode de novo.

**A ordem importa.** O notebook lembra o que foi rodado, na ordem em que foi rodado, e não na ordem da página. Se você mudar `populacao` numa célula mais abaixo e voltar aqui, o valor usado será o último. Para recomeçar do zero: *Ambiente de execução → Reiniciar e executar tudo*."""))

cells.append(md("""## 3. Listas e laços

Uma **lista** guarda vários valores em ordem, entre colchetes. A contagem das posições começa em **0**."""))

cells.append(code("""anos = [2019, 2020, 2021, 2022, 2023]
focos = [16_400, 19_900, 16_700, 13_800, 15_200]    # focos de calor no estado (valores de exemplo)

print(len(anos), "anos; o primeiro é", anos[0], "e o último é", anos[-1])
print("total:", sum(focos), "| maior:", max(focos))"""))

cells.append(md("""Um laço `for` repete um bloco para cada valor de uma sequência. O bloco repetido é o que está **recuado** depois dos dois-pontos. `zip` anda por duas listas juntas."""))

cells.append(code("""for a, f in zip(anos, focos):
    if f > 16_000:
        print(a, f, "acima de 16 mil")
    else:
        print(a, f)"""))

cells.append(md("""✏️ **Pergunta 1.** Por que `focos[2021]` não dá o número de focos de 2021? Que expressão dá?"""))

cells.append(code("""# sua resposta aqui
"""))

cells.append(md("""O laço também serve para repetir uma regra passo a passo, como num modelo: a cada volta, o valor do ano seguinte é calculado a partir do atual. É o esqueleto dos modelos dinâmicos dos encontros 10 a 13."""))

cells.append(code("""populacao = 1_084_310
taxa = 0.01                  # 🔧 crescimento por ano
for ano in range(2021, 2031):
    populacao = populacao * (1 + taxa)
print(f"Em 2031: {populacao:,.0f} habitantes")"""))

cells.append(md("""## 4. Funções

Uma conta que vai ser repetida com valores diferentes vira uma **função**: um bloco com nome, que recebe valores (os parâmetros) e devolve um resultado com `return`."""))

cells.append(code("""def densidade(populacao, area_km2):
    \"\"\"Habitantes por km².\"\"\"
    return populacao / area_km2


print(densidade(1_084_310, 583.063))     # São Luís, 2021
print(densidade(1_084_310, 583.063 * 2)) # 🔧 a mesma população no dobro da área"""))

cells.append(md("""## 5. Ler mensagens de erro

Errar faz parte. A **última linha** do erro diz o tipo e o motivo; as de cima mostram onde aconteceu. As células abaixo erram de propósito."""))

cells.append(erro("""print(populaçao)      # escrito errado"""))
cells.append(erro("""ano = "2024"
ano + 1               # texto + número"""))
cells.append(erro("""anos[10]              # a lista tem 5 valores"""))

cells.append(md("""| Erro | Em português | O que conferir |
| --- | --- | --- |
| `NameError` | nome não definido | a digitação; se a célula que cria o nome foi rodada |
| `TypeError` | tipo errado na operação | se o valor é texto (`"2024"`) ou número (`2024`) |
| `IndexError` | posição fora da lista | o tamanho da lista (`len`) e que a contagem começa em 0 |
| `KeyError` | coluna ou chave inexistente | o nome exato da coluna, com maiúsculas e acentos |"""))

# ---------------------------------------------------------------- Parte 2
cells.append(md("""# Parte 2 — pandas

## 6. Ler as tabelas

Três tabelas, todas lidas de versões fixas no GitHub, para que o resultado seja o mesmo para todos:

| Tabela | O que tem | Fonte |
| --- | --- | --- |
| `pib` | PIB e valor adicionado por setor, por município e ano, 2002–2023, em reais correntes | IBGE, PIB dos Municípios, via livro *Geospatial Modeling with Python* |
| `pop` | população por município e ano | IBGE, via o mesmo livro |
| `municipios` | nome, coordenadas da sede e se é capital, para todos os municípios do país | lista pública de municípios (Kelvins, 2025) |

`import ... as pd` traz o pandas com o apelido `pd`."""))

cells.append(code(f"""import pandas as pd
import matplotlib.pyplot as plt

pib = pd.read_csv("{LIVRO}pib_municipios_ma.csv")
pop = pd.read_csv("{LIVRO}populacao_municipios_ma.csv")
municipios = pd.read_csv("{NOMES}")

pib.head()"""))

cells.append(md("""## 7. Inspecionar

Antes de qualquer conta: quantas linhas e colunas (`shape`), de que tipo é cada coluna (`dtypes`) e quantos valores faltam em cada uma."""))

cells.append(code("""print(pib.shape, pop.shape, municipios.shape)
pib.isna().sum()"""))

cells.append(md("""As colunas de setor (`va_agropecuaria`, `va_industria`...) têm 434 valores ausentes, que o pandas mostra como `NaN`. Em que anos?"""))

cells.append(code("""pib[pib["va"].isna()]["ano"].value_counts()"""))

cells.append(md("""São 217 municípios × 2 anos. Não é erro da tabela: o IBGE divulgou 2022 e 2023 só com o PIB, sem a divisão por setor, por causa da mudança de ano-base das contas nacionais, e recomenda cautela ao comparar esses dois anos com o resto da série (IBGE, 2025). **Ler a documentação da fonte é parte da análise.** O encontro 3 trata de valores ausentes."""))

cells.append(md("""## 8. Filtrar e selecionar

`municipios` tem o país inteiro. Para ficar com o Maranhão, filtramos as linhas cujo código da UF é 21. A expressão entre colchetes produz uma coluna de `True` e `False` (uma **máscara**), e o pandas mantém as linhas com `True`. Depois, selecionamos só as colunas que interessam."""))

cells.append(code("""mascara = municipios["codigo_uf"] == 21
print(mascara.sum(), "valores True em", len(mascara), "linhas")

ma = municipios[municipios["codigo_uf"] == 21][["codigo_ibge", "nome", "capital"]]
print(len(ma), "municípios no Maranhão")
ma.head()"""))

cells.append(md("""## 9. Juntar

O PIB e a população estão em tabelas separadas, com a mesma **chave**: o par código do município e ano. `merge` junta as linhas que têm a mesma chave. Depois juntamos os nomes, cuja chave tem outro nome de coluna (`codigo_ibge`).

**Sempre confira o número de linhas depois de juntar.** Uma junção que perde ou duplica linhas não dá erro: dá um resultado errado em silêncio."""))

cells.append(code("""dados = pib.merge(pop, on=["id_municipio", "ano"])
print("depois de juntar a população:", len(dados), "linhas (o PIB tinha", len(pib), ")")

dados = dados.merge(ma, left_on="id_municipio", right_on="codigo_ibge")
print("depois de juntar os nomes:   ", len(dados), "linhas")"""))

cells.append(md("""## 10. Criar uma coluna

Uma operação entre colunas é feita **linha a linha**, de uma vez, sem laço."""))

cells.append(code("""dados["pib_pc"] = dados["pib"] / dados["populacao"]
dados[["nome", "ano", "pib", "populacao", "pib_pc"]].head()"""))

cells.append(md("""## 11. Pergunta 1: quem tem o maior e o menor PIB per capita?

Filtramos um ano e ordenamos. Usamos 2021, o último ano com a divisão por setor."""))

cells.append(code("""ANO = 2021     # 🔧 experimente 2002 ou 2010

ano = dados[dados["ano"] == ANO].sort_values("pib_pc", ascending=False)
ano[["nome", "populacao", "pib_pc"]].head(10)"""))

cells.append(code("""ano[["nome", "populacao", "pib_pc"]].tail(5)"""))

cells.append(md("""A diferença entre o primeiro e o último passa de 40 vezes. Para entender os primeiros, olhamos de onde vem o valor produzido: a participação de cada setor no valor adicionado (`va`)."""))

cells.append(code("""for setor in ["va_agropecuaria", "va_industria", "va_servicos", "va_adespss"]:
    ano["parte_" + setor[3:]] = ano[setor] / ano["va"]

ano[["nome", "pib_pc", "parte_agropecuaria", "parte_industria", "parte_servicos", "parte_adespss"]].head(5).round(2)"""))

cells.append(md("""✏️ **Pergunta 2.** O que puxa o PIB per capita dos três primeiros? (Pesquise o que há em Tasso Fragoso, Godofredo Viana e Santo Antônio dos Lopes.) Por que PIB per capita alto não quer dizer que quem mora no município tenha renda alta?

E os municípios com menor PIB per capita: de que setor vem a maior parte do valor? (`adespss` é administração, defesa, educação, saúde públicas e seguridade social.)"""))

cells.append(code("""ano[["nome", "pib_pc", "parte_agropecuaria", "parte_industria", "parte_servicos", "parte_adespss"]].tail(5).round(2)"""))

cells.append(md("""## 12. Pergunta 2: a economia está se concentrando na capital?

`groupby` divide a tabela em grupos e aplica uma conta a cada um. Aqui, somamos o PIB por ano e por "capital ou não", e calculamos a fração que cabe à capital."""))

cells.append(code("""por_grupo = dados.groupby(["ano", "capital"])["pib"].sum().unstack()
por_grupo.columns = ["interior", "capital"]
por_grupo["parte_capital"] = por_grupo["capital"] / (por_grupo["capital"] + por_grupo["interior"])
por_grupo.loc[[2002, 2010, 2021, 2023]]"""))

cells.append(code("""fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(por_grupo.index, por_grupo["parte_capital"] * 100, "o-")
ax.axvspan(2021.5, 2023.5, color="0.9")
ax.text(2021.7, por_grupo["parte_capital"].max() * 100 - 1, "2022–23:\\nusar com\\nressalva", fontsize=8)
ax.set_xlabel("ano")
ax.set_ylabel("% do PIB do estado")
ax.set_title("Participação de São Luís no PIB do Maranhão");"""))

cells.append(md("""✏️ **Pergunta 3.** A economia do Maranhão ficou mais ou menos concentrada na capital entre 2002 e 2023? Em que período a tendência mudou? Lembre que este é o PIB **total**: a população do interior também cresceu.

## 13. O estado inteiro, ano a ano

Por fim, o PIB per capita do estado: soma do PIB dividida pela soma da população, por ano."""))

cells.append(code("""estado = dados.groupby("ano")[["pib", "populacao"]].sum()
estado["pib_pc"] = estado["pib"] / estado["populacao"]

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(estado.index, estado["pib_pc"], "o-")
ax.set_xlabel("ano"); ax.set_ylabel("R$ por habitante (preços correntes)")
ax.set_title("PIB per capita do Maranhão");"""))

cells.append(md("""✏️ **Pergunta 4.** O PIB per capita do estado foi multiplicado por cerca de 8 entre 2002 e 2023. Isso quer dizer que a economia cresceu 8 vezes? O que falta descontar?

## Para casa

1. Para 2021, calcule a participação da agropecuária no valor adicionado de cada município e liste os dez mais agropecuários.
2. Compare essa lista com a dos dez maiores PIB per capita. Quantos municípios aparecem nas duas?
3. Escreva um parágrafo: o que a comparação diz sobre a economia do sul do Maranhão?

Entregue o notebook rodando do começo ao fim (*Reiniciar e executar tudo*).

## Referências

IBGE. *Produto Interno Bruto dos Municípios: 2022–2023*. Rio de Janeiro: IBGE, 2025.

KELVINS. *Municípios brasileiros*. GitHub, 2025. Disponível em: <https://github.com/kelvins/municipios-brasileiros>. Commit 503e2f7.

McKINNEY, W. Data structures for statistical computing in Python. In: PYTHON IN SCIENCE CONFERENCE, 9., 2010, Austin. *Proceedings* [...]. 2010. p. 56–61. DOI: 10.25080/Majora-92bf1922-00a."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro02_python_pandas.ipynb")
