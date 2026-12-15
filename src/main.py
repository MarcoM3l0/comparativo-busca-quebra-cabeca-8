"""
Modulo principal do projeto. Contem a funcao main() que e o ponto de entrada do programa.
"""

import sys

from src.interface import InterfaceTerminal


def mensagem_hello_world() -> str:
    """Funcao que retorna a mensagem 'Hello, world!'."""
    return "Hello, world! Vamos lá!!!"


def main(argv: list[str] | None = None) -> None:
    """
    Funcao principal do programa.
    Sem argumentos, exibe apenas a mensagem de ambiente (Hello World).
    Com `argv` (lista, mesmo vazia), executa a interface de terminal.
    """
    if argv is None:
        print(mensagem_hello_world())
        print(f"Python: {sys.version.split()[0]}")
        return
    InterfaceTerminal().executar()


if __name__ == "__main__":
    main(sys.argv[1:])
