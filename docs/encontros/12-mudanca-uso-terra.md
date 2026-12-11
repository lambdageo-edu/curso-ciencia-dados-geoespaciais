# 12. Mudança de uso da terra

Estas notas acompanham o décimo segundo encontro, que junta as peças dos três anteriores num modelo de mudança de uso da terra: o encontro 10 dá o **quanto**, a regressão do encontro 9 dá o **onde**, e a grade do encontro 11 é onde a mudança acontece. O exemplo é o lab01 do LuccME (Aguiar et al., 2012), o Acre em células de 5 km, rodado com o DisSLUCC. As referências completas estão no fim.

## 1. Demanda, potencial e alocação

Um modelo de mudança de uso e cobertura da terra (LUCC, na sigla em inglês) responde a três perguntas separadas (Costa, 2026a, cap. 26):

- **demanda:** quanto de cada classe haverá em cada ano? É um total para a área inteira, sem espaço;
- **potencial:** onde a mudança é mais provável? É um valor por célula, que ordena as células;
- **alocação:** onde a mudança de fato acontece? É o algoritmo que distribui a demanda pelas células, seguindo o potencial.

Separar as três permite trocar uma sem mexer nas outras. Um cenário de política pode mudar só a demanda; um estudo sobre o efeito das estradas pode mudar só o potencial.

## 2. A demanda

No lab01, a demanda é uma tabela de área por classe de 2008 a 2014. Os valores de 2008, 2011 e 2014 são as áreas dos mapas observados, e os anos do meio estão numa reta entre eles: cerca de 256 km² desmatados por ano até 2011 e 286 km² depois. Para ir além de 2014, a tabela precisa de uma hipótese. O notebook usa a do encontro 10: a cada ano se desmata a mesma fração da floresta que resta. Com ela, o desmatado do Acre passa de cerca de 20.000 km² em 2008 para cerca de 25.500 km² em 2030.

## 3. O potencial

O potencial do desmatado é a regressão do encontro 9 (distância a rodovias, assentamentos, unidades de conservação de uso sustentável, distância a Rio Branco e fertilidade), ajustada sobre o mapa de 2008. Os coeficientes batem com os do script do lab01 até a quarta casa decimal. O da floresta é outra regressão, com outras variáveis.

O potencial que a alocação usa é a regressão **menos a fração que a célula já tem**. Ao longo das estradas, onde quase tudo já está desmatado, ele é negativo: não há espaço para crescer. O encontro 9 mostrou que os resíduos da regressão têm forte autocorrelação espacial, e que o modelo de erro espacial muda a confiança nos coeficientes. Para a alocação, o que importa é se o potencial põe as células certas na frente, e isso só se confere com o mapa observado (encontro 13).

## 4. A alocação contínua e a tolerância

A alocação do CLUE, usada no lab01, é **contínua**: cada célula guarda frações de cada classe, e a mudança é uma fração a mais ou a menos. A cada ano ela repete um laço: muda cada célula numa fração igual a potencial × elasticidade, soma a área mudada, compara com a demanda e, se a diferença passar da **tolerância**, corrige a elasticidade e tenta de novo.

A tolerância do script do lab01 é de 5.000 km², mais de três vezes toda a mudança pedida de 2008 a 2014. Com ela, o laço aceita a primeira tentativa todo ano, e em 2014 o modelo desmata quase 3.000 km² a mais do que a demanda pede. O LuccME faz o mesmo: o resultado é reproduzível e, ainda assim, não respeita a demanda. Com 200 km², menos que a mudança de um ano, o laço itera cerca de 300 vezes por ano e o simulado fica a poucos km² da demanda.

Lado a lado, os mapas de cada ano mostram o mesmo padrão com intensidades diferentes. O potencial é calculado uma vez a partir das variáveis fixas e da fração atual, e a mudança de um ano é pequena perto dele; por isso a ordem das células quase não muda.

A alocação **discreta** (o CLUE-S de Verburg et al., 2002) é a alternativa para mapas de classes, como o MapBiomas, em que cada célula é de uma classe só: ela troca a classe da célula inteira, e o potencial costuma ser uma regressão logística. Ela é tratada no curso de Modelagem Dinâmica Espacial (Costa, 2026c, encontro 11).

## 5. Cenários

Um **cenário** é uma história plausível sobre o futuro, escrita de um jeito que o modelo entende. No notebook, a tendência segue a demanda do encontro 10 até 2030, e a governança reduz à metade o desmatamento de cada ano. Só a demanda muda. A governança evita cerca de 2.750 km² de desmatamento até 2030, e o desmatamento evitado fica nas mesmas manchas em que o potencial é alto, porque o potencial é o mesmo nos dois cenários. Uma política real (fiscalização, crédito, áreas protegidas) mudaria também o onde, e o modelo só a representa se ela entrar no potencial ou numa restrição.

## 6. Prática

Abra o [notebook do encontro 12](../notebooks/encontro12_mudanca_uso_terra.ipynb) no Colab. Ele monta a demanda do lab01 e a do encontro 10, ajusta as regressões do potencial, mostra o laço da alocação em 20 células, roda o lab01 com as duas tolerâncias, desenha o desmatamento ano a ano e compara os cenários de tendência e de governança até 2030.

## Para casa

1. Dobre o coeficiente de `rodovias` no potencial do desmatado. A área desmatada em 2014 muda? E o mapa?
2. Use como potencial os coeficientes do modelo de erro espacial do encontro 9. Em quantas células o ganho de 2008 a 2014 muda mais de 1 ponto percentual?
3. Faça um cenário intermediário, com 25% do desmatamento anual evitado.

## Leitura de apoio

- Costa (2026a), cap. 26 (modelos de mudança de uso da terra) e cap. 31 (um fluxo aberto de modelagem de uso da terra, das fontes aos critérios de aceitação, como estudo de caso).
- Costa (2026c), encontros 9 e 11.

## Referências

AGUIAR, A. P. D.; CARNEIRO, T.; ANDRADE, P.; ASSIS, T. LuccME-TerraME: an open-source framework for spatially explicit land use change modelling. *GLP News*, v. 8, p. 21–23, 2012.

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Disponível em: <https://lambdageo-edu.github.io/curso-modelagem-dinamica-espacial/>.

VERBURG, P. H.; SOEPBOER, W.; VELDKAMP, A.; LIMPIADA, R.; ESPALDON, V.; MASTURA, S. S. A. Modeling the spatial dynamics of regional land use: the CLUE-S model. *Environmental Management*, v. 30, n. 3, p. 391–405, 2002. DOI: 10.1007/s00267-002-2630-x. **(a conferir)**
