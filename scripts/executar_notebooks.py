"""Gera e executa os notebooks dos encontros.

Cada `build_encontroNN.py` escreve um notebook; este script o executa numa pasta
temporária (alguns notebooks criam arquivos) e grava a versão
executada em `docs/notebooks/`, que é a que o site mostra.

Células com a tag `raises-exception` mostram um erro de propósito. Células com a
tag `sem-saida-no-site` leem dados de fora do GitHub e ficam sem saída no site.

Uso:
    python scripts/executar_notebooks.py            # todos
    python scripts/executar_notebooks.py 05 06      # só alguns
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "notebooks"

ENCONTROS = {
    "01": "encontro01_vitrine",
    "02": "encontro02_python_pandas",
    "03": "encontro03_limpeza_exploracao",
    "04": "encontro04_vetor",
    "05": "encontro05_raster",
    "06": "encontro06_grade",
    "07": "encontro07_pontos",
    "08": "encontro08_autocorrelacao",
    "09": "encontro09_regressao",
    "10": "encontro10_dinamica_sistemas",
    "11": "encontro11_automatos_celulares",
    "12": "encontro12_mudanca_uso_terra",
    "13": "encontro13_validacao_cenarios",
}


def executar(numero: str) -> None:
    nome = ENCONTROS[numero]
    gerador = RAIZ / "scripts" / f"build_encontro{numero}.py"
    with tempfile.TemporaryDirectory() as pasta:
        caminho = Path(pasta) / f"{nome}.ipynb"
        subprocess.run([sys.executable, str(gerador), str(caminho)], check=True)
        nb = nbformat.read(caminho, as_version=4)
        inicio = time.perf_counter()
        NotebookClient(nb, timeout=600, kernel_name="python3", allow_errors=True,
                       resources={"metadata": {"path": pasta}}).execute()
        erros = 0
        for c in nb.cells:
            tags = c.get("metadata", {}).get("tags", [])
            if "sem-saida-no-site" in tags:        # dependem de rede externa
                c.outputs, c.execution_count = [], None
            elif "raises-exception" not in tags:   # erros de propósito ficam
                erros += sum(o.get("output_type") == "error" for o in c.get("outputs", []))
        if erros:
            raise SystemExit(f"{nome}: {erros} célula(s) com erro")
        nbformat.write(nb, SAIDA / f"{nome}.ipynb")
        print(f"{nome}: ok em {time.perf_counter() - inicio:.0f} s")


if __name__ == "__main__":
    for n in sys.argv[1:] or ENCONTROS:
        executar(n)
