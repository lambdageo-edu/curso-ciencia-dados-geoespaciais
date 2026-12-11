"""Trecho de código, comum aos notebooks a partir do encontro 4, que baixa os dados conferindo o hash.

Cada arquivo tem uma lista de endereços: primeiro a fonte original, depois a cópia neste repositório
(mesmo arquivo, mesmo hash). O notebook usa o primeiro endereço que responder com o hash certo.
"""

REPO = ("https://raw.githubusercontent.com/lambdageo-edu/curso-ciencia-dados-geoespaciais/"
        "6576695deca5edcebba1453d48b6f62b50f855c2/dados/")
LIVRO = ("https://raw.githubusercontent.com/LambdaGeo/geospatial-modeling-python/"
         "893b27046bdfac620eaaad14926fe2c3897d681b/docs/part2/")
GOLDENS = "https://raw.githubusercontent.com/LambdaGeo/luccme-goldens/v1.1.0/sources/labs/data/"
NOMES = ("https://raw.githubusercontent.com/kelvins/municipios-brasileiros/"
         "503e2f70bbf1b4b7ec0b1f68b09086ccc38fe861/csv/municipios.csv")

FONTES = {
    "MA_Municipios_2025.zip": (
        ["https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/"
         "municipio_2025/UFs/MA/MA_Municipios_2025.zip",
         REPO + "MA_Municipios_2025.zip"],
        "6eb7b25dfdb82aa57f664f3b5101542011cd4b5aeee44c9f1cc41afc7b75a53e"),
    "bdqueimadas_ma.csv": (
        [LIVRO + "bdqueimadas_ma.csv"],
        "f0413cf693d81ec8950e3edb858f3c1735216019aa65b387c739f981c4254dbf"),
    "pib_municipios_ma.csv": (
        [LIVRO + "pib_municipios_ma.csv"],
        "4f8b8b9ebae0d0a52cee669ec16980e5ef0ecd8eed72f07445f4a6c5e57837b2"),
    "populacao_municipios_ma.csv": (
        [LIVRO + "populacao_municipios_ma.csv"],
        "4c4755eec1e0ba1d63803dbe7bbe1ad3fabfe36252699ecc0b1d5a0008d18e23"),
    "municipios.csv": (
        [NOMES],
        "22bd03d004361329f69ddfa3f6c99cd53012aa53972a172e10b141288ad0b1fe"),
    # lab01 do LuccME (Acre, células de 25 km² com frações de uso), luccme-goldens v1.1.0,
    # DOI 10.5281/zenodo.23161342
    "csAC.shp": ([GOLDENS + "csAC.shp"], "c43ca9d839bb3e7b7c503b7e85212ab5a828f6e1710d57297dbf23afa4cbb2b1"),
    "csAC.dbf": ([GOLDENS + "csAC.dbf"], "7992ebdc67fd66a59917c26a685a36448bf9c5dc4b885bbb8c9ce5e2d55b9f8e"),
    "csAC.shx": ([GOLDENS + "csAC.shx"], "2eba45b6f20dd3eec8a7e9d401e21a14a0ab49d93edd280af485a58b2426fc98"),
    "csAC.prj": ([GOLDENS + "csAC.prj"], "e908f36376343a9fc35faf56c02ce51c3c9d59b154f617f38992c092f2ee03e9"),
}


def celula(*nomes):
    """Código da célula que define FONTES (só com os arquivos pedidos) e baixar_conferido()."""
    linhas = ["FONTES = {"]
    for nome in nomes:
        urls, sha = FONTES[nome]
        linhas.append(f'    "{nome}": (')
        linhas.append("        [" + ",\n         ".join(f'"{u}"' for u in urls) + "],")
        linhas.append(f'        "{sha}"),')
    linhas.append("}")
    return "\n".join(linhas) + '''


def baixar_conferido(nome):
    """Baixa (uma vez) da primeira fonte que responder, confere o SHA-256 e devolve o caminho local."""
    urls, esperado = FONTES[nome]
    caminho = Path("dados") / nome
    caminho.parent.mkdir(exist_ok=True)
    if caminho.exists() and hashlib.sha256(caminho.read_bytes()).hexdigest() == esperado:
        return caminho
    for url in urls:
        try:
            conteudo = urllib.request.urlopen(url, timeout=60).read()
        except OSError as erro:
            print(f"{nome}: {url.split('/')[2]} não respondeu ({type(erro).__name__}); tentando a próxima fonte")
            continue
        if hashlib.sha256(conteudo).hexdigest() == esperado:
            caminho.write_bytes(conteudo)
            print(f"{nome}: ok, de {url.split('/')[2]}")
            return caminho
        print(f"{nome}: {url.split('/')[2]} devolveu um arquivo diferente do esperado; tentando a próxima fonte")
    raise RuntimeError(f"{nome}: nenhuma fonte devolveu o arquivo esperado")'''
