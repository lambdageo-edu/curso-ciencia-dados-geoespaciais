"""Recorta os municípios do Maranhão da malha do livro de geoprocessamento e grava dados/municipios_ma.gpkg.

Fonte: dadosbdgeo.zip do livro *Introdução ao Geoprocessamento e Sensoriamento Remoto* (LambdaGeo/UFMA),
commit f1531f2. A malha é a do IBGE, revisão 2002.2, redistribuída pela GISMAPS (ver dados/README.md).

Uso: python scripts/preparar_malha_ma.py
"""
import hashlib
import io
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import geopandas as gpd

URL = ("https://raw.githubusercontent.com/lambdageo-edu/book-geoprocessamento-e-sensoriamento-remoto/"
       "f1531f2aaba8c86d1a9a79c1eae9880f029c4648/docs/dados/dadosbdgeo.zip")
SHA256 = "d78b630f27690c5376f149f4ba31bce06831e8c9cc4ed59cd555f617c620c1f9"
SAIDA = Path(__file__).resolve().parent.parent / "dados" / "municipios_ma.gpkg"

conteudo = urllib.request.urlopen(URL).read()
obtido = hashlib.sha256(conteudo).hexdigest()
if obtido != SHA256:
    raise SystemExit(f"hash diferente do esperado: {obtido}")

with tempfile.TemporaryDirectory() as pasta:
    zipfile.ZipFile(io.BytesIO(conteudo)).extractall(pasta)
    base = Path(pasta) / "dadosbdgeo" / "municipios_br"
    limites = gpd.read_file(base / "municipios_br.shp")
    sedes = gpd.read_file(base / "sede_municipios.shp")

limites = limites[limites["CODIGO_UF"].astype(str) == "21"]
limites = gpd.GeoDataFrame({
    "codigo_ibge": limites["CODIGO_MUN"].astype(int),
    "nome": limites["NOME_2"],
    "mesorregiao": limites["NOMEMESO"].str.title(),
    "microrregiao": limites["NOMEMICRO"].str.title(),
    "area_1997_km2": limites["AREA_1997"].astype(float),
}, geometry=limites.geometry.values, crs=limites.crs).sort_values("codigo_ibge")

sedes = sedes[sedes["CODUF"].astype(str) == "21"]
sedes = gpd.GeoDataFrame({
    "codigo_ibge": sedes["CODMUNIC"].astype(int),
    "nome": sedes["NOMEMUNIC"],
}, geometry=sedes.geometry.values, crs=sedes.crs).sort_values("codigo_ibge")

assert len(limites) == 217 and len(sedes) == 217, (len(limites), len(sedes))
assert limites.is_valid.all()

SAIDA.parent.mkdir(exist_ok=True)
SAIDA.unlink(missing_ok=True)
limites.to_file(SAIDA, layer="limites", driver="GPKG")
sedes.to_file(SAIDA, layer="sedes", driver="GPKG")
print(f"{SAIDA.name}: {len(limites)} limites e {len(sedes)} sedes, {limites.crs}")
print("sha256:", hashlib.sha256(SAIDA.read_bytes()).hexdigest())
