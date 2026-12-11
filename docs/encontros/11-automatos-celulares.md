# 11. Autômatos celulares

Estas notas acompanham o décimo primeiro encontro. No encontro 10 cada modelo era um único lugar; agora o espaço entra. O exemplo central é o fogo do encontro 1, reescrito no DisSModel, e o encontro termina com um autômato sobre os municípios do Maranhão, para mostrar o que muda quando as células não são quadradas. As referências completas estão no fim.

## 1. Os quatro ingredientes

Um **autômato celular** é uma grade de células em que cada célula guarda um estado, e o estado muda a cada passo conforme o estado das vizinhas, pela mesma regra em todas as células. Ele tem quatro ingredientes (Costa, 2026a, caps. 18 e 24):

- **espaço celular:** que células existem (uma grade regular, ou qualquer conjunto de polígonos);
- **estado:** o valor que cada célula guarda (viva ou morta; vegetação, fogo ou cinza);
- **vizinhança:** quem influencia cada célula;
- **regra:** como o estado muda a cada passo.

Nenhuma célula vê a grade inteira. O que aparece no conjunto (um padrão que se move, um fogo que atravessa a paisagem ou para) **emerge** da regra local, repetida em todas as células.

## 2. Ler o passado, escrever o presente

A regra vale para todas as células **ao mesmo tempo**. Escrita à mão, com dois laços, ela visita as células uma por uma; se a nova grade for escrita por cima da que está sendo lida, uma célula visitada depois já vê as vizinhas no estado novo, e o resultado passa a depender da ordem da visita. No notebook, o planador do Jogo da Vida, rodado assim, vira um quadrado parado. A solução é ler sempre a grade do passo anterior e escrever numa grade nova (Costa, 2026a, cap. 18). O DisSModel faz isso sozinho: a regra de todas as células lê o estado do fim do passo anterior, e só depois a grade é atualizada.

## 3. Vizinhança e borda

As vizinhanças do encontro 8 servem sem mudança. Numa grade regular, a contiguidade **rainha** é a vizinhança de **Moore** (as 8 células em volta) e a **torre** é a de **von Neumann** (as 4 que tocam por um lado). A vizinhança muda o resultado: o limiar do fogo, por exemplo, não é o mesmo com 4 e com 8 vizinhas.

A **borda** é a decisão que mais passa despercebida. Numa grade **fechada**, a célula do canto tem 3 vizinhas (Moore) em vez de 8; numa grade **periódica**, o que sai por um lado entra pelo outro. A periódica é útil para estudar o comportamento de uma regra sem o efeito da borda, mas não descreve um lugar real: num modelo do Maranhão, a divisa com o Pará não encosta na divisa com o Piauí. Num modelo real, a borda é parte da pergunta, e o que acontece do outro lado dela (o desmatamento que avança no Pará, por exemplo) tem de entrar como dado ou ficar registrado como limitação.

## 4. Vetor e raster

O DisSModel tem dois substratos para o mesmo autômato:

- **vetor** (`CellularAutomaton`): a grade é uma tabela do GeoPandas, uma linha por célula. Serve para qualquer polígono, com qualquer vizinhança do libpysal, mas a regra roda célula por célula, em Python;
- **raster** (`RasterCellularAutomaton`): os estados ficam numa matriz, e a regra atualiza a matriz inteira de uma vez. No notebook, um passo do Jogo da Vida numa grade de 30 × 30 é mais de mil vezes mais rápido assim.

A regra é a mesma; muda o jeito de escrevê-la. A diferença de velocidade vem de fazer o trabalho célula por célula em Python, não do substrato em si (Costa, 2026a, cap. 24).

## 5. O fogo e o limiar

O fogo do encontro 1 vira uma classe de poucas linhas no DisSModel. Antes de usá-la, o notebook confere que ela faz o mesmo que a versão antiga: a mesma grade inicial, rodada pelas duas, termina igual em todas as células. Reescrever um modelo é um bom momento para errar sem perceber, e a comparação célula a célula só é possível porque este modelo, dada a grade inicial, não sorteia nada.

Com várias sementes por densidade, aparece o que uma rodada só esconde. Abaixo de cerca de 0,59 a vegetação fica em fragmentos e o fogo para cedo; acima, há um caminho contínuo de lado a lado e quase tudo queima. Esse **limiar de percolação** (cerca de 0,5927 para a vizinhança de von Neumann; Stauffer e Aharony, 1992) não está escrito em nenhuma linha do código. Perto dele, a variação entre sementes é maior: com densidade 0,60, a fração queimada vai de 25% a 80% conforme a semente. Perto de um limiar, uma rodada só de um modelo com sorteio diz muito pouco.

## 6. Células que não são quadradas

Nada no `CellularAutomaton` exige uma grade. O notebook roda um contágio sobre os 217 municípios do Maranhão, com a vizinhança rainha: começa em Balsas e, a cada passo, alcança os vizinhos de quem já foi alcançado. O passo em que cada município é alcançado é o caminho mais curto na matriz *W* do encontro 8. Mas um passo não tem tamanho fixo: Alto Parnaíba, a 140 km de Balsas, é alcançado no primeiro passo, e São Luís, a 660 km, no décimo segundo. Num modelo em que o tempo e a distância importam, o tamanho desigual das células entra no resultado, o que é uma das razões para os modelos de mudança de uso da terra do encontro 12 usarem uma grade regular.

## 7. Prática

Abra o [notebook do encontro 11](../notebooks/encontro11_automatos_celulares.ipynb) no Colab. Ele mostra o erro de escrever por cima, monta as vizinhanças e a borda, escreve o Jogo da Vida no DisSModel com a vizinhança rainha, compara vetor e raster, reescreve o fogo do encontro 1 com uma animação e a curva de várias sementes, e termina com o contágio entre os municípios do Maranhão.

## Para casa

1. Refaça a curva do fogo com a vizinhança de Moore. O limiar sobe ou desce? Por quê?
2. No Jogo da Vida em raster, comece com 10%, 30% e 50% de células vivas. Quantas sobram no passo 200?
3. No contágio entre os municípios, troque a rainha pela torre. Algum município passa a ser alcançado mais tarde, ou nunca?

## Leitura de apoio

- Costa (2026a), caps. 18 e 24.
- Costa (2026c), encontro 6.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Disponível em: <https://lambdageo-edu.github.io/curso-modelagem-dinamica-espacial/>.

COSTA, S. S.; SANTOS JUNIOR, N. J.; SOUSA, F. M.; BEZERRA, D. S. DisSModel: a Python framework for spatially explicit dynamic modeling. *Journal of Open Source Software*, v. 11, n. 128, 10827, 2026. DOI: 10.21105/joss.10827.

GARDNER, M. Mathematical games: the fantastic combinations of John Conway's new solitaire game "life". *Scientific American*, v. 223, n. 4, p. 120–123, 1970. **(a conferir)**

STAUFFER, D.; AHARONY, A. *Introduction to Percolation Theory*. 2. ed. London: Taylor & Francis, 1992.
