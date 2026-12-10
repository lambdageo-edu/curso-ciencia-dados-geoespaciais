# 3. Limpeza, exploração e reprodutibilidade

Estas notas acompanham o terceiro encontro. O dado são de novo os focos de calor do Maranhão, agora olhados com atenção: que problemas têm, o que a distribuição deles mostra e como garantir que outra pessoa chegue ao mesmo resultado. As referências completas estão no fim.

## 1. Por que olhar antes de calcular

Tukey (1977) chamou de **análise exploratória de dados** o trabalho de olhar os dados, com tabelas e gráficos simples, antes de ajustar qualquer modelo: para descobrir o que eles têm, e não só confirmar o que se espera. O exemplo clássico da necessidade disso é o quarteto de Anscombe (1973): quatro conjuntos de pontos com a mesma média, a mesma variância, a mesma correlação e a mesma reta de regressão, que no gráfico são completamente diferentes. Um resumo numérico pode esconder o que um gráfico mostra.

A exploração e a limpeza andam juntas. Cada problema encontrado (um tipo errado, um valor que falta, uma duplicata) exige uma decisão, e cada decisão muda o resultado. Por isso elas são feitas em código, e não à mão numa planilha: o código é o registro das decisões.

## 2. Os problemas mais comuns

| Problema | Exemplo de hoje | O que fazer |
| --- | --- | --- |
| **tipo errado** | a data e hora vêm como texto | converter (`pd.to_datetime`) e conferir |
| **valores ausentes** | 141 focos sem potência radiativa | descobrir por que faltam antes de decidir |
| **duplicatas** | o mesmo ponto detectado várias vezes | decidir o que é "uma observação" para a pergunta |
| **chaves incompatíveis** | nomes em maiúsculas numa tabela e não na outra | normalizar e conferir que todas as linhas casaram |
| **unidades e escalas misturadas** | a potência medida por sensores diferentes | separar os grupos antes de resumir |

## 3. Valores ausentes

Rubin (1976) distinguiu três situações, que hoje se chamam assim:

- **ausente completamente ao acaso** (MCAR): a falta não tem relação com nada; descartar as linhas incompletas só diminui a amostra;
- **ausente ao acaso** (MAR): a falta depende de outras variáveis observadas; descartar ou preencher sem levar isso em conta distorce o resultado;
- **ausente não ao acaso** (MNAR): a falta depende do próprio valor que falta.

No encontro 2, as colunas de setor do PIB faltavam em 2022 e 2023 por uma decisão de divulgação do IBGE: falta estrutural, que a documentação explica. Hoje, a potência radiativa do fogo (FRP, *fire radiative power*, a energia irradiada por unidade de tempo, proporcional à taxa de queima da vegetação; Wooster et al., 2005) falta em 141 focos, quase todos detectados à meia-noite e às 23h. A falta depende do horário, ou seja, provavelmente do satélite que fez a detecção: não é ao acaso. Preencher esses valores com a média, um atalho comum, inventaria potências que nenhum sensor mediu.

## 4. Distribuições e grupos

A primeira coisa a olhar numa variável numérica é a **distribuição**: um histograma, a média ao lado da mediana, os quartis. Quando a média fica muito acima da mediana, a distribuição é **assimétrica**, e poucos valores grandes puxam a média. Nesses casos a mediana e os quartis descrevem melhor o típico, e uma escala logarítmica mostra melhor a forma.

Às vezes a forma estranha tem outra causa: a variável mistura **grupos** diferentes. O BDQueimadas reúne detecções de satélites de órbita polar e geoestacionários (Setzer, Morelli e Souza, 2019), com sensores e resoluções diferentes. Na prática, você vai ver que a potência dos focos registrados em minutos múltiplos de 10 é cerca de dez vezes maior que a dos outros. A hipótese a conferir na documentação é que são sensores diferentes; se for isso, comparar potências entre eles não faz sentido, e resumir a variável inteira por uma média também não.

Para relações entre duas variáveis, o gráfico de dispersão vem antes de qualquer coeficiente (Anscombe, 1973). Quando a relação pode não ser linear ou há valores extremos, a **correlação de postos de Spearman**, que compara as ordens em vez dos valores, é menos sensível a eles que a de Pearson.

## 5. Reprodutibilidade dos dados e do ambiente

