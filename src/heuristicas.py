"""
Interface para heurísticas.
"""

from abc import ABC, abstractmethod
from src.estado import Estado

class Heuristica(ABC):
    """Classe abstrata para heurísticas."""

    @abstractmethod
    def calcular(self, estado) -> int:
        """Retorna o valor da heurística para o estado fornecido."""

    def nome(self) -> str:
        """Nome da heurística."""
        return type(self).__name__

class PecasForaDoLugar(Heuristica):
    """Heurística que conta quantas peças estão fora da posição objetivo (h1)."""

    def calcular(self, estado: Estado) -> int:
        return sum(
            1
            for peca, alvo in zip(estado.tabuleiro, Estado.OBJETIVO_JOGO)
            if peca != 0 and peca != alvo
        )


class DistanciaManhattan(Heuristica):
    """
    Heurística que calcula a soma das distâncias de Manhattan de cada peça até o objetivo (h2).
    """

    def __init__(self):
        self._posicao_objetivo = {
            peca: divmod(indice, Estado.LADO_TABULEIRO)
            for indice, peca in enumerate(Estado.OBJETIVO_JOGO)
            if peca != 0
        }

    def calcular(self, estado: Estado) -> int:
        total = 0

        for indice, peca in enumerate(estado.tabuleiro):

            if peca == 0:
                continue

            linha, coluna = divmod(indice, Estado.LADO_TABULEIRO)
            linha_alvo, coluna_alvo = self._posicao_objetivo[peca]
            total += abs(linha - linha_alvo) + abs(coluna - coluna_alvo)

        return total
