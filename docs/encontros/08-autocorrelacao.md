# 8. Vizinhança e autocorrelação

Estas notas acompanham o oitavo encontro. No encontro 7 a pergunta era se pontos se agrupam; hoje é a mesma pergunta para um valor já agregado em áreas: municípios vizinhos se parecem mais do que o acaso explicaria? A resposta tem duas partes, uma definição de vizinhança e uma medida de semelhança, e as duas são escolhas do analista. O dado é a participação da agropecuária no valor adicionado dos municípios do Maranhão em 2021, a mesma variável dos encontros 2 e 3. As referências completas estão no fim.

## 1. A primeira lei e a matriz de pesos

"Tudo está relacionado com tudo, mas coisas próximas estão mais relacionadas do que coisas distantes" (Tobler, 1970). Essa frase, a **primeira lei da Geografia**, é ao mesmo tempo uma oportunidade e um problema. Oportunidade, porque o valor dos vizinhos ajuda a prever o de um lugar. Problema, porque a maior parte da estatística supõe observações independentes, e municípios vizinhos não são independentes (o encontro 9 volta a isso).

Para medir "próximo", a análise espacial usa uma **matriz de pesos espaciais** *W*. Ela tem uma linha e uma coluna por município, e o peso *w<sub>ij</sub>* diz se (e quanto) *j* é vizinho de *i* (Costa, 2026a, cap. 10; Rey, Arribas-Bel e Wolf, 2023, cap. 4):

| Definição | Vizinhos de *i* | Bom para |
|---|---|---|
| Contiguidade rainha (*queen*) | municípios que tocam *i* em pelo menos um ponto | áreas administrativas |
| Contiguidade torre (*rook*) | municípios que dividem com *i* um trecho de fronteira | grades regulares, onde a diferença aparece |
| *k* vizinhos mais próximos | os *k* centroides mais perto | quando todos devem ter o mesmo número de vizinhos |
| Faixa de distância | todos os centroides a até *d* metros | processos com alcance conhecido |

Numa malha municipal real, rainha e torre quase não diferem, porque dois municípios raramente se tocam num ponto só. As definições por distância são sensíveis ao tamanho das áreas: no Maranhão, uma faixa de 60 km deixa quatro municípios grandes do sul sem vizinho nenhum (as **ilhas**), e para que Alto Parnaíba ganhe um vizinho é preciso ir a 140 km, quando a média já passa de 40 vizinhos por município.

Um cuidado prático: a contiguidade depende de as fronteiras coincidirem. Simplificar os polígonos um a um para deixar o mapa mais leve abre frestas entre vizinhos e apaga vizinhanças.

## 2. A defasagem espacial

Com *W* **padronizada por linha** (cada linha soma 1), o produto *Wy* dá, para cada município, a **média dos valores dos vizinhos**. Essa média é a **defasagem espacial** (*spatial lag*). Ela é a peça básica de tudo o que segue: o I de Moran compara *y* com *Wy*; o LISA faz a mesma comparação município a município; e os modelos de regressão espacial do encontro 9 colocam *Wy* do lado direito da equação.

## 3. O I de Moran global

O **I de Moran** (Moran, 1950) resume a autocorrelação espacial do mapa inteiro. Com *z* o valor centrado na média e *W* padronizada por linha:

$$I = \frac{\sum_i \sum_j w_{ij} z_i z_j}{\sum_i z_i^2}$$

É a inclinação da reta de *Wz* contra *z*, e por isso se lê num gráfico, o **diagrama de espalhamento de Moran**: o valor de cada município no eixo x, a média dos vizinhos no eixo y.

- **I perto de 0** (o valor esperado sem padrão é −1/(n−1), quase zero): sem padrão espacial;
- **I positivo:** vizinhos parecidos, agrupamento;
- **I negativo:** vizinhos diferentes, como um tabuleiro de xadrez. É raro em dados socioeconômicos.

Para saber se o I observado é maior do que o acaso produziria, o teste mais usado é por **permutação**: embaralhar os valores entre os municípios muitas vezes, mantendo o mapa, e calcular o I de cada embaralhamento. O p-valor é a fração dos embaralhamentos com I pelo menos tão grande quanto o observado. Com 999 permutações, o menor p possível é 0,001.

