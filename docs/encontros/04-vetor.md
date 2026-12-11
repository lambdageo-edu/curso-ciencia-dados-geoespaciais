# 4. Dados vetoriais

Estas notas acompanham o quarto encontro, o primeiro do bloco de dados espaciais. Até aqui a localização era só um par de colunas numa tabela; agora ela ganha forma: pontos, linhas e polígonos, com um sistema de referência que diz o que as coordenadas significam. O dado são os focos de calor de novo, junto com os limites dos 217 municípios do Maranhão, da Malha Municipal 2025 do IBGE. As referências completas estão no fim.

## 1. Objetos e campos

Há duas formas de olhar o espaço geográfico (Câmara, Davis e Monteiro, 2001; Costa, 2026b, cap. 4). Na visão de **objetos**, o mundo é feito de coisas discretas, com limites e identidade: um município, uma estrada, uma estação meteorológica. Na visão de **campos**, cada ponto do espaço tem um valor que varia de forma contínua: a temperatura, a altitude, a cobertura do solo.

As duas visões têm representações naturais no computador. Objetos costumam ser representados por **vetores**: cada objeto tem uma geometria e uma linha de atributos. Campos costumam ser representados por **matrizes** (*raster*): uma grade regular de células, cada uma com um valor. Este encontro trata dos vetores; o encontro 5 trata das matrizes, e o 6, da passagem de um para o outro.

## 2. Geometrias e WKT

O padrão *Simple Features*, da OGC, define um pequeno conjunto de tipos de geometria, que praticamente todo formato e toda biblioteca implementa da mesma forma: o shapefile, o GeoPackage, o PostGIS, o Google Earth Engine e o `shapely`, que está por baixo do geopandas (Costa, 2026a, cap. 6).

| Tipo | Feito de | Exemplo |
| --- | --- | --- |
| `Point` | uma coordenada | um foco de calor |
| `LineString` | uma sequência de pontos | um rio |
| `Polygon` | um anel externo e, se houver, anéis internos (buracos) | um município |
| `MultiPoint`, `MultiLineString`, `MultiPolygon` | vários do mesmo tipo, tratados como um só objeto | um município com ilhas |

O mesmo padrão define o **WKT** (*Well-Known Text*), um jeito de escrever a geometria como texto: `POINT (-44.3 -2.53)`, `POLYGON ((0 0, 4 0, 4 3, 0 3, 0 0))`. É útil para ler, para depurar e para passar uma geometria de um sistema a outro.

## 3. Datum, projeção e sistema de referência

Uma coordenada só tem sentido junto com o seu **sistema de referência de coordenadas** (SRC). O capítulo 1 do livro de geoprocessamento (Costa, 2026b) monta o SRC em três camadas:

- o **datum** posiciona um elipsoide, o modelo matemático da Terra; o oficial no Brasil é o SIRGAS 2000, na prática compatível com o WGS 84;
- a **projeção** leva a superfície curva do elipsoide para o plano, sempre com alguma distorção;
- as **unidades**: graus num SRC **geográfico**, metros num SRC **projetado**.

Os SRCs são identificados por **códigos EPSG**. Os que aparecem nesta disciplina:

| Código | Sistema | Tipo | Para quê |
| --- | --- | --- | --- |
| EPSG:4674 | SIRGAS 2000 | geográfico | guardar e trocar dados; é como o IBGE publica |
| EPSG:4326 | WGS 84 | geográfico | GPS e a maioria dos dados globais |
| EPSG:31983 | SIRGAS 2000 / UTM 23S | projetado, conforme | distâncias e mapeamento de detalhe na maior parte do Maranhão |
| Albers do Brasil | SIRGAS 2000 / Albers | projetado, equivalente | áreas no país inteiro; é o do IBGE e do Brazil Data Cube |
| EPSG:3857 | Web Mercator | projetado, conforme | mapas da web; não serve para medir |

Nenhuma projeção é ao mesmo tempo **conforme** (preserva formas e ângulos) e **equivalente** (preserva áreas). A UTM é conforme, e cada fuso tem 6° de largura para que a distorção fique pequena dentro dele; o Maranhão fica quase todo no fuso 23, mas o extremo oeste já está no 22. Para comparar áreas, use uma projeção equivalente. No notebook você vai calcular a área de cada município em três projeções e comparar com a área oficial do IBGE: o Albers coincide, a UTM erra pouco, e o Web Mercator infla as áreas.

A regra prática: **guarde e desenhe em geográfico; meça área em projeção equivalente e distância numa projeção local.** E antes de combinar duas camadas, confira se estão no mesmo SRC.

## 4. Operações com vetores

Um `GeoDataFrame` é um `DataFrame` do pandas com uma coluna de geometrias e um SRC (Costa, 2026a, cap. 7). Tudo o que vimos nos encontros 2 e 3 continua valendo, e somam-se as operações espaciais, que o livro de geoprocessamento apresenta no Earth Engine (caps. 5 e 7) e no PostGIS (cap. 15):

