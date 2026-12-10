# 2. Python e pandas

Estas notas acompanham o segundo encontro. A primeira metade da prática apresenta o Python para quem nunca programou; a segunda usa o pandas para responder a uma pergunta sobre a economia dos municípios do Maranhão. As referências completas estão no fim.

## 1. Por que um notebook

Um **notebook** Jupyter é um documento que mistura texto, código e o resultado do código: tabelas, números, gráficos. Kluyver et al. (2016) o descrevem como um formato de publicação para fluxos de trabalho computacionais reprodutíveis: quem recebe o notebook lê a explicação, vê o código que produziu cada número e pode rodá-lo de novo. É o formato de todas as práticas da disciplina.

Duas regras do notebook evitam a maior parte das confusões no começo:

- o que vale é a **ordem em que as células foram rodadas**, não a ordem em que aparecem na página;
- para recomeçar do zero, use *Reiniciar e executar tudo* (no Colab, *Ambiente de execução → Reiniciar e executar tudo*). Um notebook só está pronto quando roda inteiro dessa forma.

## 2. O mínimo de Python

A prática cobre, nesta ordem, o que vamos usar em toda a disciplina:

| Conceito | Para quê | Exemplo |
| --- | --- | --- |
| **variável** | dar nome a um valor | `area_km2 = 583.063` |
| **tipo** | saber o que o valor é: inteiro, decimal, texto, lógico | `int`, `float`, `str`, `bool` |
| **lista** | guardar vários valores em ordem | `anos = [2020, 2021, 2022]` |
| **laço** (`for`) | repetir uma conta para cada valor | `for ano in anos: ...` |
| **função** (`def`) | dar nome a um procedimento e reaproveitá-lo | `def densidade(pop, area): ...` |
| **biblioteca** (`import`) | usar código escrito por outros | `import pandas as pd` |

O laço que repete uma regra a cada passo é, aliás, o esqueleto dos modelos dinâmicos dos encontros 10 a 13: um estado, uma regra que o atualiza e um laço que aplica a regra ano após ano.

O ecossistema científico do Python se apoia em poucas bibliotecas de base. O **NumPy** dá ao Python matrizes de números e operações sobre elas inteiras de uma vez, e é a fundação sobre a qual o resto foi construído (Harris et al., 2020). O **pandas** acrescenta tabelas com colunas de tipos diferentes, rótulos e operações de banco de dados (McKinney, 2010). O **Matplotlib** faz os gráficos (Hunter, 2007).

## 3. Tabelas arrumadas

A estrutura central do pandas é o **DataFrame**: uma tabela em que cada coluna tem um nome e um tipo. Wickham (2014) chama de **dados arrumados** (*tidy data*) a organização em que cada variável é uma coluna, cada observação é uma linha e cada tipo de unidade observada é uma tabela. As tabelas de hoje estão nesse formato: uma linha por município e ano, com o PIB numa coluna e a população em outra tabela.

Quase toda análise de tabelas é uma combinação de poucas operações:

| Operação | Pergunta | pandas |
| --- | --- | --- |
| ler | o que tem no arquivo? | `pd.read_csv` |
| inspecionar | quantas linhas, que colunas, que tipos? | `.shape`, `.head()`, `.dtypes`, `.describe()` |
| selecionar | quais colunas me interessam? | `df[["a", "b"]]` |
| filtrar | quais linhas me interessam? | `df[df["ano"] == 2021]` |
| juntar | como cruzar duas tabelas pela mesma chave? | `df.merge(outra, on="chave")` |
| criar | que variável nova eu preciso? | `df["pib_pc"] = df["pib"] / df["populacao"]` |
| agrupar | qual o total ou a média por grupo? | `df.groupby("ano")["pib"].sum()` |
| ordenar | quais são os maiores e os menores? | `df.sort_values("pib_pc")` |

Juntar tabelas é onde mais se erra. Antes de um `merge`, confira se a chave tem o mesmo tipo e o mesmo significado nas duas tabelas; depois, confira se o número de linhas é o esperado. Uma junção que perde ou duplica linhas não dá erro: dá um resultado errado em silêncio.

## 4. O dado de hoje: o PIB dos municípios

