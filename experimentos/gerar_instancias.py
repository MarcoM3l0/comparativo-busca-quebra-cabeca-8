"""
Gera o conjunto fixo de instâncias do experimento e grava em CSV.
"""

import argparse
import csv
from pathlib import Path

from src.instancias import GeradorInstancias, Instancia

PROFUNDIDADES_PRINCIPAIS = (5, 10, 15, 20, 25)
POR_PROFUNDIDADE = 20
EXTREMOS = {31: 2, 30: 3}
CABECALHO = ("id", "grupo", "profundidade_otima", "estado")


def montar_conjunto(gerador: GeradorInstancias) -> list[tuple[str, Instancia]]:
    """Retorna pares: principal e extremo."""
    conjunto = []

    for profundidade in PROFUNDIDADES_PRINCIPAIS:
        for instancia in gerador.amostrar(profundidade, POR_PROFUNDIDADE):
            conjunto.append(("principal", instancia))

    for profundidade, quantidade in EXTREMOS.items():
        for instancia in gerador.amostrar(profundidade, quantidade):
            conjunto.append(("extremo", instancia))

    return conjunto


def gravar_csv(conjunto: list[tuple[str, Instancia]], caminho: Path) -> None:
    """Grava o conjunto em CSV."""
    caminho.parent.mkdir(parents=True, exist_ok=True)

    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(CABECALHO)

        for numero, (grupo, instancia) in enumerate(conjunto, start=1):
            escritor.writerow(
                (numero, grupo, instancia.profundidade_otima, instancia.texto)
            )


def main(argv: list[str] | None = None) -> None:
    """Gera as instâncias e grava o CSV."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=2)[1])
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--saida", type=Path, default=Path("resultados/instancias.csv"))
    args = parser.parse_args(argv)

    conjunto = montar_conjunto(GeradorInstancias(args.semente))
    gravar_csv(conjunto, args.saida)

    contagem: dict[tuple[str, int], int] = {}

    for grupo, instancia in conjunto:
        chave = (grupo, instancia.profundidade_otima)
        contagem[chave] = contagem.get(chave, 0) + 1

    print(
        f"{len(conjunto)} instâncias gravadas em {args.saida} (semente {args.semente})."
    )

    for (grupo, profundidade), quantidade in contagem.items():
        print(f"  {grupo:<9} profundidade {profundidade:>2}: {quantidade}")


if __name__ == "__main__":
    main()
