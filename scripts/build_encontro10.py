"""Gera o notebook do encontro 10: dinâmica de sistemas no DisSModel, com a floresta do Acre e o registro da execução."""
import sys
import nbformat as nbf
from colab import selo

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

cells.append(md("""# Encontro 10 — Dinâmica de sistemas

**Ciência de Dados Geoespaciais · LambdaGeo/UFMA**

""" + selo("encontro10_dinamica_sistemas") + """

Até o encontro 9 o curso **descreveu padrões**: onde há mais fogo, quais municípios se parecem, que variáveis acompanham o desmatamento. Daqui em diante a pergunta muda: que **processo** gera o padrão? Um modelo dinâmico é uma hipótese sobre esse processo, escrita de um jeito que o computador pode executar. Se o modelo, rodado, produz algo parecido com o que se observa, a hipótese sobrevive (por enquanto); se não, ela precisa mudar.

Começamos sem espaço: a **dinâmica de sistemas** descreve um único lugar por **estoques** (o que se acumula) e **fluxos** (o que entra e sai a cada passo). O espaço chega no encontro 11. Hoje:

1. um estoque e um fluxo: a floresta do Acre;
2. retroalimentação de reforço e de equilíbrio;
3. o relógio do DisSModel;
4. sorteio com semente;
5. o registro da execução, que permite conferir e repetir uma rodada.

🔧 = troque um valor e rode de novo; ✏️ = responda."""))

cells.append(md("""## 0. Preparação

No Colab, a primeira célula instala o DisSModel e o pacote de dinâmica de sistemas (cerca de 1 minuto)."""))

cells.append(code("""import sys
if "google.colab" in sys.modules:
    %pip install -q "dissmodel==0.7.0" "dissmodel-sysdyn @ git+https://github.com/DisSModel/dissmodel-sysdyn.git@v0.2.0"

import contextlib
import io
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from dissmodel.core import Environment, Model
from dissmodel_sysdyn.models import PredatorPrey"""))

cells.append(md("""A função `simular` roda um modelo por alguns passos e anota numa tabela o valor das variáveis antes do primeiro passo e depois de cada um. Você só vai usá-la."""))

cells.append(code("""def simular(Modelo, inicio, fim, variaveis, **parametros):
    \"\"\"Roda `Modelo` do passo `inicio` ao `fim` (inclusive) e devolve uma tabela com as `variaveis`.\"\"\"
    env = Environment(start_time=inicio, end_time=fim)
    modelo = Modelo(**parametros)
    linhas = [{"passo": inicio - 1, **{v: getattr(modelo, v) for v in variaveis}}]

    class Anotador(Model):              # criado depois do modelo, roda depois dele a cada passo
        def execute(self):
            linhas.append({"passo": self.env.now(), **{v: getattr(modelo, v) for v in variaveis}})

    Anotador()
    with contextlib.redirect_stdout(io.StringIO()):    # o Environment escreve uma linha ao começar
        env.run()
    return pd.DataFrame(linhas).set_index("passo")"""))

cells.append(md("""## 1. Um estoque e um fluxo: a floresta

Um modelo do DisSModel é uma classe com dois métodos:

- `setup`: guarda o estado inicial e os parâmetros (roda uma vez);
- `execute`: o que acontece a cada passo.

Neste, a cada ano uma **fração** da floresta é desmatada (fluxo de saída) e uma área **fixa** se regenera (fluxo de entrada). São oito linhas:"""))

cells.append(code("""class Floresta(Model):
    def setup(self, floresta=1000.0, taxa=0.02, regeneracao=5.0):
        self.floresta = floresta          # estoque (km²)
        self.taxa = taxa                  # fração desmatada por ano
        self.regeneracao = regeneracao    # km² que voltam por ano

    def execute(self):
        self.floresta = self.floresta - self.taxa * self.floresta + self.regeneracao


ax = simular(Floresta, 1, 150, ["floresta"]).plot(ylabel="km²", xlabel="ano", legend=False)
ax.axhline(5 / 0.02, color="gray", ls="--")
ax.set_title("A floresta para num equilíbrio");"""))

cells.append(md("""A floresta não vai a zero: para no **equilíbrio**, onde o que sai é igual ao que entra.

taxa × floresta = regeneração  →  floresta = regeneração / taxa = 5 / 0,02 = **250 km²**

✏️ **Pergunta 1.** Uma política reduz a taxa de 2% para 1% ao ano. Qual o novo equilíbrio? Calcule, e confirme mudando `taxa` na chamada (`simular(Floresta, 1, 150, ["floresta"], taxa=0.01)`).

### O mesmo modelo, com os números do Acre

No lab01 do LuccME, que usamos no encontro 9, o Acre tinha 137.878 km² de floresta em 2008 e perdia cerca de 256 km² por ano até 2011, e 286 km² por ano de 2012 a 2014. Com a nossa floresta: taxa de 256 / 137.878 ≈ 0,19% ao ano, sem regeneração."""))

