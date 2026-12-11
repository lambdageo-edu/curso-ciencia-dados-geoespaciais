# Dados

Cópias, sem nenhuma alteração, de arquivos que os notebooks usam. Cada notebook baixa o arquivo da **fonte original** e confere o hash SHA-256; se a fonte estiver fora do ar ou tiver trocado o arquivo, usa a cópia daqui, que tem o mesmo hash. Os demais dados (PIB, população, focos de calor, lista de municípios) são lidos de *commits* fixos dos repositórios de origem.

## `MA_Municipios_2025.zip`

Malha Municipal Digital 2025 do IBGE para o Maranhão: os limites dos 217 municípios, em *shapefile*.

- **Fonte:** IBGE, Malha Municipal 2025. <https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2025/UFs/MA/MA_Municipios_2025.zip>
- **SHA-256:** `6eb7b25dfdb82aa57f664f3b5101542011cd4b5aeee44c9f1cc41afc7b75a53e`
- **Sistema de referência:** SIRGAS 2000, coordenadas geográficas (EPSG:4674).
- **Colunas:** código e nome do município (`CD_MUN`, `NM_MUN`), região geográfica imediata e intermediária (`CD_RGI`, `NM_RGI`, `CD_RGINT`, `NM_RGINT`), UF e grande região, concentração urbana (`CD_CONCURB`, `NM_CONCURB`) e área oficial em km² (`AREA_KM2`).
- **Uso:** o arquivo `LEIA-ME.txt` dentro do zip remete à nota metodológica do IBGE (*Informações técnicas e legais para a utilização dos dados publicados*), na seção Publicações → Malha Municipal do portal de malhas territoriais do IBGE. Leia antes de usar os dados em pesquisa.

A malha tem cerca de 810 mil vértices. Não a simplifique antes de calcular vizinhanças: simplificar cada polígono separadamente abre frestas entre municípios vizinhos, e eles deixam de ser contíguos.
