# 1. O que é ciência de dados geoespaciais

Estas notas acompanham o primeiro encontro e mostram o caminho da disciplina inteira: o que torna um dado geográfico, por que ele pede métodos próprios, que ferramentas e fontes vamos usar e como passamos da análise à simulação. A seção 7 é a prática do dia, num notebook que abre no navegador. Os termos em **negrito** voltam ao longo dos encontros, e as referências completas estão no fim.

## 1. Dado com localização

Um **dado geográfico** tem três partes: um **atributo** (o que se mediu), uma **localização** (onde) e um **tempo** (quando) (Longley et al., 2013). "Em 5 de setembro de 2026, um satélite detectou um foco de calor com potência radiativa de 120 MW em −5,78°, −45,08°, no município de Barra do Corda" tem as três; é uma linha da tabela que usamos hoje, do Banco de Dados de Queimadas do INPE (Setzer, Morelli e Souza, 2019). Muitas vezes uma das partes fica implícita: em "o PIB de Imperatriz em 2021", a localização está no nome do município.

O exemplo clássico da força da localização é o de John Snow, que marcou num mapa as mortes por cólera no bairro londrino de Soho em 1854 e mostrou que elas se concentravam em torno de uma bomba d'água pública, contra a teoria então dominante de que a doença se transmitia pelo ar (Snow, 1855). O mapa não ilustrou a descoberta: foi parte do argumento. O capítulo 1 do livro *Introdução ao Geoprocessamento e Sensoriamento Remoto* (Costa, 2026b) conta essa história e apresenta os conceitos de cartografia (datum, projeção, sistema de referência) que retomamos no encontro 4.

O tratamento computacional desse tipo de dado tem uma longa história. No Brasil, o **geoprocessamento** é definido como a disciplina que usa técnicas matemáticas e computacionais para tratar a informação geográfica (Câmara, Davis e Monteiro, 2001). Goodchild (1992) chamou de **ciência da informação geográfica** o estudo das questões fundamentais por trás dos sistemas de informação geográfica (SIG): representação, incerteza, análise.

**Ciência de dados geoespaciais** é o encontro dessa tradição com a ciência de dados. Singleton e Arribas-Bel (2021) defendem que a geografia tem a contribuir com a ciência de dados quando os problemas são espacialmente explícitos (escala, dependência espacial, agregação), e que a geografia tem a aprender com ela: programação, dados novos e grandes, reprodutibilidade. Rey, Arribas-Bel e Wolf (2023) organizam a área como um percurso em Python, dos dados à análise; esta disciplina segue um percurso parecido, com dados brasileiros, e acrescenta no fim a simulação.

## 2. A primeira lei da geografia

Se a localização importa, é porque os fenômenos não se distribuem ao acaso no espaço. Tobler (1970) enunciou isso, quase de passagem, num artigo sobre simulação do crescimento urbano de Detroit, como a **primeira lei da geografia**: todas as coisas estão relacionadas, mas coisas próximas estão mais relacionadas do que coisas distantes.

A lei tem uma consequência que atravessa a disciplina. A estatística comum supõe que as observações são **independentes**: saber o valor de uma não diz nada sobre a outra. Com dados geográficos isso raramente vale. Um município desmatado tende a ter vizinhos desmatados; um foco de queimada tende a ter outros por perto. Anselin (1989) aponta essa **dependência espacial**, junto com a **heterogeneidade espacial** (as relações mudam de lugar para lugar), como o que torna os dados espaciais "especiais" e exige métodos próprios (Druck et al., 2004):

- **padrões de pontos** (encontro 7): os focos estão agrupados ou espalhados ao acaso?
- **autocorrelação espacial** (encontro 8): um valor se parece com o dos vizinhos mais do que o acaso explicaria?
- **regressão espacial** (encontro 9): o que explica o padrão, e o que sobra quando a dependência é levada em conta?

