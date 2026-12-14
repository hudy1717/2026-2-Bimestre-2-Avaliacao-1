# Atividade 2.1 — Extração de chamados

O programa extrai identificadores de textos sintéticos, em ordem de ocorrência e com repetições. Com o prefixo padrão, cada código é formado por `CH-` e quatro algarismos ASCII. Caracteres alfanuméricos Unicode imediatamente vizinhos impedem a extração. Espaços, pontuação e sublinhados podem delimitar um código.

Use Python 3.10 ou posterior, com a biblioteca padrão.

```sh
python main.py "Chamado CH-2048 aberto. Consulte (CH-0007)."
python main.py --prefixo CH- --prefixo INC- "CH-2048, INC-0007"
python -m unittest -v
```

Cada código é impresso em uma linha. Sem argumento de texto, o programa lê a entrada padrão. Cada opção `--prefixo` seleciona um prefixo literal completo. Para manter `CH-` junto de outros prefixos, inclua-o na lista.

A função `extrair_chamados` pode ser importada de `main.py`. Para reutilizar a mesma combinação de prefixos em muitos textos, compile-a com `compilar_padrao` e chame `findall` no padrão resultante.

O [enunciado](README.md) apresenta a atividade. O [relatório](RELATORIO.md) registra as iterações, os contraexemplos e os testes.