Uma análise é **reprodutível** quando outra pessoa, com os mesmos dados, o mesmo código e as mesmas condições, obtém o mesmo resultado (NASEM, 2019). Isso não acontece por acaso. Sandve et al. (2013) e Wilson et al. (2017) reúnem as práticas mínimas; quatro delas valem para todos os notebooks da disciplina:

1. **Nenhum passo manual.** Tudo, do download ao gráfico, está no código. Editar um CSV à mão quebra a cadeia.
2. **Dados com origem e identidade.** Baixe de um endereço fixo (um *commit*, uma versão com DOI) e confira o **hash** do arquivo: uma "impressão digital" de 64 caracteres (SHA-256) que muda se um único byte mudar. Se o hash não bater, o dado não é o mesmo, e o notebook deve parar.
3. **Ambiente registrado.** As versões do Python e das bibliotecas ficam fixadas num arquivo (`requirements.txt`) e são impressas no notebook. A mesma conta pode dar resultados diferentes em versões diferentes.
4. **Aleatoriedade com semente.** Quando o código sorteia algo (o modelo de fogo do encontro 1, por exemplo), a **semente** do gerador de números aleatórios é fixada e registrada; com ela, o sorteio se repete.

Os encontros 10 a 13 acrescentam o registro de cada execução de um modelo, que o DisSModel faz sozinho.

## 6. Prática

Abra o [notebook do encontro 3](../notebooks/encontro03_limpeza_exploracao.ipynb) no Colab. Ele segue a ordem destas notas: baixa os dados conferindo o hash, limpa os quatro problemas da tabela da seção 2, explora a potência radiativa e a relação entre focos e economia dos municípios, e termina registrando o ambiente.

## Para casa

1. Procure na documentação do Programa Queimadas do INPE em que fuso horário está a coluna de data e hora e que satélites passam sobre o Maranhão perto das 4h, das 16h e das 23h. A hipótese dos dois grupos de sensores se confirma?
2. No notebook, refaça a comparação entre focos e participação da agropecuária usando só os focos do grupo "outros minutos". O coeficiente muda?
3. Escreva um parágrafo com as decisões de limpeza que você tomou e por quê, no formato de uma seção de métodos.

## Leitura de apoio

- Costa (2026a), caps. 4 e 5.
- McKinney (2022), cap. 7 (limpeza e preparação de dados).
- Wilson et al. (2017), seções "Data management" e "Software".
- Sandve et al. (2013).

## Referências

ANSCOMBE, F. J. Graphs in statistical analysis. *The American Statistician*, v. 27, n. 1, p. 17–21, 1973. DOI: 10.1080/00031305.1973.10478966.

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

McKINNEY, W. *Python for Data Analysis*: data wrangling with pandas, NumPy, and Jupyter. 3. ed. Sebastopol: O'Reilly, 2022. Versão aberta: <https://wesmckinney.com/book>.

NATIONAL ACADEMIES OF SCIENCES, ENGINEERING, AND MEDICINE (NASEM). *Reproducibility and Replicability in Science*. Washington: The National Academies Press, 2019. DOI: 10.17226/25303.

RUBIN, D. B. Inference and missing data. *Biometrika*, v. 63, n. 3, p. 581–592, 1976. DOI: 10.1093/biomet/63.3.581.

SANDVE, G. K.; NEKRUTENKO, A.; TAYLOR, J.; HOVIG, E. Ten simple rules for reproducible computational research. *PLOS Computational Biology*, v. 9, n. 10, e1003285, 2013. DOI: 10.1371/journal.pcbi.1003285.

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.

TUKEY, J. W. *Exploratory Data Analysis*. Reading: Addison-Wesley, 1977.

WILSON, G.; BRYAN, J.; CRANSTON, K.; KITZES, J.; NEDERBRAGT, L.; TEAL, T. K. Good enough practices in scientific computing. *PLOS Computational Biology*, v. 13, n. 6, e1005510, 2017. DOI: 10.1371/journal.pcbi.1005510.

WOOSTER, M. J.; ROBERTS, G.; PERRY, G. L. W.; KAUFMAN, Y. J. Retrieval of biomass combustion rates and totals from fire radiative power observations: FRP derivation and calibration relationships between biomass consumption and fire radiative energy release. *Journal of Geophysical Research*, v. 110, D24311, 2005. DOI: 10.1029/2005JD006318.
