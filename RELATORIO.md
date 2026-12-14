# Engenharia de prompts e expressões regulares em Python

**IFRN — Campus Natal Central · DIATINF · Tecnologia em Análise e Desenvolvimento de Sistemas**

**Disciplina** — Sistemas Operacionais · **Professor** — L. A. Minora · **Semestre** — 2026.2

**Atividade 2.1** · **Estudante** — Fábio Hudson Gomes de Souza

## Introdução e objetivo

O trabalho usa a extração de chamados para praticar o ciclo de formular um prompt, testar a hipótese gerada, diagnosticar falhas e refinar a solução. A implementação usa Python e o módulo `re`. Os experimentos usam entradas sintéticas.

## Requisitos

- Cada identificador padrão contém o prefixo literal e sensível a maiúsculas `CH-` seguido de exatamente quatro algarismos ASCII.
- Um caractere alfanumérico imediatamente antes ou depois invalida a ocorrência. O relatório interpreta essa regra com a classificação Unicode do Python. Pontuação, sublinhado e espaços são separadores válidos.
- A busca retorna todas as ocorrências em ordem, preservando repetições. Sem ocorrências, retorna a lista vazia.

São válidos `CH-2048`, `(CH-0007)` e `CH-9999`. São inválidos `XCH-2048`, `CH-20480` e `CH-20A8`.

## Primeira iteração

O primeiro experimento no Codex seguiu esta instrução.

> Proponha uma primeira hipótese em Python re para extrair todos os códigos CH- com exatamente quatro algarismos ASCII. Rejeite correspondências com letra ou algarismo imediatamente ao lado. Use os exemplos CH-2048, (CH-0007), CH-9999, XCH-2048, CH-20480 e CH-20A8. Explicite qualquer hipótese sobre o alfabeto dos caracteres vizinhos.

A hipótese escolhida para execução partiu do padrão de fronteira ASCII do enunciado. A expressão abaixo equivale à sua forma comentada em `re.VERBOSE`.

```python
import re

padrao = re.compile(r"(?<![A-Za-z0-9])CH-[0-9]{4}(?![A-Za-z0-9])")
```

O experimento chamou `padrao.findall(entrada)` para cada linha desta tabela. As três falhas observadas foram falsos positivos.

| Entrada | Esperado | Obtido |
| --- | --- | --- |
| `Chamado CH-2048 aberto` | `["CH-2048"]` | `["CH-2048"]` |
| `(CH-0007)` | `["CH-0007"]` | `["CH-0007"]` |
| `CH-9999` | `["CH-9999"]` | `["CH-9999"]` |
| `XCH-2048` | `[]` | `[]` |
| `CH-20480` | `[]` | `[]` |
| `CH-20A8` | `[]` | `[]` |
| Texto vazio | `[]` | `[]` |
| `éCH-2048` | `[]` | `["CH-2048"]` |
| `CH-2048ç` | `[]` | `["CH-2048"]` |
| `CH-2048١` | `[]` | `["CH-2048"]` |
| `_CH-2048_` | `["CH-2048"]` | `["CH-2048"]` |
| `CH-٢٠٤٨` | `[]` | `[]` |

O miolo já exigia quatro dígitos ASCII. Os limites, porém, testavam somente as faixas ASCII e deixavam passar `é`, `ç` e o algarismo arábico-indiano `١`.

## Refinamento

O refinamento na mesma sessão incorporou os resultados observados.

> Refine (?<![A-Za-z0-9])CH-[0-9]{4}(?![A-Za-z0-9]). Em éCH-2048, CH-2048ç e CH-2048١, findall retornou [CH-2048] e deveria retornar []. Preserve quatro algarismos ASCII no código, trate alfanuméricos Unicode adjacentes como bloqueio e preserve sublinhado e pontuação como separadores. Explique a menor mudança, use re.VERBOSE e mantenha a ordem e as repetições.

```python
padrao = re.compile(r"""
    (?<![^\W_])   # rejeita alfanumérico Unicode antes
    CH-
    [0-9]{4}     # quatro algarismos ASCII
    (?![^\W_])    # rejeita alfanumérico Unicode depois
""", re.VERBOSE)
```

Em padrões Unicode para `str`, `\w` inclui os caracteres que `str.isalnum()` reconhece e o sublinhado. A classe `[^\W_]` seleciona esse conjunto sem o sublinhado. O *lookbehind* negativo examina um caractere anterior, o *lookahead* negativo examina um caractere seguinte, e ambos deixam o delimitador disponível para a busca da próxima ocorrência. O *lookbehind* tem a largura fixa de um caractere exigida pelo `re`. A expressão aceita os limites da própria string. O quantificador `{4}` tem uma contagem fixa. Já `\d` aceitaria também algarismos decimais Unicode com as opções padrão de `re`.

