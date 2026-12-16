"""
Geração de instâncias reproduzíveis do quebra-cabeça de 8 peças,
rotuladas pela profundidade ótima (custo da solução ótima).
"""

import random
from collections import deque
from dataclasses import dataclass

from src.estado import Estado


@dataclass(frozen=True)
class Instancia:
    """Estado inicial junto com o custo da sua solução ótima."""

    estado: Estado
    profundidade_otima: int

    @property
    def texto(self) -> str:
        """Representação compacta do tabuleiro, como 867254301."""
        return "".join(str(peca) for peca in self.estado.tabuleiro)


class GeradorInstancias:
    """
    Sorteia estados solucionáveis agrupados pela profundidade ótima.
    """

    def __init__(self, semente: int = 42) -> None:
        self._semente = semente
        self._grupos: dict[int, list[Estado]] | None = None

    def _agrupar(self) -> dict[int, list[Estado]]:
        """Agrupa todos os estados alcançáveis pela profundidade ótima (com cache)."""
        if self._grupos is None:
            objetivo = Estado(Estado.OBJETIVO_JOGO)
            distancia = {objetivo: 0}
            fila = deque([objetivo])

            while fila:
                atual = fila.popleft()

                for _, filho in atual.sucessores():
                    if filho not in distancia:
                        distancia[filho] = distancia[atual] + 1
                        fila.append(filho)

            grupos: dict[int, list[Estado]] = {}

            for estado, profundidade in distancia.items():
                grupos.setdefault(profundidade, []).append(estado)

            for estados in grupos.values():
                estados.sort(key=lambda e: e.tabuleiro)
            self._grupos = grupos

        return self._grupos

    def distribuicao(self) -> dict[int, int]:
        """Quantidade de estados alcançáveis por profundidade ótima."""
        grupos = self._agrupar()
        return {p: len(grupos[p]) for p in sorted(grupos)}

    def amostrar(self, profundidade: int, quantidade: int) -> list[Instancia]:
        """
        Sorteia quantidade estados distintos com a profundidade ótima dada.
        """
        grupos = self._agrupar()

        if profundidade not in grupos:
            raise ValueError(
                f"Profundidade deve estar entre 0 e {max(grupos)}: {profundidade}."
            )

        candidatos = grupos[profundidade]

        if not 0 <= quantidade <= len(candidatos):
            raise ValueError(
                f"Existem {len(candidatos)} estados na profundidade {profundidade}; "
                f"quantidade pedida: {quantidade}."
            )

        gerador = random.Random(self._semente * 1000 + profundidade)

        return [
            Instancia(estado, profundidade)
            for estado in gerador.sample(candidatos, quantidade)
        ]
