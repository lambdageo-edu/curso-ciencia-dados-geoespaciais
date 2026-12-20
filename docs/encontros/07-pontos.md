# 7. Padrões de pontos

Estas notas acompanham o sétimo encontro, o primeiro do bloco de análise espacial. Muitos dados geográficos nascem como pontos soltos, e antes de agregá-los vale perguntar como é o padrão que formam e se ele é mais agrupado do que o acaso produziria. O dado são de novo os focos de calor do Maranhão. O texto de referência é o [capítulo 11 do livro](https://lambdageo.github.io/geospatial-modeling-python/part2/ch11_pointpatterns/) (Costa, 2026a), em inglês, que explica cada passo com o código completo. Aqui ficam as ideias que o encontro cobra e a prática. As referências completas estão no fim.

## O que levar deste encontro

- **Cada ponto deveria ser um evento.** Os focos do BDQueimadas são detecções, e vários satélites veem o mesmo fogo, várias vezes no mesmo dia (Setzer, Morelli e Souza, 2019). Juntando as detecções do mesmo dia a menos de 1,5 km umas das outras, cerca de dois terços das linhas desaparecem. A distância é uma escolha, e precisa ser dita.
- **Descrever antes de testar.** A densidade por hexágonos depende do tamanho do hexágono, e a por *kernel*, da largura de banda. A centrografia (centro médio, distância padrão, elipse) resume bem uma mancha só; num padrão com várias, o centro médio pode cair onde não há ponto nenhum.
- **Testar contra a aleatoriedade espacial completa (CSR).** O teste de quadrats compara a variação das contagens com a esperada e depende do tamanho dos quadrados. A função L de Ripley (Ripley, 1977) olha todas as distâncias de uma vez, com simulações de Monte Carlo como faixa de referência.
- **A área de estudo muda o resultado.** Pontos sorteados ao acaso dentro do Maranhão parecem "agrupados" num teste feito no retângulo que envolve o estado, porque parte do retângulo é mar ou outro estado. O acaso tem de ser sorteado onde os eventos poderiam ocorrer.
- **Agrupado não diz por quê.** Um efeito de primeira ordem (o lugar favorece o fogo) e um de segunda ordem (um fogo puxa outro) dão padrões parecidos, e os testes não os separam (O'Sullivan e Unwin, 2010). O encontro 11 volta ao segundo pelo outro lado, simulando um fogo que se espalha.

## Prática

Abra o [notebook do encontro 7](../notebooks/encontro07_pontos.ipynb) no Colab. Ele junta as detecções em eventos, desenha a densidade por hexágonos e por *kernel*, calcula a centrografia, faz o teste de quadrats, mostra a armadilha do retângulo e termina com a função L dentro do contorno do estado.

## Para casa

1. Faça o teste de quadrats com 5 × 5 e com 20 × 20 quadrados. A conclusão depende do tamanho do quadrado?
2. Conte os eventos (não as detecções) por município, como no encontro 4, e compare com a contagem de detecções. Que municípios mais perdem?
3. Escreva um parágrafo de métodos dizendo como os eventos foram formados e por que o teste foi feito dentro do contorno do estado.

## Leitura de apoio

- Costa (2026a), [cap. 11](https://lambdageo.github.io/geospatial-modeling-python/part2/ch11_pointpatterns/) (o roteiro deste encontro, em inglês, com o código completo).
- Rey, Arribas-Bel e Wolf (2023), cap. 8 (análise de padrões de pontos).
- Druck et al. (2004), cap. 2 (análise de eventos pontuais).

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

DRUCK, S.; CARVALHO, M. S.; CÂMARA, G.; MONTEIRO, A. M. V. (ed.). *Análise Espacial de Dados Geográficos*. Planaltina: Embrapa, 2004.

O'SULLIVAN, D.; UNWIN, D. J. *Geographic Information Analysis*. 2. ed. Hoboken: Wiley, 2010. **(a conferir)**

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.

RIPLEY, B. D. Modelling spatial patterns. *Journal of the Royal Statistical Society: Series B*, v. 39, n. 2, p. 172–212, 1977. **(a conferir)**

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.