Uma segunda ideia vem junto: a **escala**. O mesmo dado agregado em municípios, em células de 25 km ou em células de 100 km produz mapas diferentes, às vezes com conclusões diferentes. Openshaw (1984) chamou isso de **problema da unidade de área modificável**: as unidades em que os dados são agregados são, em grande parte, arbitrárias, e os resultados dependem delas. A prática de hoje mostra o efeito em poucos minutos.

## 3. Do padrão ao processo

A análise espacial descreve **padrões**: onde há mais focos, que municípios formam agrupamentos, que variáveis estão associadas ao desmatamento. Um padrão, porém, é o resultado de um **processo**: o fogo que se espalha de uma vegetação para a vizinha, o desmatamento que avança a partir das estradas.

Um **modelo dinâmico espacial** é uma hipótese sobre esse processo, escrita de forma que o computador a execute: um **estado** (o que cada célula guarda), uma **regra** (como o estado muda, muitas vezes dependendo dos vizinhos) e um **relógio** (quando a regra é aplicada). Rodar o modelo é perguntar o que a hipótese implica; comparar o resultado com o mapa observado é perguntar se ela se sustenta. O artigo em que Tobler enunciou a primeira lei era, ele próprio, um modelo desse tipo: uma simulação do crescimento da população de Detroit (Tobler, 1970).

O modelo de fogo da prática de hoje mostra uma propriedade típica desses modelos. Numa grade em que cada célula tem vegetação com uma certa probabilidade, o fogo atravessa a grade só quando essa densidade passa de um **limiar**: abaixo dele, o fogo se apaga sozinho; acima, consome quase tudo. Na teoria da percolação, esse limiar é de cerca de 0,593 para uma grade quadrada com vizinhança de quatro células (Stauffer e Aharony, 1992). Ele não está escrito em nenhuma regra: surge da interação entre as células.

A disciplina termina com quatro encontros sobre modelos (10 a 13), e eles usam o que veio antes: a **grade** do encontro 6, a **vizinhança** do encontro 8 e a **regressão** do encontro 9, que vira a regra de onde o desmatamento acontece. As ferramentas são o DisSModel e o DisSLUCC, desenvolvidos no LambdaGeo (Costa et al., 2026).

## 4. Ferramentas

| Ferramenta | Para que serve | Onde aparece |
| --- | --- | --- |
| SIG de mesa (QGIS, TerraView, ArcGIS) | ver, editar e compor mapas com o mouse | referência; quem já usa pode conferir resultados nele |
| Google Earth Engine | processar grandes coleções de imagens na nuvem | livro de geoprocessamento; fora desta disciplina |
| Banco de dados geográfico (PostGIS) | guardar e consultar dados espaciais com SQL | livro de geoprocessamento; fora desta disciplina |
| **Python** e Jupyter | escrever a análise como programa, do dado ao resultado | todos os encontros |
| pandas, GeoPandas, rasterio, xarray | tabelas, vetores, rasters e séries de imagens | encontros 2 a 6 |
| PySAL (libpysal, esda, pointpats, spreg) | pesos espaciais, autocorrelação, pontos, regressão (Rey e Anselin, 2007) | encontros 7 a 9 |
| DisSModel e DisSLUCC | modelos dinâmicos espaciais e de mudança de uso da terra | encontros 10 a 13 |
| R (sf, terra, spdep) | o mesmo ecossistema, em outra linguagem | não usado; muitos artigos da área usam |

**Por que programar, se o SIG faz o mapa?** Porque o programa registra cada passo. Quem recebe o notebook vê de onde veio o dado, o que foi filtrado, que parâmetro foi usado, e consegue rodar tudo de novo. Com cliques, esse registro se perde. Brunsdon e Comber (2021) observam uma virada da análise espacial na direção do código aberto e da programação, em vez de programas fechados cujo funcionamento interno o usuário não vê, e argumentam que só assim problemas como o da unidade de área modificável podem ser examinados por outros. Obter o mesmo resultado com os mesmos dados, o mesmo código e as mesmas condições é o que se chama **reprodutibilidade** (NASEM, 2019), tema do encontro 3.