- **seleção por atributo e seleção espacial:** os municípios de uma região; os focos dentro de um polígono;
- **junção espacial** (`sjoin`): junta duas camadas pela posição, e não por uma chave. Cada ponto recebe os atributos do polígono que o contém. O **predicado** diz a relação exigida: `within`, `intersects`, `contains`, entre outros;
- **faixa de distância** (`buffer`) e **sobreposição** (`overlay`): calculam geometrias novas, como a parte de cada município a menos de 50 km de São Luís;
- **dissolução** (`dissolve`): o `groupby` das geometrias, que une os polígonos de cada grupo num só.

Uma junção espacial merece as mesmas conferências de uma junção por chave (encontro 3): o número de linhas não pode crescer sem explicação, e os casos sem par precisam ser contados. No notebook, a junção dos focos com a Malha 2025 discorda do município que o próprio INPE atribuiu em 3 dos 1.260 focos, todos a menos de 3 km do município que o INPE indicou. A razão não é um erro de um ou de outro: as malhas diferem, os focos perto da divisa caem de um lado ou de outro, e o pixel do sensor tem centenas de metros a quilômetros.

## 5. Mapas coropléticos: contagem × taxa

Um **mapa coroplético** pinta cada área pela classe do valor de uma variável. É o mapa temático mais comum, e o mais fácil de fazer enganar (Costa, 2026a, cap. 15). Três escolhas decidem o que o leitor vê.

**O que mapear.** O olho lê a cor como intensidade, e uma área grande pesa mais na impressão. Se a variável é uma **contagem**, os municípios grandes ficam escuros só por serem grandes: têm mais área onde o fogo pode acontecer. Por isso o coroplético deve mostrar **taxas, proporções ou densidades**, como focos por mil km²; contagens ficam melhor como símbolos proporcionais. No notebook, a lista dos municípios com mais focos e a dos com maior taxa são diferentes.

**As classes.** Os esquemas mais comuns são:

- **quantis:** o mesmo número de áreas em cada classe; bom para comparar posições, mas pode separar valores quase iguais;
- **intervalos iguais:** a faixa de valores dividida em partes iguais; com dados assimétricos, quase tudo cai na primeira classe;
- **quebras naturais** (Jenks): as classes seguem os saltos da distribuição.

**Os zeros.** Nos dois dias de dados, 97 dos 217 municípios não tiveram nenhum foco. Zero é um valor legítimo, mas, se entrar no cálculo dos quantis, vários limites de classe ficam iguais a zero e o mapa perde classes. No notebook, os municípios sem foco ficam numa cor própria, fora das classes.

**A paleta.** Uma variável que vai de pouco a muito pede uma paleta **sequencial**, de uma só cor que escurece. Uma variável com um ponto central de interesse (acima ou abaixo da média, ganho ou perda) pede uma paleta **divergente**.

Agregar também muda o mapa. A taxa de uma região é o total de focos dividido pela área total, e não a média das taxas dos municípios. E o resultado de uma análise pode mudar só porque mudou a unidade de agregação (municípios, regiões, células de uma grade): é o **problema da unidade de área modificável** (Openshaw, 1984), que volta no encontro 6.

## 6. Prática

Abra o [notebook do encontro 4](../notebooks/encontro04_vetor.ipynb) no Colab. Ele baixa a malha conferindo o hash, mostra as geometrias e o WKT, calcula as áreas dos municípios em três projeções, junta os focos aos municípios pela posição, compara a contagem com a taxa por área em mapas coropléticos e termina agregando por região.

## Para casa

1. Refaça a contagem e a taxa só com os focos do grupo "outros minutos" do encontro 3. O mapa de taxa muda?
2. Use `buffer` e `gpd.overlay` para achar que parte de cada município fica a menos de 50 km de São Luís. Em que sistema de referência o *buffer* deve ser calculado, e por quê?
3. Escolha um esquema de classes para o mapa de taxa e escreva duas frases justificando a escolha para um leitor que não conhece o dado.

## Leitura de apoio

- Costa (2026b), caps. 1 (datum e projeções), 4 (tipos de dados), 5 e 7 (seleção e processamento vetorial); cap. 15 (operações espaciais no PostGIS), como referência conceitual.
- Costa (2026a), caps. 6, 7 e 15.
- Rey, Arribas-Bel e Wolf (2023), caps. 3 e 5.

## Referências

CÂMARA, G.; DAVIS, C.; MONTEIRO, A. M. V. (ed.). *Introdução à Ciência da Geoinformação*. São José dos Campos: INPE, 2001. (INPE-10506-RPQ/249).

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Introdução ao Geoprocessamento e Sensoriamento Remoto*. São Luís: LambdaGeo/UFMA, 2026b. Disponível em: <https://lambdageo-edu.github.io/book-geoprocessamento-e-sensoriamento-remoto/>.

IBGE. *Malha Municipal 2025*. Rio de Janeiro: IBGE, 2025.

OPENSHAW, S. *The Modifiable Areal Unit Problem*. Norwich: Geo Books, 1984. (Concepts and Techniques in Modern Geography, 38). **(a conferir)**

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.
