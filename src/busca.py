"""
Interface dos algoritmos de busca.
"""

import time
from collections import deque
from abc import ABC, abstractmethod

from src.estado import Estado
from src.no import No
from src.resultado import Resultado

class AlgoritmoBusca(ABC):
    """Classe abstrata para algoritmos de busca."""

    def __init__(self):
        self._nos_expandidos = 0
        self._nos_gerados = 0
        self._fronteira_maxima = 0

    def _reiniciar_contadores(self) -> None:
        """Reinicia os contadores de nós expandidos e gerados."""
        self._nos_expandidos = 0
        self._nos_gerados = 0
        self._fronteira_maxima = 0

    def resolver(self, inicial: Estado) -> Resultado:
        """Retorna um Resultado com o caminho e as métricas da execução."""

        if not inicial.eh_solucionavel():
            return Resultado(self.nome())

        self._reiniciar_contadores()
        inicio = time.perf_counter()
        no_objetivo = self._buscar(inicial)
        tempo = time.perf_counter() - inicio

        return Resultado(
            algoritmo=self.nome(),
            encontrou_solucao=no_objetivo is not None,
            acoes=no_objetivo.caminho_acoes() if no_objetivo is not None else None,
            nos_expandidos=self._nos_expandidos,
            nos_gerados=self._nos_gerados,
            tempo_execucao=tempo,
            fronteira_maxima=self._fronteira_maxima,
        )

    @abstractmethod
    def _buscar(self, inicial):
        """Executa a busca e retorna o nó objetivo encontrado ou None se não houver solução."""

    @abstractmethod
    def nome(self) -> str:
        """Nome do algoritmo de busca."""

class BuscaLargura(AlgoritmoBusca):
    """Busca em Largura (BFS): busca cega com fronteira FIFO, ótima para custo unitário."""

    def _buscar(self, inicial: Estado):
        raiz = No(inicial)
        self._nos_gerados = 1
        self._fronteira_maxima = 1

        if inicial.eh_objetivo():
            return raiz

        fronteira = deque([raiz])
        alcancados = {inicial}

        while fronteira:
            no = fronteira.popleft()
            self._nos_expandidos += 1

            for acao, filho_estado in no.estado.sucessores():

                if filho_estado in alcancados:
                    continue

                filho = No(filho_estado, no, acao, no.custo_caminho + 1)
                self._nos_gerados += 1

                if filho_estado.eh_objetivo():
                    return filho

                alcancados.add(filho_estado)
                fronteira.append(filho)
                self._fronteira_maxima = max(self._fronteira_maxima, len(fronteira))

        return None

    def nome(self) -> str:
        return "BFS"
