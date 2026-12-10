# 1. O que é ciência de dados geoespaciais

Estas notas acompanham o primeiro encontro e mostram o caminho da disciplina inteira: o que torna um dado geográfico, por que ele pede métodos próprios, que ferramentas e fontes vamos usar e como passamos da análise à simulação. A seção 7 é a prática do dia, num notebook que abre no navegador. Os termos em **negrito** voltam ao longo dos encontros.

## 1. Dado com localização

Um **dado geográfico** tem três partes: um **atributo** (o que se mediu), uma **localização** (onde) e um **tempo** (quando). "Em 5 de setembro de 2026, o satélite detectou um foco de calor com potência de 120 MW em −5,78°, −45,08°, no município de Barra do Corda" tem as três. Muitas vezes uma delas fica implícita: em "o PIB de Imperatriz em 2021", a localização está no nome do município.

O exemplo clássico da força da localização é o de John Snow, que em 1854 marcou num mapa as casas das vítimas de cólera em Londres e viu os casos se concentrarem em torno de uma bomba d'água. O mapa não ilustrou a descoberta: foi o instrumento dela. O capítulo 1 do livro *Introdução ao Geoprocessamento e Sensoriamento Remoto* conta essa história e apresenta os conceitos de cartografia (datum, projeção, sistema de referência) que retomamos no encontro 4.

**Ciência de dados geoespaciais** é a ciência de dados aplicada a esse tipo de dado: obter, limpar, cruzar, visualizar e analisar dados com localização, com programas, de forma que outra pessoa consiga repetir o que foi feito (Singleton e Arribas-Bel, 2021). Ela junta duas tradições: a da ciência de dados (Python, tabelas, estatística, reprodutibilidade) e a do geoprocessamento e da análise espacial, que no Brasil tem uma escola própria no INPE (Câmara et al., 2001; Druck et al., 2004).

## 2. A primeira lei da geografia

Se a localização importa, é porque os fenômenos não se distribuem ao acaso no espaço. Waldo Tobler resumiu isso na **primeira lei da geografia** (1970): *todas as coisas estão relacionadas, mas coisas próximas estão mais relacionadas do que coisas distantes*.

A lei tem uma consequência prática que atravessa a disciplina. A estatística comum supõe que as observações são **independentes**: saber o valor de uma não diz nada sobre a outra. Com dados geográficos isso raramente vale. Um município desmatado tende a ter vizinhos desmatados; um foco de queimada tende a ter outros por perto. Essa **dependência espacial** é, ao mesmo tempo, o que torna os dados geográficos interessantes e o que exige métodos próprios:

- **Padrões de pontos** (encontro 7): os focos estão agrupados ou espalhados ao acaso?
- **Autocorrelação espacial** (encontro 8): um valor se parece com o dos vizinhos mais do que o acaso explicaria?
- **Regressão espacial** (encontro 9): o que explica o padrão, e o que sobra quando a dependência é levada em conta?

Uma segunda ideia vem junto: a **escala**. O mesmo dado agregado em municípios, em células de 10 km ou em células de 50 km produz mapas diferentes, às vezes com conclusões diferentes. A prática de hoje mostra isso em poucos minutos.

## 3. Do padrão ao processo

A análise espacial descreve **padrões**: onde há mais focos, que municípios formam agrupamentos, que variáveis estão associadas ao desmatamento. Um padrão, porém, é o resultado de um **processo**: o fogo que se espalha de uma vegetação para a vizinha, o desmatamento que avança a partir das estradas.

Um **modelo dinâmico espacial** é uma hipótese sobre esse processo, escrita de forma que o computador a execute: um **estado** (o que cada célula guarda), uma **regra** (como o estado muda, muitas vezes dependendo dos vizinhos) e um **relógio** (quando a regra é aplicada). Rodar o modelo é perguntar o que a hipótese implica; comparar o resultado com o mapa observado é perguntar se ela se sustenta.

A disciplina termina com quatro encontros sobre isso (10 a 13), e eles usam o que veio antes: a **grade** do encontro 6, a **vizinhança** do encontro 8 e a **regressão** do encontro 9, que vira a regra de onde o desmatamento acontece.

## 4. Ferramentas

| Ferramenta | Para que serve | Onde aparece |
| --- | --- | --- |
| SIG de mesa (QGIS, TerraView, ArcGIS) | ver, editar e compor mapas com o mouse | referência; quem já usa pode conferir resultados nele |
| Google Earth Engine | processar grandes coleções de imagens na nuvem | livro de geoprocessamento; fora desta disciplina |
| Banco de dados geográfico (PostGIS) | guardar e consultar dados espaciais com SQL | livro de geoprocessamento; fora desta disciplina |
| **Python** e Jupyter | escrever a análise como programa, do dado ao resultado | todos os encontros |
| pandas, GeoPandas, rasterio, xarray | tabelas, vetores, rasters e séries de imagens | encontros 2 a 6 |
| PySAL (libpysal, esda, pointpats, spreg) | pesos espaciais, autocorrelação, pontos, regressão | encontros 7 a 9 |
| DisSModel e DisSLUCC | modelos dinâmicos espaciais e de mudança de uso da terra | encontros 10 a 13 |
| R (sf, terra, spdep) | o mesmo ecossistema, em outra linguagem | não usado; muitos artigos da área usam |

**Por que programar, se o SIG faz o mapa?** Porque o programa registra cada passo. Quem recebe o notebook vê de onde veio o dado, o que foi filtrado, que parâmetro foi usado, e consegue rodar tudo de novo. Com cliques, esse registro se perde. Esse cuidado tem nome, **reprodutibilidade**, e é tema do encontro 3.

## 5. Dados abertos brasileiros

O Brasil tem uma oferta grande de dados geográficos abertos. Os que usamos na disciplina:

| Fonte | O que tem | Encontros |
| --- | --- | --- |
| IBGE | malhas de municípios e estados; PIB e população dos municípios | 2, 4, 8, 9 |
| INPE, BDQueimadas | focos de calor detectados por satélite | 1, 4, 7 |
| MapBiomas | uso e cobertura da terra, anual, desde 1985, 30 m | 5, 6 |
| Brazil Data Cube (INPE) | séries temporais de imagens prontas para análise | 5 |
| PRODES (INPE) | desmatamento anual na Amazônia e no Cerrado | projeto |
| LuccME (INPE) | dados de estudos de mudança de uso da terra na Amazônia | 9, 12, 13 |

O anexo *Fontes de Dados Geográficos* do livro de geoprocessamento lista muitas outras, com os endereços. Antes de usar qualquer dado, confira a **fonte** e a data, o **sistema de referência**, a **resolução** ou escala e a **licença**.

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

Escolha um fenômeno com localização que interesse a você (de preferência ligado à sua pesquisa ou trabalho) e escreva três linhas: o que você quer saber, onde e em que período, e de que fonte viriam os dados. Use o anexo de fontes do livro de geoprocessamento. Esse texto é o ponto de partida do seu projeto.

## Leitura de apoio

- *Introdução ao Geoprocessamento e Sensoriamento Remoto*, cap. 1 e anexo *Fontes de Dados Geográficos*.
- *Geospatial Modeling with Python*, cap. 1.
- Singleton e Arribas-Bel (2021), para a definição de ciência de dados geoespaciais.
