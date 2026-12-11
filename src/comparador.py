"""
Comparador de algoritmos de busca.
"""

from src.busca import AlgoritmoBusca
from src.estado import Estado
from src.resultado import Resultado


class Comparador:
    """Executa vários algoritmos de busca sobre as mesmas instâncias."""

    def __init__(self, algoritmos: list[AlgoritmoBusca]):
        if not algoritmos:
            raise ValueError("Informe ao menos um algoritmo de busca.")
        self._algoritmos = list(algoritmos)

    @property
    def algoritmos(self) -> list[AlgoritmoBusca]:
        """Retorna uma cópia da lista de algoritmos comparados."""
        return list(self._algoritmos)

    def comparar(self, estado: Estado) -> list[Resultado]:
        """Resolve o estado com cada algoritmo, na ordem em que foram informados."""
        return [algoritmo.resolver(estado) for algoritmo in self._algoritmos]

    def comparar_instancias(self, estados: list[Estado]) -> list[list[Resultado]]:
        """Compara os algoritmos em cada estado. Resultado indexado por [instância][algoritmo]."""
        return [self.comparar(estado) for estado in estados]
