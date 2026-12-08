"""
Interface dos algoritmos de busca.
"""

from abc import ABC, abstractmethod

class AlgoritmoBusca(ABC):
    """Classe abstrata para algoritmos de busca."""

    def __init__(self):
        self._nos_expandidos = 0
        self._nos_gerados = 0

    def _reiniciar_contadores(self) -> None:
        """Reinicia os contadores de nós expandidos e gerados."""
        self._nos_expandidos = 0
        self._nos_gerados = 0

    @abstractmethod
    def _buscar(self, inicial):
        """Executa a busca e retorna o nó objetivo encontrado ou None se não houver solução."""

    @abstractmethod
    def nome(self) -> str:
        """Nome do algoritmo de busca."""
