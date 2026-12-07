"""
Modulo principal do projeto. Contem a funcao main() que e o ponto de entrada do programa.
"""

import sys

def mensagem_hello_world() -> str:
    """Funcao que retorna a mensagem 'Hello, world!'."""
    return "Hello, world! Vamos lá!!!"

def main() -> None:
    """Funcao principal do programa."""
    print(mensagem_hello_world())
    print(f"Python: {sys.version.split()[0]}")

if __name__ == "__main__":
    main()