cells.append(code("""FLORESTA_2008 = 137_878.0
TAXA_ACRE = 256 / FLORESTA_2008                  # 🔧 experimente 286 / FLORESTA_2008
lab01 = pd.Series([137878.2, 137622.2, 137366.3, 137110.3, 136824.7, 136539.0, 136253.4],
                  index=range(2008, 2015), name="demanda do lab01")

acre = simular(Floresta, 2009, 2050, ["floresta"], floresta=FLORESTA_2008, taxa=TAXA_ACRE, regeneracao=0)
ax = acre["floresta"].plot(label="modelo, taxa constante", ylabel="floresta (km²)", xlabel="ano")
lab01.plot(ax=ax, marker="o", ls="", label="demanda do lab01")
ax.legend(); ax.set_title("Floresta do Acre");
print(f"floresta em 2050: {acre.loc[2050, 'floresta']:,.0f} km²")"""))

cells.append(md("""Este modelo não sabe **onde** a floresta é cortada; diz só **quanto**. No modelo de mudança de uso da terra (encontro 12), essa peça tem nome: a **demanda**. A demanda do lab01 é uma tabela escrita à mão; aqui ela vem de uma hipótese explícita (uma taxa constante), que se pode discutir e trocar.

## 2. Retroalimentação

Uma **retroalimentação** é um caminho pelo qual um estoque afeta o próprio fluxo:

- **de equilíbrio:** puxa o estoque de volta. Na floresta acima, quanto menos floresta, menos se desmata (a taxa age sobre um estoque menor);
- **de reforço:** empurra o estoque na mesma direção. Abrir uma área traz estradas, que trazem mais gente, que abre mais área.

O modelo abaixo junta as duas. A taxa de desmatamento cresce com a fração já desmatada (reforço), mas só se desmata o que ainda é floresta (equilíbrio)."""))

cells.append(code("""class Fronteira(Model):
    def setup(self, area=1000.0, desmatado=10.0, taxa_base=0.005, contagio=0.15):
        self.area, self.desmatado = area, desmatado
        self.taxa_base, self.contagio = taxa_base, contagio

    def execute(self):
        floresta = self.area - self.desmatado
        taxa = self.taxa_base + self.contagio * self.desmatado / self.area    # reforço
        self.desmatado += taxa * floresta                                     # equilíbrio: só o que resta


fig, ax = plt.subplots(figsize=(7, 4))
for contagio in [0.0, 0.15, 0.4]:               # 🔧 experimente outros valores
    r = simular(Fronteira, 1, 80, ["desmatado"], contagio=contagio)
    ax.plot(r.index, r["desmatado"], label=f"contágio = {contagio}")
ax.set(xlabel="ano", ylabel="área desmatada (km²)", title="Fronteira: reforço e equilíbrio"); ax.legend();"""))

cells.append(md("""Sem contágio, a área desmatada cresce quase em linha reta, um pouco mais devagar a cada ano, porque sobra menos floresta. Com contágio, ela tem forma de **S**: devagar enquanto há pouca área aberta, rápida no meio (o reforço domina), devagar no fim (falta floresta, o equilíbrio domina).

✏️ **Pergunta 2.** Com tempo suficiente, todas as curvas chegam à floresta toda desmatada; o que muda é **quando**. Se você só tivesse os dados de 2008 a 2014 do Acre, conseguiria dizer qual dos dois está certo?

### Dois estoques que dependem um do outro

No modelo predador-presa de Lotka e Volterra (do pacote `dissmodel-sysdyn`), as presas crescem sozinhas e morrem ao encontrar predadores; os predadores morrem sozinhos e crescem ao comer presas."""))

cells.append(code("""pp = simular(PredatorPrey, 1, 500, ["prey", "predator"])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
pp.plot(ax=a1, secondary_y="predator", title="Ao longo do tempo")
a2.plot(pp["prey"], pp["predator"])
a2.plot(1000, 80, "k*", markersize=12)
a2.set(xlabel="presas", ylabel="predadores", title="Uma variável contra a outra");"""))