O **Produto Interno Bruto dos Municípios** é estimado pelo IBGE, em parceria com os órgãos estaduais de estatística, para todos os municípios do país, com série desde 2002 (IBGE, 2025). A tabela que usamos traz o PIB e o valor adicionado por setor (agropecuária, indústria, serviços e administração pública) dos 217 municípios do Maranhão, de 2002 a 2023, e vem do livro *Geospatial Modeling with Python* (Costa, 2026a). A população está numa segunda tabela, e o nome dos municípios numa terceira, uma lista pública dos municípios brasileiros com o código do IBGE (Kelvins, 2025).

Três cuidados antes de interpretar:

- **Preços correntes.** Os valores estão em reais de cada ano, sem descontar a inflação. Comparar o PIB de 2002 com o de 2023 diretamente mistura crescimento real e aumento de preços.
- **PIB per capita não é renda.** É o valor produzido no município dividido pela população. Um município com uma grande fazenda, mina ou usina tem PIB per capita alto mesmo que a renda de quem mora lá seja baixa, porque o lucro dessa produção pode ir para fora. A prática mostra exemplos no Maranhão.
- **2022 e 2023 são diferentes.** O IBGE divulgou esses dois anos só com o PIB e o PIB per capita, sem a abertura do valor adicionado por setor, por causa da mudança de ano-base das contas nacionais; os dados desses anos devem ser usados com ressalva na série 2002–2023 e serão reapresentados na nova série (IBGE, 2025). Na tabela, isso aparece como valores ausentes (`NaN`) nas colunas de setor. O encontro 3 trata de valores ausentes.

## 5. Prática

Abra o [notebook do encontro 2](../notebooks/encontro02_python_pandas.ipynb) no Colab. A Parte 1 (Python) leva cerca de 40 minutos; a Parte 2 (pandas) responde a duas perguntas:

1. Quais municípios do Maranhão têm o maior e o menor PIB per capita, e por quê?
2. A economia do estado está ficando mais ou menos concentrada na capital?

## Para casa

No fim do notebook há três exercícios: calcular a participação da agropecuária no valor adicionado de cada município em 2021, comparar a lista dos dez mais agropecuários com a dos dez maiores PIB per capita, e escrever um parágrafo sobre o que a comparação mostra. Entregue o notebook rodando do começo ao fim.

## Leitura de apoio

- McKinney (2022), caps. 2, 3 e 5 (Python, estruturas de dados e pandas), e caps. 8 e 10 (junção e agrupamento). A edição tem versão aberta na web.
- Costa (2026a), caps. 2 e 3.
- Wickham (2014).

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

HARRIS, C. R. et al. Array programming with NumPy. *Nature*, v. 585, n. 7825, p. 357–362, 2020. DOI: 10.1038/s41586-020-2649-2.

HUNTER, J. D. Matplotlib: a 2D graphics environment. *Computing in Science & Engineering*, v. 9, n. 3, p. 90–95, 2007. DOI: 10.1109/MCSE.2007.55.

IBGE. *Produto Interno Bruto dos Municípios: 2022–2023*. Rio de Janeiro: IBGE, 2025. Disponível em: <https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html>.

KELVINS. *Municípios brasileiros*: base de dados com os municípios do Brasil e o código do IBGE. GitHub, 2025. Disponível em: <https://github.com/kelvins/municipios-brasileiros>. Commit 503e2f7.

KLUYVER, T. et al. Jupyter Notebooks: a publishing format for reproducible computational workflows. In: LOIZIDES, F.; SCHMIDT, B. (ed.). *Positioning and Power in Academic Publishing: Players, Agents and Agendas*. Amsterdam: IOS Press, 2016. p. 87–90. DOI: 10.3233/978-1-61499-649-1-87.

McKINNEY, W. Data structures for statistical computing in Python. In: PYTHON IN SCIENCE CONFERENCE, 9., 2010, Austin. *Proceedings* [...]. 2010. p. 56–61. DOI: 10.25080/Majora-92bf1922-00a.

McKINNEY, W. *Python for Data Analysis*: data wrangling with pandas, NumPy, and Jupyter. 3. ed. Sebastopol: O'Reilly, 2022. Versão aberta: <https://wesmckinney.com/book>.

WICKHAM, H. Tidy data. *Journal of Statistical Software*, v. 59, n. 10, p. 1–23, 2014. DOI: 10.18637/jss.v059.i10.
