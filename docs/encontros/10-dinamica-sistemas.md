# 10. Dinâmica de sistemas

Estas notas acompanham o décimo encontro, o primeiro do bloco de modelagem. Até aqui o curso descreveu padrões: onde há mais fogo, quais municípios se parecem, que variáveis acompanham o desmatamento. Agora a pergunta é que processo gera o padrão. Começamos pelo tipo mais simples de modelo dinâmico, sem espaço: estoques e fluxos num único lugar. O exemplo é a floresta do Acre, com os números do lab01 do LuccME usado no encontro 9. As referências completas estão no fim.

## 1. Do padrão ao processo

A regressão do encontro 9 diz que o desmatamento é maior perto das rodovias. Ela não diz **como** isso acontece, nem o que viria depois. Um **modelo dinâmico** escreve uma hipótese sobre o processo (a cada ano, uma parte da floresta é cortada, e o corte é mais provável onde há estrada) de um jeito que o computador pode executar passo a passo. Rodado, o modelo produz um padrão, que se compara com o observado: se os dois se parecem, a hipótese sobrevive, por enquanto; se não, precisa mudar (Costa, 2026a, cap. 17).

Duas consequências práticas:

- um modelo é uma **simplificação proposital**. A pergunta não é se ele é verdadeiro, mas se é útil para a pergunta que se faz;
- concordar com o passado não prova que o modelo acerta o futuro. Modelos muito diferentes podem reproduzir os mesmos seis anos de dados.

## 2. Estoques, fluxos e equilíbrio

A **dinâmica de sistemas** (Forrester, 1961; Sterman, 2000) descreve um sistema por:

- **estoques:** o que se acumula e pode ser medido num instante (floresta, água, pessoas);
- **fluxos:** o que entra e sai do estoque a cada passo (desmatamento, regeneração);
- **parâmetros:** os números que controlam os fluxos (a taxa de desmatamento).

No modelo da floresta, a cada ano uma fração *taxa* é desmatada e uma área fixa *regeneração* volta. O estoque para num **equilíbrio**, onde o que sai é igual ao que entra: floresta = regeneração / taxa. O equilíbrio se acha pela conta, antes de rodar, e a simulação confere a conta.

Com os números do Acre (137.878 km² de floresta em 2008 e cerca de 256 km² desmatados por ano), a taxa é de 0,19% ao ano. Sem regeneração, o modelo dá cerca de 127.500 km² de floresta em 2050. Esse número é a resposta à pergunta **quanto**, que no modelo de mudança de uso da terra do encontro 12 tem o nome de **demanda**. No lab01, a demanda é uma tabela escrita à mão; aqui ela vem de uma hipótese explícita, que se pode discutir e trocar.

## 3. Retroalimentação

Uma **retroalimentação** é um caminho pelo qual um estoque afeta o próprio fluxo:

- **de equilíbrio:** puxa o estoque de volta. Quanto menos floresta, menos se desmata, porque a taxa age sobre um estoque menor;
- **de reforço:** empurra o estoque na mesma direção. Área aberta traz estradas, que trazem gente, que abre mais área.

O notebook junta as duas num modelo de **fronteira**: a taxa cresce com a fração já desmatada (reforço), mas só se desmata o que resta (equilíbrio). A curva do desmatamento ganha a forma de S, devagar no começo, rápida no meio, devagar no fim. Com dados só de 2008 a 2014, a taxa constante e a fronteira podem parecer iguais e prever futuros muito diferentes.

O modelo predador-presa (Lotka-Volterra) mostra um terceiro comportamento: dois estoques que dependem um do outro **oscilam** em torno do equilíbrio sem chegar nele.

## 4. O relógio do DisSModel

