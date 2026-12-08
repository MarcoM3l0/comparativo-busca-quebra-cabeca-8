"""
Interface para heurísticas.
"""

from abc import ABC, abstractmethod

class Heuristica(ABC):
    """Classe abstrata para heurísticas."""

    @abstractmethod
    def calcular(self, estado) -> int:
        """Retorna o valor da heurística para o estado fornecido."""

    def nome(self) -> str:
        """Nome da heurística."""
        return type(self).__name__
