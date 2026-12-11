# Dados

Dados que os notebooks da disciplina leem deste repositório. Os demais (PIB, população, focos de calor, lista de municípios) são lidos de *commits* fixos dos repositórios de origem, com o hash conferido.

## `municipios_ma.gpkg`

Municípios do Maranhão, em GeoPackage, com duas camadas:

| Camada | Geometria | Colunas |
| --- | --- | --- |
| `limites` | polígonos dos 217 municípios | `codigo_ibge`, `nome`, `mesorregiao`, `microrregiao`, `area_1997_km2` |
| `sedes` | pontos das sedes municipais | `codigo_ibge`, `nome` |

- **Sistema de referência:** WGS 84, coordenadas geográficas (EPSG:4326).
- **Origem:** malha municipal do IBGE, revisão 2002.2, redistribuída pela GISMAPS (atualização de 21/06/2005), como está no arquivo `dadosbdgeo.zip` do livro *Introdução ao Geoprocessamento e Sensoriamento Remoto* (LambdaGeo/UFMA), *commit* `f1531f2`, SHA-256 `d78b630f…`.
- **Como foi gerado:** `python scripts/preparar_malha_ma.py`, que baixa o arquivo de origem, confere o hash, filtra o Maranhão (código da UF 21) e renomeia as colunas. O GeoPackage grava a data de criação, então cada geração tem um hash diferente; os notebooks conferem o hash do arquivo guardado neste repositório.

**Cuidados:**

- É a malha de **2002**. Os limites municipais foram revistos pelo IBGE depois disso, e a área calculada a partir destes polígonos não é a área oficial atual. Para análises de pesquisa, use a malha municipal mais recente do IBGE.
- A coluna `area_1997_km2` é a área informada na fonte, de 1997; ela também difere da área calculada dos polígonos.
- As mesorregiões e microrregiões foram substituídas pelas regiões geográficas imediatas e intermediárias do IBGE em 2017; aqui servem para agrupar municípios, não como divisão regional vigente.