No DisSModel (Costa et al., 2026), um modelo é uma classe com `setup` (o estado inicial, roda uma vez) e `execute` (o que acontece a cada passo). O `Environment` é o relógio: `Environment(start_time=2009, end_time=2050)` executa os passos de 2009 a 2050, **o último inclusive**, e em cada passo chama os modelos **na ordem em que foram criados**. A ordem importa: quem anota o estado tem de rodar depois de quem o muda.

## 5. Semente e registro da execução

Quando o modelo sorteia (a taxa de cada ano, por exemplo), cada rodada dá um resultado diferente. A **semente** do gerador de números aleatórios decide qual: com a mesma semente, o mesmo sorteio. Duas consequências:

- o resultado de um modelo com sorteio é uma **faixa**, de muitas rodadas, e não uma rodada só;
- para repetir uma rodada, a semente tem de ser guardada com os outros parâmetros.

O encontro 3 pediu que cada decisão ficasse registrada. Para um modelo, o DisSModel faz isso sozinho, se ele for escrito como um **executor**, com três passos separados: `load` lê a entrada e registra o seu hash; `run` simula e registra métricas; `save` grava o resultado e o seu hash. Cada rodada deixa, ao lado da saída, um **registro** com a entrada, os parâmetros (a semente entre eles), as versões das bibliotecas e os hashes (Costa, 2026a, cap. 29). Com ele:

- `dissmodel verify` confere se o arquivo de saída é o que a rodada gerou;
- `dissmodel reproduce` roda de novo, com a mesma entrada e os mesmos parâmetros, e compara as saídas;
- `dissmodel compare` diz se duas saídas são iguais.

Nenhum dos três diz se o modelo está **certo**. Eles garantem que o resultado é o que o código produz; se o código representa bem o mundo é outra pergunta, a da validação (encontro 13).

## 6. Prática

Abra o [notebook do encontro 10](../notebooks/encontro10_dinamica_sistemas.ipynb) no Colab. Ele escreve o modelo da floresta em oito linhas, calcula o equilíbrio, aplica o modelo à floresta do Acre, compara reforço e equilíbrio no modelo de fronteira, roda o predador-presa, sorteia a taxa com semente e termina escrevendo o modelo como executor, com o registro, o `verify` e o `reproduce`.

## Para casa

1. Acrescente ao modelo da floresta uma segunda saída: 3 km² desmatados por ano para estradas. Qual o novo equilíbrio? Escreva a conta antes de rodar.
2. Ajuste o contágio do modelo de fronteira para que ele dê cerca de 256 km² no primeiro ano com os números do Acre. O que ele prevê para 2050, comparado com a taxa constante?
3. Escolha um processo da sua pesquisa e desenhe à mão os seus estoques, fluxos e retroalimentações.

## Leitura de apoio

- Costa (2026a), caps. 17, 21, 23 e 29.
- Costa (2026c), encontros 4 (reprodutibilidade) e 5 (dinâmica de sistemas).
- Sterman (2000), caps. 1 a 3.

## Referências

COSTA, S. S. *Geospatial Modeling with Python*. São Luís: LambdaGeo/UFMA, 2026a. Disponível em: <https://github.com/LambdaGeo/geospatial-modeling-python>.

COSTA, S. S. *Modelagem Dinâmica Espacial*: notas de curso. São Luís: LambdaGeo/UFMA, 2026c. Disponível em: <https://lambdageo-edu.github.io/curso-modelagem-dinamica-espacial/>.

COSTA, S. S.; SANTOS JUNIOR, N. J.; SOUSA, F. M.; BEZERRA, D. S. DisSModel: a Python framework for spatially explicit dynamic modeling. *Journal of Open Source Software*, v. 11, n. 128, 10827, 2026. DOI: 10.21105/joss.10827.

FORRESTER, J. W. *Industrial Dynamics*. Cambridge: MIT Press, 1961. **(a conferir)**

STERMAN, J. D. *Business Dynamics*: systems thinking and modeling for a complex world. Boston: McGraw-Hill, 2000. **(a conferir)**
