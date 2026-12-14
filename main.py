"""Extração de identificadores de chamados com a biblioteca padrão."""

import argparse
import re
import sys
from collections.abc import Iterable


def compilar_padrao(prefixos: Iterable[str] = ("CH-",)) -> re.Pattern[str]:
    """Compila prefixos literais, incluindo o separador fornecido."""
    if isinstance(prefixos, str):
        raise TypeError("Passe os prefixos em uma coleção de strings.")

    prefixos = tuple(prefixos)
    if not prefixos or any(not isinstance(p, str) or not p for p in prefixos):
        raise ValueError("Informe pelo menos um prefixo textual não vazio.")

    # Quando há sobreposição no mesmo ponto, prefira o prefixo mais longo.
    prefixos_ordenados = sorted(dict.fromkeys(prefixos), key=len, reverse=True)
    alternativas = "|".join(map(re.escape, prefixos_ordenados))
    return re.compile(
        rf"""
        (?<![^\W_])          # vizinho anterior não pode ser alfanumérico
        (?:{alternativas})   # prefixo literal, sem grupo de captura
        [0-9]{{4}}           # exatamente quatro algarismos ASCII
        (?![^\W_])           # vizinho posterior não pode ser alfanumérico
        """,
        re.VERBOSE,
    )


PADRAO_CHAMADO = compilar_padrao()


def extrair_chamados(texto: str, prefixos: Iterable[str] | None = None) -> list[str]:
    """Retorna códigos em ordem de ocorrência e preserva repetições."""
    padrao = PADRAO_CHAMADO if prefixos is None else compilar_padrao(prefixos)
    return padrao.findall(texto)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("texto", nargs="?", help="texto a analisar, ou stdin se omitido")
    parser.add_argument(
        "--prefixo", action="append", help="prefixo literal, por exemplo CH- (repetível)"
    )
    args = parser.parse_args()
    texto = sys.stdin.read() if args.texto is None else args.texto
    try:
        codigos = extrair_chamados(texto, args.prefixo)
    except ValueError as erro:
        parser.error(str(erro))

    for codigo in codigos:
        print(codigo)


if __name__ == "__main__":
    main()