## 5. Dados abertos brasileiros

O Brasil tem uma oferta grande de dados geográficos abertos. Os que usamos na disciplina:

| Fonte | O que tem | Encontros |
| --- | --- | --- |
| IBGE | malhas de municípios e estados; PIB e população dos municípios | 2, 4, 8, 9 |
| BDQueimadas (INPE) | focos de calor detectados por satélite desde 1998 (Setzer, Morelli e Souza, 2019) | 1, 4, 7 |
| MapBiomas | uso e cobertura da terra, anual, desde 1985, a 30 m (Souza et al., 2020) | 5, 6 |
| Brazil Data Cube (INPE) | séries temporais de imagens prontas para análise (Ferreira et al., 2020) | 5 |
| PRODES (INPE) | desmatamento anual na Amazônia e no Cerrado | projeto |
| LuccME (INPE) | dados de estudos de mudança de uso da terra na Amazônia | 9, 12, 13 |

O anexo *Fontes de Dados Geográficos* do livro de geoprocessamento (Costa, 2026b) lista muitas outras, com os endereços. Antes de usar qualquer dado, confira a **fonte** e a data, o **sistema de referência**, a **resolução** ou escala e a **licença**.

Um cuidado específico com os focos de calor: um **foco** é a detecção de uma temperatura alta num pixel de uma imagem de satélite, e não um incêndio. Um mesmo fogo pode ser detectado por vários satélites e em várias passagens, e um foco pode não ser fogo em vegetação. O encontro 7 volta a isso.

## 6. Como os encontros funcionam

Cada encontro tem uma exposição curta e uma prática num notebook Jupyter, que você termina em casa. Os notebooks abrem no Google Colab pelo selo no topo, sem instalar nada. No Colab, use *Arquivo → Salvar uma cópia no Drive* antes de mudar qualquer coisa.

Duas marcas indicam o que fazer nas células:

- 🔧 troque um valor e rode de novo;
- ✏️ responda à pergunta.

Nos primeiros encontros você escreve código desde o início, com células para completar. A partir do encontro 7, o código das técnicas vem pronto, e o trabalho é interpretar o resultado.

## 7. Prática: do dado ao processo em quatro passos

Abra o [notebook do encontro 1](../notebooks/encontro01_vitrine.ipynb) no Colab e rode as células em ordem. Você não precisa entender o código hoje: ele mostra, em pequeno, o que a disciplina inteira vai fazer com os focos de queimada do Maranhão.

1. **O dado:** a tabela de focos e o mapa dos pontos.
2. **O padrão:** onde os focos se concentram.
3. **A grade:** os focos contados em células, e o que muda quando a célula muda de tamanho.
4. **O processo:** um modelo de fogo que se espalha numa floresta, e o limiar em que ele deixa de se apagar sozinho.

## Para casa

1. Escolha um fenômeno com localização que interesse a você (de preferência ligado à sua pesquisa) e escreva três linhas: o que você quer saber, onde e em que período, e de que fonte viriam os dados. Esse texto é o ponto de partida do seu projeto.
2. Leia Singleton e Arribas-Bel (2021) e responda em um parágrafo: qual dos problemas que os autores apontam na relação entre geografia e ciência de dados aparece no seu tema?

## Leitura de apoio

- Costa (2026b), cap. 1 e anexo *Fontes de Dados Geográficos*.
- Costa (2026a), cap. 1.
- Singleton e Arribas-Bel (2021).
- Rey, Arribas-Bel e Wolf (2023), cap. 1.
- Câmara, Davis e Monteiro (2001), cap. 1.

## Referências

ANSELIN, L. *What is special about spatial data? Alternative perspectives on spatial data analysis*. Santa Barbara: National Center for Geographic Information and Analysis, 1989. (Technical Report 89-4). Disponível em: <https://escholarship.org/uc/item/3ph5k0d4>.

