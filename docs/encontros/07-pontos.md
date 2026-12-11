# 7. Padrões de pontos

Estas notas acompanham o sétimo encontro, o primeiro do bloco de análise espacial. Muitos dados geográficos nascem como pontos soltos: um caso de doença, uma ocorrência policial, uma árvore num inventário, um foco de calor. Antes de agregá-los em municípios ou células, vale perguntar duas coisas sobre eles: como é o padrão que formam, e se ele é mais agrupado (ou mais espalhado) do que o acaso produziria. O dado são de novo os focos de calor do Maranhão. As referências completas estão no fim.

## 1. Pontos, eventos e área de estudo

Um **padrão de pontos** é o conjunto das localizações de eventos numa **área de estudo** (a janela de observação). Os dois termos carregam hipóteses que a análise depende delas, e que os dados reais nem sempre cumprem (Costa, 2026a, cap. 11; Baddeley, Rubak e Turner, 2015):

- **cada ponto é um evento.** Os focos do BDQueimadas são detecções, e vários satélites detectam o mesmo fogo, várias vezes no mesmo dia (Setzer, Morelli e Souza, 2019). No notebook, juntamos as detecções do mesmo dia a menos de 1,5 km umas das outras num só evento, e cerca de dois terços das linhas desaparecem. A distância é uma escolha, e precisa ser dita;
- **todos os eventos da janela foram observados, e só eles.** A área de estudo é onde um evento *poderia* ser registrado. Para focos do Maranhão, é o contorno do estado, e não o retângulo que envolve os pontos.

## 2. Descrever: densidade e centrografia

A primeira coisa é olhar o padrão. Com muitos pontos, um mapa de **densidade** é mais legível que os pontos:

- **hexágonos:** conta os pontos em cada célula hexagonal. O resultado depende do tamanho do hexágono, como um coroplético depende das classes (encontro 4);
- **kernel** (estimativa de densidade por núcleo, KDE): soma uma pequena superfície em forma de sino centrada em cada ponto. O resultado é contínuo, e depende da **largura de banda**: larga demais, tudo vira uma mancha só; estreita demais, cada ponto vira uma mancha.

Depois, alguns números resumem o padrão (a **centrografia**):

- o **centro médio**, média das coordenadas;
- a **distância padrão**, a distância típica dos pontos ao centro;
- a **elipse de desvio padrão**, que mostra se o padrão se alonga numa direção.

Esses resumos são rápidos e honestos, mas descrevem mal um padrão com várias manchas: o centro médio pode cair onde não há nenhum ponto.

## 3. Testar contra o acaso

A hipótese de referência é a **aleatoriedade espacial completa** (CSR): os eventos caem em qualquer lugar da área com a mesma probabilidade, independentemente uns dos outros. Ela não é uma hipótese sobre como o mundo é; é a régua contra a qual o padrão observado é medido.

O **teste de quadrats** divide a área em quadrados iguais, conta os eventos em cada um e compara a variação das contagens com a esperada sob CSR, por um teste qui-quadrado. Uma variância muito maior que a esperada indica agrupamento; muito menor, regularidade. O resultado depende do tamanho dos quadrados.

A **função K de Ripley** (Ripley, 1977), e sua versão L, olham todas as escalas de uma vez: para cada distância *d*, contam quantos vizinhos cada evento tem até *d*. Sob CSR, L(*d*) ≈ *d*; acima disso, há agrupamento naquela escala. Para decidir se a diferença é grande, simula-se muitos padrões aleatórios na mesma área e vê-se se o observado fica fora da faixa das simulações (o teste de Monte Carlo).

## 4. A área de estudo muda o resultado

O teste só é justo se o acaso for sorteado onde os eventos poderiam ocorrer. No notebook, pontos sorteados **ao acaso dentro do Maranhão** são rejeitados como "agrupados" pelo teste de quadrats feito no retângulo que envolve o estado, só porque parte do retângulo é mar ou outro estado. Quando as simulações são feitas dentro do contorno real, a função L ainda mostra os focos agrupados, mas agora a conclusão tem base.

## 5. Agrupamento por quê?

Um padrão agrupado pode ter duas origens, e os testes acima não as distinguem (O'Sullivan e Unwin, 2010):

- **efeito de primeira ordem:** a intensidade dos eventos varia no espaço, por causa de algo do lugar. Há mais fogo onde há mais vegetação seca, mais desmatamento ou mais agricultura com queima;
- **efeito de segunda ordem:** os eventos interagem. Um fogo aumenta a chance de outro perto dele, porque se espalha.

Para separar os dois é preciso um modelo de intensidade, por exemplo sortear o acaso proporcionalmente à área de Cerrado em vez de uniforme no estado. O encontro 11 volta ao segundo efeito pelo outro lado: em vez de testar se o fogo se espalha, simula um fogo que se espalha.

## 6. Prática

Abra o [notebook do encontro 7](../notebooks/encontro07_pontos.ipynb) no Colab. Ele junta as detecções em eventos, desenha a densidade por hexágonos e por *kernel*, calcula a centrografia, faz o teste de quadrats, mostra a armadilha do retângulo e termina com a função L dentro do contorno do estado.

## Para casa

1. Faça o teste de quadrats com 5 × 5 e com 20 × 20 quadrados. A conclusão depende do tamanho do quadrado?
2. Conte os eventos (não as detecções) por município, como no encontro 4, e compare com a contagem de detecções. Que municípios mais perdem?
3. Escreva um parágrafo de métodos dizendo como os eventos foram formados e por que o teste foi feito dentro do contorno do estado.

## Leitura de apoio

- Costa (2026a), cap. 11.
- Rey, Arribas-Bel e Wolf (2023), cap. 8 (análise de padrões de pontos).
- Druck et al. (2004), cap. 2 (análise de eventos pontuais).

## Referências

BADDELEY, A.; RUBAK, E.; TURNER, R. *Spatial Point Patterns*: methodology and applications with R. Boca Raton: CRC Press, 2015. **(a conferir)**

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

DRUCK, S.; CARVALHO, M. S.; CÂMARA, G.; MONTEIRO, A. M. V. (ed.). *Análise Espacial de Dados Geográficos*. Planaltina: Embrapa, 2004.

O'SULLIVAN, D.; UNWIN, D. J. *Geographic Information Analysis*. 2. ed. Hoboken: Wiley, 2010. **(a conferir)**

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.

RIPLEY, B. D. Modelling spatial patterns. *Journal of the Royal Statistical Society: Series B*, v. 39, n. 2, p. 172–212, 1977. **(a conferir)**

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.