Para a agropecuária em 2021, o I é cerca de 0,6 com a rainha, a torre ou os 6 vizinhos mais próximos, com p = 0,001 nos três casos. O valor muda pouco com a definição, e a conclusão não muda. Mas isso precisa ser verificado a cada análise, e não suposto: a escolha de *W* é parte da hipótese sobre como os municípios se influenciam.

## 4. LISA: onde estão os agrupamentos

O I global responde se há agrupamento **em algum lugar**, não **onde**. Os **indicadores locais de associação espacial**, ou LISA (Anselin, 1995), decompõem o I num valor por município. Cada município significativo cai num dos quatro quadrantes do diagrama de Moran:

- **alto-alto:** valor alto cercado de valores altos;
- **baixo-baixo:** valor baixo cercado de valores baixos;
- **alto-baixo** e **baixo-alto:** discrepantes, diferentes do seu entorno.

No Maranhão, a mancha alto-alto ocupa o sul do estado, com os doze municípios da região de Balsas no centro. As manchas baixo-baixo vão da Ilha do Maranhão e da Baixada (Pinheiro) ao litoral leste (Barreirinhas) (Costa, 2026a, cap. 12; Rey, Arribas-Bel e Wolf, 2023, cap. 7). O notebook usa o p **bilateral** (`alternative="two-sided"`). O padrão do `esda` é um p *direcional*, metade do bilateral, com o qual um limiar de 5% se comporta como 10%; com ele, as manchas baixo-baixo pareceriam descer também por Itapecuru Mirim e Codó até Pedreiras.

### A armadilha das comparações múltiplas

Cada município é um teste. Com 217 testes ao nível de 5%, cerca de 11 dão "significativos" mesmo num mapa sem padrão nenhum. No notebook, embaralhamos os valores 99 vezes e rodamos o LISA em cada mapa: com o p bilateral aparecem em média 10 municípios "significativos", e com o direcional, o padrão do `esda`, cerca de 20, o dobro. No mapa real, com o bilateral, são 46. Por isso o mapa LISA pede três cuidados:

1. só interpretar o LISA quando o I global também for significativo;
2. desconfiar de municípios significativos isolados e dar mais peso a manchas de vários vizinhos;
3. dizer no texto qual limiar foi usado e por quê. Um limiar mais baixo (1%, por exemplo) reduz os falsos positivos, ao custo de perder agrupamentos reais.

## 5. Prática

Abra o [notebook do encontro 8](../notebooks/encontro08_autocorrelacao.ipynb) no Colab. Ele junta a malha de 2025 com o PIB de 2021 pelo código do IBGE, constrói as quatro matrizes de pesos e compara os vizinhos de um município em cada uma, calcula a defasagem espacial, o I de Moran com o teste de permutação e a sua sensibilidade a *W*, desenha o mapa LISA e termina com o LISA de valores embaralhados.

## Para casa

1. Repita o I de Moran e o LISA com o logaritmo do PIB per capita de 2021. É a variável do encontro 9.
2. Repita com a taxa de focos por mil km² do encontro 4. O fogo, agregado por município, é autocorrelacionado?
3. Construa uma grade 10 × 10 em xadrez (valores 0 e 1 alternados) e calcule o I com a rainha e com a torre. Explique por que os dois dão tão diferentes.

## Leitura de apoio

- Costa (2026a), caps. 10 e 12.
- Rey, Arribas-Bel e Wolf (2023), caps. 4, 6 e 7.
- Druck et al. (2004), cap. 5 (análise espacial de áreas) **(a conferir)**.

## Referências

ANSELIN, L. Local indicators of spatial association: LISA. *Geographical Analysis*, v. 27, n. 2, p. 93–115, 1995. **(a conferir)**

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

DRUCK, S.; CARVALHO, M. S.; CÂMARA, G.; MONTEIRO, A. M. V. (ed.). *Análise Espacial de Dados Geográficos*. Planaltina: Embrapa, 2004.

IBGE. *Malha Municipal Digital do Brasil 2025*. Rio de Janeiro: IBGE, 2025.

MORAN, P. A. P. Notes on continuous stochastic phenomena. *Biometrika*, v. 37, n. 1/2, p. 17–23, 1950. **(a conferir)**

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.

TOBLER, W. R. A computer movie simulating urban growth in the Detroit region. *Economic Geography*, v. 46, supl., p. 234–240, 1970.
