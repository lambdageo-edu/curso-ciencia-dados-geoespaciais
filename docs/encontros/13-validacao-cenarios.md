# 13. Validação e cenários

Estas notas acompanham o décimo terceiro encontro, que fecha o bloco de modelagem perguntando se o modelo do encontro 12 se parece com o mundo. O exemplo continua sendo o lab01 do LuccME (Aguiar et al., 2012), o Acre em células de 5 km, que traz os mapas observados de 2011 e 2014. O texto de referência é o [capítulo 26b do livro](https://lambdageo.github.io/geospatial-modeling-python/part5/ch26b_validation/) (Costa, 2026a), em inglês, que segue o mesmo roteiro com o código completo. As referências completas estão no fim.

## 1. Verificação e validação

**Verificação** pergunta se o programa faz as contas que o modelo diz: o DisSLUCC dá o mesmo resultado que o LuccME com os mesmos dados? (Costa, 2026a, cap. 30.) **Validação** pergunta se o modelo se parece com o mundo: o mapa simulado bate com o mapa observado do mesmo ano? As duas são necessárias, e uma não substitui a outra. O lab01 é um exemplo publicado e bem verificado, e ainda assim pode ser mal validado.

## 2. Compare a mudança, não o estoque

A maior parte do desmatado de 2014 já existia em 2008. Um mapa simulado que não apague o passado acerta essa parte de graça. A comparação que informa é a da **mudança**: o ganho de desmatado de 2008 a 2014, observado e simulado. No lab01, o ganho observado é concentrado nas frentes de desmatamento (poucas células ganham muito, até 29% da área da célula), e o simulado é espalhado (quase todas as células ganham um pouco, no máximo 9%).

## 3. Quantidade e localização

O erro total de um mapa simulado se divide em duas partes (Pontius e Millones, 2011): **quantidade** (mudou mais ou menos área do que o observado?) e **localização** (com a quantidade certa, mudou nos lugares errados?). A soma das duas é sempre o erro total. O DisSLUCC tem a decomposição pronta, para mapas de frações, na função `pontius_millones`.

No lab01, o erro de quantidade é quase zero, mas não por mérito do modelo: a demanda foi tirada dos totais observados de 2011 e 2014. Todo o erro (cerca de 2.550 km²) é de localização. O modelo nulo mais simples, a **persistência** ("nada muda"), erra só a quantidade, cerca de 1.625 km², que é a mudança inteira. O modelo erra mais que não fazer nada, porque quem não desmata nada não pode desmatar no lugar errado.

## 4. Acertos, omissões e falsos alarmes

Para avaliar só a localização, a mudança se divide em **acerto** (está nos dois mapas), **omissão** (só no observado) e **falso alarme** (só no simulado). A **figura de mérito** é a fração de acertos em toda a mudança, simulada ou observada (Pontius et al., 2008). O notebook a escreve para frações: o acerto de uma célula é o menor dos dois ganhos.

O lab01 tem figura de mérito de 0,12. Ela só tem sentido comparada com modelos nulos que acertam a quantidade e não sabem nada do lugar: distribuir a mudança por igual pela floresta dá 0,15, e sortear o lugar dá cerca de 0,13. O potencial do lab01 não ajuda a escolher o lugar na resolução de 5 km. Os mapas mostram por quê: as omissões formam linhas e manchas nas frentes onde o desmatamento de fato avançou, e os falsos alarmes se espalham pelo centro do estado.

## 5. Mais de uma resolução

Errar uma célula pela vizinha conta como erro inteiro. Somando a mudança em blocos cada vez maiores, um erro "ao lado" deixa de contar. A **resolução nula** é aquela a partir da qual o modelo erra menos que a persistência (Pontius, Huffaker e Denman, 2004). No lab01, o modelo passa a ganhar da distribuição uniforme em blocos de 20 km e da persistência em blocos de 40 km. É um modelo que pode orientar a escolha de regiões, não de propriedades.

## 6. Calibrar num período, validar no outro

Uma validação honesta usa dados que não entraram no ajuste. No lab01, a demanda vem dos mapas usados na validação, e o potencial foi ajustado ao **estoque** de desmatado de 2008: ele diz onde o desmatamento já está, não onde cresce. O notebook separa os dados em dois períodos, calibra com 2008 a 2011 e valida com 2011 a 2014, comparando três previsões com a mesma área:

| Previsão da mudança de 2011 a 2014 | Figura de mérito |
|---|---|
| repetir a mudança de 2008 a 2011 | 0,45 |
| regressão da mudança de 2008 a 2011, com vizinhança | 0,25 |
| lab01 | 0,12 |
| distribuição uniforme | 0,13 |

O desmatamento do Acre avança onde já estava avançando, e a vizinhança e a inércia explicam mais que as variáveis fixas. Isso não condena o CLUE contínuo, e sim este potencial. O DisSLUCC traz também um potencial com vizinhança, a regressão com defasagem espacial do LuccME (`PotentialSpatialLagRegression`). Repetir o passado só serve enquanto o passado se repete: uma rodovia nova ou uma área protegida criada no meio do período quebram essa hipótese, e é para isso que um modelo com variáveis explicativas existe.

## 7. Cenários com o erro em mente

O notebook roda até 2030 quatro variações: a tendência (taxa de 2008 a 2011), a tendência com a taxa de 2011 a 2014, a governança (metade do desmatamento anual) e a tendência com o potencial do modelo de erro espacial do encontro 9. As variações de demanda mudam só o **quanto**: o padrão do ganho é o mesmo (correlação 1), e a governança evita cerca de 2.760 km² até 2030, contra uns 660 km² de diferença entre as duas taxas. Trocar o potencial quase não muda o total, mas move cerca de 1.660 km² de lugar, mais que o dobro da incerteza da taxa.

Daí uma regra para comunicar cenários: a diferença de **quantidade** entre cenários é confiável na medida em que a demanda é; a diferença de **lugar** depende do potencial, que é a peça mais fraca, e só deve ser mostrada numa resolução em que o modelo já mostrou acertar.

## 8. Prática

Abra o [notebook do encontro 13](../notebooks/encontro13_validacao_cenarios.ipynb) no Colab. Ele roda o lab01 de 2008 a 2014, compara o ganho simulado com o observado, decompõe o erro em quantidade e localização, calcula acertos, omissões, falsos alarmes e a figura de mérito contra dois modelos nulos, refaz a comparação em blocos de 5 a 160 km, valida com o período de 2011 a 2014 e compara quatro variações de cenário até 2030.

## Para casa

1. Rode a decomposição com a tolerância original do lab01 (5.000 km²). Que parte do erro aparece agora?
2. Faça a análise em várias resoluções para as previsões do período de 2011 a 2014.
3. Tire a vizinhança e o desmatado da própria célula da regressão da mudança. Quanto do acerto vinha deles?

## Leitura de apoio

- Costa (2026a), [cap. 26b](https://lambdageo.github.io/geospatial-modeling-python/part5/ch26b_validation/) (validação contra mapas observados: o roteiro deste encontro, com o lab01 e o lab15).
- Costa (2026a), [cap. 32, seção *Uncertainty in a Land Change Model*](https://lambdageo.github.io/geospatial-modeling-python/part7/ch32_ensemble/#uncertainty-in-a-land-change-model) (quanto o mapa simulado depende dos coeficientes, e por que concordância entre rodadas não é acerto).
- Costa (2026a), cap. 30 (verificação contra uma implementação de referência) e cap. 26 (modelos de mudança de uso da terra).
- Costa (2026c), encontro 13 (a mesma validação com a alocação discreta, no lab15).
- Pontius et al. (2008), sobretudo a comparação de vários modelos com o modelo nulo.

## Referências

AGUIAR, A. P. D.; CARNEIRO, T.; ANDRADE, P.; ASSIS, T. LuccME-TerraME: an open-source framework for spatially explicit land use change modelling. *GLP News*, v. 8, p. 21–23, 2012.

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Disponível em: <https://lambdageo-edu.github.io/curso-modelagem-dinamica-espacial/>.

PONTIUS JR., R. G.; HUFFAKER, D.; DENMAN, K. Useful techniques of validation for spatially explicit land-change models. *Ecological Modelling*, v. 179, n. 4, p. 445–461, 2004. DOI: 10.1016/j.ecolmodel.2004.05.010.

PONTIUS JR., R. G. et al. Comparing the input, output, and validation maps for several models of land change. *The Annals of Regional Science*, v. 42, n. 1, p. 11–37, 2008. DOI: 10.1007/s00168-007-0138-2.

PONTIUS JR., R. G.; MILLONES, M. Death to Kappa: birth of quantity disagreement and allocation disagreement for accuracy assessment. *International Journal of Remote Sensing*, v. 32, n. 15, p. 4407–4429, 2011. DOI: 10.1080/01431161.2011.552923.