BRUNSDON, C.; COMBER, A. Opening practice: supporting reproducibility and critical spatial data science. *Journal of Geographical Systems*, v. 23, n. 4, p. 477–496, 2021. DOI: 10.1007/s10109-020-00334-2.

CÂMARA, G.; DAVIS, C.; MONTEIRO, A. M. V. (ed.). *Introdução à Ciência da Geoinformação*. São José dos Campos: INPE, 2001. (INPE-10506-RPQ/249).

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Introdução ao Geoprocessamento e Sensoriamento Remoto*. São Luís: LambdaGeo/UFMA, 2026b. Disponível em: <https://lambdageo-edu.github.io/book-geoprocessamento-e-sensoriamento-remoto/>.

COSTA, S. S.; SANTOS JUNIOR, N. J.; SOUSA, F. M.; BEZERRA, D. S. DisSModel: a Python framework for spatially explicit dynamic modeling. *Journal of Open Source Software*, v. 11, n. 128, 10827, 2026. DOI: 10.21105/joss.10827.

DRUCK, S.; CARVALHO, M. S.; CÂMARA, G.; MONTEIRO, A. M. V. (ed.). *Análise Espacial de Dados Geográficos*. Planaltina: Embrapa, 2004.

FERREIRA, K. R. et al. Earth observation data cubes for Brazil: requirements, methodology and products. *Remote Sensing*, v. 12, n. 24, 4033, 2020. DOI: 10.3390/rs12244033.

GOODCHILD, M. F. Geographical information science. *International Journal of Geographical Information Systems*, v. 6, n. 1, p. 31–45, 1992. DOI: 10.1080/02693799208901893.

LONGLEY, P. A.; GOODCHILD, M. F.; MAGUIRE, D. J.; RHIND, D. W. *Sistemas e Ciência da Informação Geográfica*. 3. ed. Porto Alegre: Bookman, 2013.

NATIONAL ACADEMIES OF SCIENCES, ENGINEERING, AND MEDICINE (NASEM). *Reproducibility and Replicability in Science*. Washington: The National Academies Press, 2019. DOI: 10.17226/25303.

OPENSHAW, S. *The Modifiable Areal Unit Problem*. Norwich: Geo Books, 1984. (Concepts and Techniques in Modern Geography, 38).

REY, S. J.; ANSELIN, L. PySAL: a Python library of spatial analytical methods. *The Review of Regional Studies*, v. 37, n. 1, p. 5–27, 2007. DOI: 10.52324/001c.8285.

REY, S. J.; ARRIBAS-BEL, D.; WOLF, L. J. *Geographic Data Science with Python*. Boca Raton: Chapman & Hall/CRC, 2023. Versão aberta: <https://geographicdata.science/book>.

SETZER, A.; MORELLI, F.; SOUZA, J. C. O banco de dados de queimadas do INPE. *Biodiversidade Brasileira*, v. 9, n. 1, p. 239, 2019.

SINGLETON, A.; ARRIBAS-BEL, D. Geographic data science. *Geographical Analysis*, v. 53, n. 1, p. 61–75, 2021. DOI: 10.1111/gean.12194.

SNOW, J. *On the Mode of Communication of Cholera*. 2. ed. London: John Churchill, 1855.

SOUZA, C. M., Jr. et al. Reconstructing three decades of land use and land cover changes in Brazilian biomes with Landsat archive and Earth Engine. *Remote Sensing*, v. 12, n. 17, 2735, 2020. DOI: 10.3390/rs12172735.

STAUFFER, D.; AHARONY, A. *Introduction to Percolation Theory*. 2. ed. London: Taylor & Francis, 1992.

TOBLER, W. R. A computer movie simulating urban growth in the Detroit region. *Economic Geography*, v. 46, supl., p. 234–240, 1970. DOI: 10.2307/143141.