cells.append(md("""As populações oscilam em torno do equilíbrio (a estrela: 1.000 presas e 80 predadores, que saem das taxas do modelo) e não chegam nele. Na floresta, começar fora do equilíbrio levava de volta a ele; aqui, não.

## 3. O relógio do DisSModel

O `Environment` é o relógio. `Environment(start_time=2009, end_time=2050)` executa os passos 2009, 2010, …, 2050, o último **inclusive**; em cada passo, chama o `execute` de cada modelo criado depois dele, **na ordem em que foram criados**. É por isso que o `Anotador` da função `simular` é criado depois do modelo: assim ele anota o estado já atualizado.

🔧 Para ver a ordem importar, troque na função `simular` a ordem das linhas `modelo = Modelo(**parametros)` e `Anotador()`. O que acontece com a tabela?

## 4. Sorteio e semente

A taxa do Acre não é constante: muda de ano para ano com o preço do boi, a fiscalização, o clima. Uma forma simples de representar isso é **sortear** a taxa de cada ano. Com sorteio, cada rodada dá um resultado diferente, e a **semente** do gerador decide qual: com a mesma semente, o mesmo sorteio."""))

cells.append(code("""class FlorestaIncerta(Model):
    def setup(self, floresta=FLORESTA_2008, taxa_media=TAXA_ACRE, taxa_desvio=0.0005, semente=None):
        self.floresta = floresta
        self.taxa_media, self.taxa_desvio = taxa_media, taxa_desvio
        self.sorteio = np.random.default_rng(semente)

    def execute(self):
        taxa = max(0.0, self.sorteio.normal(self.taxa_media, self.taxa_desvio))
        self.floresta -= taxa * self.floresta


a = simular(FlorestaIncerta, 2009, 2050, ["floresta"], semente=10)["floresta"]
b = simular(FlorestaIncerta, 2009, 2050, ["floresta"], semente=10)["floresta"]
c = simular(FlorestaIncerta, 2009, 2050, ["floresta"], semente=11)["floresta"]
print("mesma semente, mesmo resultado?    ", a.equals(b))
print("semente diferente, mesmo resultado?", a.equals(c))"""))

cells.append(code("""RODADAS = 50                     # 🔧
rodadas = pd.DataFrame({s: simular(FlorestaIncerta, 2009, 2050, ["floresta"], semente=s)["floresta"]
                        for s in range(RODADAS)})
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(rodadas.index, rodadas.values, color="gray", alpha=0.2)
ax.fill_between(rodadas.index, rodadas.quantile(0.05, axis=1), rodadas.quantile(0.95, axis=1),
                alpha=0.3, label="90% das rodadas")
ax.plot(acre.index, acre["floresta"], color="firebrick", label="taxa constante")
ax.set(xlabel="ano", ylabel="floresta (km²)", title=f"{RODADAS} rodadas com taxa sorteada"); ax.legend()
print(f"floresta em 2050: de {rodadas.loc[2050].quantile(0.05):,.0f} a {rodadas.loc[2050].quantile(0.95):,.0f} km² (90% das rodadas)")"""))

cells.append(md("""Uma rodada só mostraria uma das linhas cinza, e o leitor não saberia qual. O resultado de um modelo com sorteio é a **faixa**, e cada linha dela só se repete com a sua semente. O encontro 13 volta a isso.

## 5. O registro da execução

Para outra pessoa (ou você, daqui a um ano) conferir e repetir uma rodada, não basta o código: é preciso saber **qual entrada**, **quais parâmetros** (a semente entre eles), **qual versão** das bibliotecas, e ter uma forma de provar que o arquivo de resultado é o que a rodada gerou. O DisSModel guarda tudo isso num **registro** (Costa, 2026a, cap. 29), se o modelo for escrito como um **executor**: uma classe com três passos separados.

| Passo | O que faz | O que registra |
|---|---|---|
| `load` | lê a entrada | o hash da entrada (encontro 3) |
| `run` | roda a simulação | as métricas que você quiser |
| `save` | grava o resultado | o hash da saída |

A célula abaixo grava o executor da floresta incerta num arquivo, `floresta_acre.py`:"""))

cells.append(code("""%%writefile floresta_acre.py
import numpy as np
import pandas as pd
from dissmodel.executor import ModelExecutor


class FlorestaAcre(ModelExecutor):
    name = "floresta_acre"

    def load(self, record):
        record.source.checksum = self._sha256(record.source.uri)      # hash da entrada
        return pd.read_csv(record.source.uri)

    def run(self, dados, record):
        from dissmodel.core import Environment, Model
        p = record.parameters                                         # vêm do model.toml
        sorteio = np.random.default_rng(p["semente"])
        linhas = []

        class Floresta(Model):
            def setup(self):
                self.floresta = float(dados["floresta_km2"].iloc[-1])
            def execute(self):
                taxa = max(0.0, sorteio.normal(p["taxa_media"], p["taxa_desvio"]))
                self.floresta -= taxa * self.floresta
                linhas.append({"ano": int(self.env.now()), "floresta_km2": round(self.floresta, 3)})

        env = Environment(start_time=int(dados["ano"].iloc[-1]) + 1, end_time=p["ano_final"])
        Floresta()
        env.run()
        record.metrics["floresta_final_km2"] = linhas[-1]["floresta_km2"]
        return pd.DataFrame(linhas)

    def save(self, resultado, record):
        resultado.to_csv(record.output_path, index=False)
        record.output_sha256 = self._sha256(record.output_path)      # hash da saída
        record.status = "completed"
        return record


if __name__ == "__main__":
    from dissmodel.executor.cli import run_cli
    run_cli(FlorestaAcre)"""))

