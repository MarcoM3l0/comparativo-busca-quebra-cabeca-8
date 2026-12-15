"""
Funções e classes de apoio compartilhadas pelos testes.
"""

import random

from src.estado import Estado
from src.heuristicas import Heuristica

OPOSTA = {
    "cima": "baixo",
    "baixo": "cima",
    "esquerda": "direita",
    "direita": "esquerda",
}


class HeuristicaZero(Heuristica):
    """Heurística nula (A* se comporta como busca de custo uniforme)."""

    def calcular(self, estado) -> int:
        return 0


def aplicar(estado, acoes):
    """Aplica a sequência de ações ao estado e retorna o estado final."""
    for acao in acoes:
        estado = dict(estado.sucessores())[acao]
    return estado


def estado_a_k_passos(passos, semente):
    """
    Estado a `passos` movimentos do objetivo, sem desfazer o movimento anterior.
    Para passos <= 5 a distância ótima ao objetivo é exatamente `passos`.
    """
    gerador = random.Random(semente)
    estado = Estado(Estado.OBJETIVO_JOGO)
    ultima = None
    for _ in range(passos):
        opcoes = [(a, s) for a, s in estado.sucessores() if a != OPOSTA.get(ultima)]
        ultima, estado = gerador.choice(opcoes)
    return estado