A primeira execução do refinamento retornou `[]` nos três contraexemplos e encontrou `CH-2048` em `_CH-2048_` e `(CH-2048)`. A função final aplica o mesmo padrão em `re.VERBOSE`, que permite formatar a expressão com espaços e comentários.

## Extensão e regressão

A extensão escolhida no enunciado consiste em aceitar múltiplos prefixos. `compilar_padrao` monta uma alternância sem captura, escapa cada prefixo com `re.escape` e prioriza o mais longo quando dois prefixos podem iniciar na mesma posição. Assim, `A.+ #` é tratado literalmente, inclusive sob `re.VERBOSE`. `extrair_chamados` reutiliza o padrão de `CH-` quando o chamador usa a configuração padrão.

`python -m unittest -v` executou **12 testes, com zero falhas**, em Python 3.14.7 no Windows. A suíte cobre os exemplos oficiais, os três contraexemplos, valores mínimos e máximos, letras e dígitos vizinhos, algarismos Unicode dentro do código, pontuação, separadores variados, repetições e quatro cenários da extensão. A linha de comando também foi exercitada com dois prefixos e com entrada via stdin.

## Quantificadores, custo e limitações

Em `<a>primeiro</a> e <a>segundo</a>`, o trecho guloso `.*` entre as marcas busca a maior correspondência possível e retorna um trecho que alcança o último fechamento. Com `.*?`, o motor tenta fechar no primeiro ponto possível e a busca retorna dois trechos. Em ambos, o motor pode voltar atrás quando uma escolha falha. Na extração de chamados, a contagem fixa, os limites de um caractere e os prefixos literais evitam repetições variáveis aninhadas. O custo por posição, com o prefixo padrão, é limitado pelo comprimento fixo do padrão. A extensão soma o custo de tentar as alternativas configuradas.

O experimento com `timeit.repeat` executou cinco lotes de vinte buscas por tamanho. O texto foi construído repetindo `"XCH-20480 "` e acrescentando `"(CH-0007)"`. Cada tamanho produziu apenas `CH-0007`. A tabela apresenta o menor tempo médio dos lotes e descreve somente esta família de entradas.

| Caracteres | Tempo por busca |
| --- | ---: |
| 10.009 | 0,423 ms |
| 100.009 | 4,427 ms |
| 1.000.009 | 42,470 ms |

Um falso negativo ocorre quando a regra de fronteira rejeita um código que outro domínio aceitaria, por exemplo `tarefaCH-2048` em um sistema que autorize concatenação. O padrão trabalha com caracteres Unicode individuais. Marcas combinantes ficam fora de `isalnum()`. Se forem relevantes, a especificação deve definir como lidar com normalização e grafemas.

A saída confirma formato e posição textual. Consultar se um chamado existe exige acesso ao sistema de chamados. A análise de HTML aninhado pede um parser. Para tarefas simples, como apenas testar se uma string começa com um texto fixo, `str.startswith` pode ser suficiente.

## Conclusão

A hipótese de fronteiras ASCII passou nos exemplos básicos e falhou nas fronteiras Unicode. Os contraexemplos orientaram uma alteração que manteve os quatro dígitos ASCII, aceitou os delimitadores especificados e explicitou o comportamento nos limites do texto.

## Referências

- [Enunciado oficial da atividade 2.1](https://github.com/sistemas-operacionais/2026-2-Bimestre-2-Avaliacao-1)
- [Python — operações de expressões regulares](https://docs.python.org/3/library/re.html)
- [Python — tipos de texto e classificação de caracteres](https://docs.python.org/3/library/stdtypes.html#str.isalnum)
- [Python — medição com timeit](https://docs.python.org/3/library/timeit.html)

## Declaração de uso de inteligência artificial

ChatGPT foi utilizado para auxiliar na interpretação dos requisitos, no planejamento e na elaboração das instruções. Codex auxiliou na implementação, na documentação, na execução dos experimentos e testes e no refinamento do código. Os prompts acima foram registrados no trabalho conduzido nesta sessão. A revisão e a validação humanas, incluindo a revisão em dupla indicada no enunciado, ficam a cargo do estudante e ainda precisam ser realizadas. O uso de IA foi autorizado pelo professor, conforme a orientação comunicada à turma.
