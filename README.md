# Ciência de Dados Geoespaciais

Material da disciplina **Ciência de Dados Geoespaciais: da análise à simulação** (LambdaGeo/UFMA), publicado como site MkDocs.

A disciplina ensina a obter, organizar, visualizar e analisar dados com localização em Python, com dados abertos brasileiros, e termina com quatro encontros de modelagem dinâmica com o [DisSModel](https://github.com/DisSModel/dissmodel). O material vem principalmente dos livros [*Geospatial Modeling with Python*](https://github.com/LambdaGeo/geospatial-modeling-python) e [*Introdução ao Geoprocessamento e Sensoriamento Remoto*](https://lambdageo-edu.github.io/book-geoprocessamento-e-sensoriamento-remoto/), e da disciplina [*Modelagem Dinâmica Espacial*](https://github.com/lambdageo-edu/curso-modelagem-dinamica-espacial).

O repositório traz só o material do aluno, um encontro por página. O plano da disciplina (cronograma, avaliação, projeto) fica fora daqui.

Estado: em preparação. Os encontros 1 a 3 têm notas de aula e notebook; os encontros 4 a 13 têm por enquanto a página com conteúdo, prática e leitura.

## Conteúdo

```
dados/              dados guardados no repositório (ver dados/README.md)
docs/
  index.md          apresentação e lista dos encontros
  encontros/        uma página por encontro (1 a 13)
  notebooks/        os notebooks dos encontros, já executados
  bibliografia.md
scripts/
  build_encontroNN.py      gera o notebook de cada encontro
  executar_notebooks.py    gera, executa e grava em docs/notebooks/
  preparar_malha_ma.py     gera dados/municipios_ma.gpkg a partir da fonte
```

## Rodar ou regenerar os notebooks

```bash
pip install -r requirements-notebooks.txt
make notebooks        # regenera a partir de scripts/ e reexecuta
```

Os notebooks leem os dados de commits fixos no GitHub e precisam de acesso a `raw.githubusercontent.com`.

## Ver o site localmente

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make serve            # http://127.0.0.1:8000
make build            # mkdocs build --strict
```

## Publicação

O workflow `.github/workflows/site.yml` roda `mkdocs build --strict` em todo pull request e, a cada push na `main`, publica o site na branch `gh-pages`.
