# 9. Regressão espacial

Estas notas acompanham o nono encontro, que fecha o bloco de análise espacial e abre o de modelagem. No encontro 8 medimos a autocorrelação de uma variável; hoje vemos o que ela faz com uma regressão. São dois exemplos: o PIB per capita dos municípios do Maranhão em 2021, e a fração desmatada nas células do Acre, do lab01 do LuccME. O segundo é a regressão que vira o **potencial** do modelo de mudança de uso da terra do encontro 12. As referências completas estão no fim.

## 1. O que a regressão comum supõe

A regressão linear por **mínimos quadrados ordinários** (MQO) escolhe os coeficientes β que deixam a reta (ou o plano) o mais perto possível dos dados. Ela devolve, para cada β, um erro-padrão e um valor-p, e um R² que diz quanto da variação de *y* as variáveis explicam. Tudo isso supõe que os **erros são independentes** uns dos outros.

Em dados geográficos essa hipótese raramente vale. O que o modelo não explica num município (infraestrutura, solo, história, uma grande empresa) tende a parecer com o que não explica nos vizinhos. O diagnóstico é o do encontro 8, aplicado aos **resíduos**: se o I de Moran dos resíduos é significativo, o modelo deixou de fora alguma coisa com forma espacial (Costa, 2026a, cap. 13).

No Maranhão, a participação da agropecuária explica cerca de 12% da variação do log do PIB per capita, e o I de Moran dos resíduos é 0,27 (p = 0,001). No Acre, as cinco variáveis do lab01 explicam 39% da fração desmatada, e o I dos resíduos é 0,70.

## 2. Dois modelos, duas histórias

A dependência nos resíduos tem duas explicações típicas, e cada uma leva a um modelo (Anselin, 1988):

| Modelo | Equação | História | O que acontece com o MQO |
|---|---|---|---|
| Defasagem espacial (SAR) | $y = \rho Wy + X\beta + \varepsilon$ | o próprio *y* transborda: o PIB de um município depende do PIB dos vizinhos | coeficientes **viesados** |
| Erro espacial (SEM) | $y = X\beta + u$, com $u = \lambda Wu + \varepsilon$ | só o que ficou de fora do modelo varia suavemente no espaço | coeficientes certos em média, **erros-padrão pequenos demais** |

Os dois são estimados por máxima verossimilhança (no `spreg`, `ML_Lag` e `ML_Error`), porque o MQO não dá conta de *y* ou *u* dos dois lados da equação.

### Qual escolher: os testes LM

Os testes do **multiplicador de Lagrange** (LM), calculados sobre o MQO, indicam o modelo. A regra usual (Anselin, 2005) tem quatro ramos:

1. nenhum LM simples significativo: fique com o MQO;
2. só um significativo: ajuste esse modelo;
3. os dois significativos: olhe as versões **robustas**, e fique com o modelo cujo teste robusto continua significativo;
4. os dois robustos significativos: nenhum dos dois basta. O candidato é um modelo com mais termos, como o de **Durbin espacial**, que acrescenta a defasagem das variáveis explicativas, *WX*.

O exemplo do Maranhão cai no quarto ramo.

## 3. Impactos: o β da defasagem não é o efeito

No modelo de defasagem, aumentar *x* num município aumenta o seu *y*, que aumenta o *y* dos vizinhos, que volta para ele. O efeito completo é β vezes o multiplicador $(I - \rho W)^{-1}$, e se resume em três **impactos** (LeSage e Pace, 2009):

- **direto:** o efeito de *x* de um município no próprio *y*, com a volta incluída;
- **total:** β / (1 − ρ), para *W* padronizada por linha;
- **indireto:** a diferença, o que transborda para os vizinhos.

É o impacto total que se compara com a inclinação do MQO. No Maranhão, com ρ ≈ 0,61, o β cru da agropecuária é 0,34, o impacto total é 0,88, e a inclinação do MQO é 1,37: o MQO exagera a associação, e mais da metade do impacto total é indireta.

## 4. Um termo espacial absorve o que faltou

O modelo de Durbin, sugerido pelos testes, conta uma história tentadora: a agropecuária do **próprio** município tem coeficiente negativo, e a dos **vizinhos**, fortemente positivo. Estar cercado de agronegócio contaria; ser agrícola, não.

