# 9. Regressão espacial

Estas notas acompanham o nono encontro, que fecha o bloco de análise espacial e abre o de modelagem. No encontro 8 medimos a autocorrelação de uma variável; hoje vemos o que ela faz com uma regressão. São dois exemplos: o PIB per capita dos municípios do Maranhão em 2021, e a fração desmatada nas células do Acre, do lab01 do LuccME, cuja regressão vira o **potencial** do modelo de mudança de uso da terra do encontro 12. O texto de referência é o [capítulo 13 do livro](https://lambdageo.github.io/geospatial-modeling-python/part2/ch13_regression/) (Costa, 2026a), em inglês, que explica cada modelo com o código completo. Aqui ficam as ideias e os números que o encontro cobra, e a prática. As referências completas estão no fim.

## O que levar deste encontro

- **A regressão comum supõe erros independentes.** Em dados geográficos, o que o modelo não explica num município tende a parecer com o que não explica nos vizinhos, e o diagnóstico é o I de Moran dos **resíduos** (encontro 8). No Maranhão, a participação da agropecuária explica cerca de 12% da variação do log do PIB per capita, e o I dos resíduos é 0,27 (p = 0,001). No Acre, as cinco variáveis do lab01 explicam 39% da fração desmatada, e o I dos resíduos é 0,70.
- **Duas histórias, dois modelos** (Anselin, 1988). Na defasagem espacial (SAR), $y = \rho Wy + X\beta + \varepsilon$, o próprio *y* transborda para os vizinhos, e os coeficientes do MQO ficam viesados. No erro espacial (SEM), $y = X\beta + u$ com $u = \lambda Wu + \varepsilon$, só o que ficou de fora varia no espaço, e o MQO dá erros-padrão pequenos demais. Os testes LM e as suas versões robustas indicam qual usar (Anselin, 2005); quando os dois robustos são significativos, como no Maranhão, o candidato é o modelo de **Durbin espacial**, que acrescenta *WX*.
- **O β da defasagem não é o efeito.** O que se compara com a inclinação do MQO é o **impacto total**, β / (1 − ρ) para *W* padronizada por linha, que soma o efeito direto e o que transborda (LeSage e Pace, 2009). No Maranhão, com ρ ≈ 0,61, o β cru da agropecuária é 0,34, o impacto total é 0,88 e a inclinação do MQO é 1,37: o MQO exagera a associação, e mais da metade do impacto total é indireta.
- **Um termo espacial absorve o que faltou.** O modelo de Durbin sugere que a agropecuária do próprio município pesa contra e a dos vizinhos, a favor. A distância de Cook mostra, entre os municípios mais influentes, Godofredo Viana e Santo Antônio dos Lopes, com mais de 80% do valor adicionado na indústria; acrescentando a participação da indústria, o R² vai de 0,12 a 0,71 e a história se desfaz. Os testes dizem que falta algo com forma espacial, não o quê.
- **O potencial do lab01 ordena, não explica.** No Acre, o modelo de erro espacial (λ ≈ 0,91) mantém o coeficiente das rodovias, mas o seu z cai de cerca de −19 para −4; o dos assentamentos cai à metade, e a fertilidade perde o efeito. Para **ordenar** as células, que é o uso do potencial no LuccME, os valores-p não são necessários; para escolher variáveis ou ler os coeficientes como efeitos, o MQO é otimista. Os coeficientes são os do script do lab01 (Costa, 2026c, encontro 11), e o encontro 13 confere se o modelo acerta onde o desmatamento aconteceu.

## Prática

Abra o [notebook do encontro 9](../notebooks/encontro09_regressao.ipynb) no Colab. Ele ajusta o MQO do PIB per capita do Maranhão e testa os resíduos, roda os testes LM, ajusta os modelos de defasagem (com os impactos), de erro e de Durbin, confere a história com a distância de Cook e a participação da indústria, e termina com o potencial do lab01 no MQO e no modelo de erro espacial.

## Para casa

1. No exemplo do Maranhão, troque a rainha pelos 6 vizinhos mais próximos e refaça o modelo de Durbin com a agropecuária e a indústria. Os coeficientes mudam muito?
2. Ajuste o modelo de defasagem ao lab01 e compare o seu ρ com o λ do modelo de erro.
3. Escreva um parágrafo de métodos para o modelo final do Maranhão: variáveis, matriz de pesos, testes que levaram a ele, e o que ele **não** permite afirmar.

## Leitura de apoio

- Costa (2026a), [cap. 13](https://lambdageo.github.io/geospatial-modeling-python/part2/ch13_regression/) (o roteiro deste encontro, em inglês, com o código completo).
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