cells.append(md("""Os parâmetros não ficam no código: ficam num arquivo de configuração, `model.toml`. A entrada é a tabela da floresta do lab01, de 2008 a 2014; o modelo parte do último ano."""))

cells.append(code("""lab01.rename("floresta_km2").rename_axis("ano").reset_index().to_csv("acre_floresta.csv", index=False)

with open("model.toml", "w") as f:
    f.write(\"\"\"[model]
name = "floresta_acre"

[model.parameters]
ano_final = 2050
taxa_media = 0.00186
taxa_desvio = 0.0005
semente = 10
\"\"\")
print(open("model.toml").read())"""))

cells.append(md("""Rodamos pelo terminal (a linha começa com `!`). A opção `--preserve-output-name` mantém o nome do arquivo de saída; sem ela, o DisSModel acrescenta um identificador, para que duas rodadas nunca se sobrescrevam."""))

cells.append(code("""!python floresta_acre.py run --input acre_floresta.csv --toml model.toml --output saida/floresta.csv --preserve-output-name"""))

cells.append(md("""Ao lado da saída ficou o registro, `saida/floresta.record.json`. Veja o que ele guarda:"""))

cells.append(code("""registro = json.load(open("saida/floresta.record.json"))
print("entrada:   ", registro["source"]["uri"], registro["source"]["checksum"][:16], "...")
print("parâmetros:", registro["parameters"])
print("saída:     ", registro["output_path"], registro["artifacts"]["output"][:16], "...")
print("métricas:  ", {k: v for k, v in registro["metrics"].items() if k == "floresta_final_km2"})
print("versões:   ", registro["metrics"]["environment"]["packages"])"""))

cells.append(md("""Com o registro, duas perguntas têm resposta por um comando.

**O arquivo de saída é o que a rodada gerou?** O `verify` recalcula o hash do arquivo e compara com o registrado:"""))

cells.append(code("""!dissmodel verify saida/floresta.record.json"""))

cells.append(md("""**Se eu rodar de novo, sai o mesmo resultado?** O `reproduce` lê o registro, roda o executor outra vez com a mesma entrada e os mesmos parâmetros e compara as saídas:"""))

cells.append(code("""!dissmodel reproduce saida/floresta.record.json --module floresta_acre"""))

cells.append(md("""O veredicto `identical` diz que nem os bytes mudaram. 🔧 Mude uma linha de `saida/floresta.csv` num editor e rode o `verify` de novo.

✏️ **Pergunta 3.** O `verify` e o `reproduce` passaram. Isso prova que o modelo está **certo**, isto é, que a floresta do Acre vai mesmo seguir essa faixa? O que eles garantem, e o que não garantem?

## Para casa

1. Acrescente ao modelo `Floresta` uma segunda saída: 3 km² desmatados por ano para estradas, além da fração. Qual o novo equilíbrio? Escreva a conta antes de rodar.
2. Ajuste o `contagio` do modelo `Fronteira` para que, com `area=FLORESTA_2008 + 19_983` e `desmatado=19_983` (o Acre de 2008, sem os outros usos), ele dê cerca de 256 km² no primeiro ano. O que ele prevê para 2050, comparado com a taxa constante?
3. Rode o executor com `semente = 11` e compare as duas saídas com `!dissmodel compare saida/floresta.csv` e o novo arquivo. O que o veredicto diz?

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Caps. 17, 21, 23 e 29.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Encontros 4 e 5.

COSTA, S. S.; SANTOS JUNIOR, N. J.; SOUSA, F. M.; BEZERRA, D. S. DisSModel: a Python framework for spatially explicit dynamic modeling. *Journal of Open Source Software*, v. 11, n. 128, 10827, 2026.

FORRESTER, J. W. *Industrial Dynamics*. Cambridge: MIT Press, 1961.

STERMAN, J. D. *Business Dynamics*: systems thinking and modeling for a complex world. Boston: McGraw-Hill, 2000."""))

nb = nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
nbf.write(nb, sys.argv[1] if len(sys.argv) > 1 else "encontro10_dinamica_sistemas.ipynb")