Duas conferências desfazem a história:

- a **distância de Cook** mostra os municípios que mais pesam no ajuste. Além dos municípios da soja no sul (Tasso Fragoso, Sambaíba, Alto Parnaíba), aparecem Godofredo Viana e Santo Antônio dos Lopes, que quase não têm agropecuária e têm PIB per capita muito alto, com mais de 80% do valor adicionado na indústria;
- acrescentando a **participação da indústria**, o R² do MQO vai de 0,12 a 0,71, a agropecuária própria volta a ser positiva, e o efeito da dos vizinhos cai à metade.

A lição vale para todos os modelos espaciais do curso: **um termo espacial absorve qualquer coisa agrupada no espaço que as variáveis explicativas deixaram de fora.** Os testes dizem que falta algo com forma espacial, não o quê. Para saber o quê, é preciso olhar as observações influentes e conhecer o lugar.

## 5. O potencial do lab01

No LuccME, o **potencial** decide onde a mudança de uso acontece primeiro. No lab01 (Acre, 6.574 células de 5 km × 5 km), ele é uma regressão linear da fração desmatada em 2008 sobre a distância às rodovias, a presença de assentamentos e de unidades de conservação de uso sustentável, a distância a Rio Branco e a fertilidade do solo. Os coeficientes que ajustamos são os do script do lab01 (Costa, 2026c, encontro 11).

Com o I dos resíduos em 0,70, o modelo de erro espacial (λ ≈ 0,91) muda a leitura:

- a distância às rodovias mantém o coeficiente, mas o seu z cai de cerca de −19 para −4;
- o coeficiente dos assentamentos cai à metade;
- a fertilidade perde o efeito: o coeficiente vai para perto de zero e deixa de ser significativo.

Para **ordenar** as células, que é o uso do potencial no LuccME, valores-p não são necessários, e um potencial com coeficientes imprecisos pode ordenar bem. Mas escolher variáveis pelos valores-p do MQO, ou ler os coeficientes como efeitos, é otimismo. O encontro 13 volta ao lab01 para ver se o modelo acerta onde o desmatamento aconteceu.

## 6. Prática

Abra o [notebook do encontro 9](../notebooks/encontro09_regressao.ipynb) no Colab. Ele ajusta o MQO do PIB per capita do Maranhão e testa os resíduos, roda os testes LM, ajusta os modelos de defasagem (com os impactos), de erro e de Durbin, confere a história com a distância de Cook e a participação da indústria, e termina com o potencial do lab01 no MQO e no modelo de erro espacial.

## Para casa

1. No exemplo do Maranhão, troque a rainha pelos 6 vizinhos mais próximos e refaça o modelo de Durbin com a agropecuária e a indústria. Os coeficientes mudam muito?
2. Ajuste o modelo de defasagem ao lab01 e compare o seu ρ com o λ do modelo de erro.
3. Escreva um parágrafo de métodos para o modelo final do Maranhão: variáveis, matriz de pesos, testes que levaram a ele, e o que ele **não** permite afirmar.

## Leitura de apoio

- Costa (2026a), cap. 13.
- Costa (2026c), encontro 11, parte 1 (o potencial do lab01).
- Rey, Arribas-Bel e Wolf (2023), cap. 11 (regressão espacial).
- Druck et al. (2004), cap. 5 **(a conferir)**.

## Referências

ANSELIN, L. *Spatial Econometrics*: methods and models. Dordrecht: Kluwer, 1988. **(a conferir)**

ANSELIN, L. *Exploring Spatial Data with GeoDa*: a workbook. Urbana: University of Illinois, 2005. **(a conferir)**

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Disponível em: <https://lambdageo-edu.github.io/curso-modelagem-dinamica-espacial/>.

DRUCK, S.; CARVALHO, M. S.; CÂMARA, G.; MONTEIRO, A. M. V. (ed.). *Análise Espacial de Dados Geográficos*. Planaltina: Embrapa, 2004.

LAMBDAGEO. *luccme-goldens*: saídas de referência do LuccME. Versão 1.1.0. Zenodo, 2026. DOI: 10.5281/zenodo.23161342. **(a conferir)**

LESAGE, J.; PACE, R. K. *Introduction to Spatial Econometrics*. Boca Raton: CRC Press, 2009. **(a conferir)**

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.
