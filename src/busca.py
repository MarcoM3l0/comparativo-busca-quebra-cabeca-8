"""
Algoritmos de busca (BFS e A*) e sua classe base abstrata.
"""

import heapq
import itertools
import time
from collections import deque
from abc import ABC, abstractmethod

from src.estado import Estado
from src.heuristicas import Heuristica
from src.no import No
from src.resultado import Resultado, StatusBusca


class AlgoritmoBusca(ABC):
    """Classe abstrata para algoritmos de busca."""

    def __init__(
        self, limite_nos: int | None = None, limite_tempo: float | None = None
    ):
        """
        `limite_nos`: máximo de expansões permitidas (a busca é interrompida ao
        precisar da expansão seguinte). `limite_tempo`: segundos. `None` = sem limite.
        """
        if limite_nos is not None and limite_nos <= 0:
            raise ValueError("limite_nos deve ser positivo.")
        if limite_tempo is not None and limite_tempo <= 0:
            raise ValueError("limite_tempo deve ser positivo.")
        self._limite_nos = limite_nos
        self._limite_tempo = limite_tempo
        self._inicio_busca = 0.0
        self._motivo_interrupcao = None
        self._nos_expandidos = 0
        self._nos_gerados = 0
        self._fronteira_maxima = 0

    def _reiniciar_contadores(self) -> None:
        """Reinicia os contadores e o motivo de interrupção."""
        self._nos_expandidos = 0
        self._nos_gerados = 0
        self._fronteira_maxima = 0
        self._motivo_interrupcao = None

    def _limite_atingido(self) -> bool:
        """Indica se uma nova expansão excederia o limite; registra o motivo."""
        if self._limite_nos is not None and self._nos_expandidos >= self._limite_nos:
            self._motivo_interrupcao = "nos"
            return True
        if (
            self._limite_tempo is not None
            and time.perf_counter() - self._inicio_busca >= self._limite_tempo
        ):
            self._motivo_interrupcao = "tempo"
            return True
        return False

    def resolver(self, inicial: Estado) -> Resultado:
        """Retorna um Resultado com o caminho e as métricas da execução."""

        if not inicial.eh_solucionavel():
            return Resultado(self.nome())

        self._reiniciar_contadores()
        inicio = time.perf_counter()
        self._inicio_busca = inicio
        no_objetivo = self._buscar(inicial)
        tempo = time.perf_counter() - inicio

        if no_objetivo is not None:
            status = StatusBusca.CONCLUIDA
        elif self._motivo_interrupcao is not None:
            status = StatusBusca.INTERROMPIDA
        else:
            status = StatusBusca.SEM_SOLUCAO

        return Resultado(
            algoritmo=self.nome(),
            encontrou_solucao=no_objetivo is not None,
            acoes=no_objetivo.caminho_acoes() if no_objetivo is not None else None,
            nos_expandidos=self._nos_expandidos,
            nos_gerados=self._nos_gerados,
            tempo_execucao=tempo,
            fronteira_maxima=self._fronteira_maxima,
            status=status,
            motivo_interrupcao=self._motivo_interrupcao,
        )

    @abstractmethod
    def _buscar(self, inicial: Estado) -> No | None:
        """Executa a busca; retorna o nó objetivo ou None (sem solução ou interrompida)."""

    @abstractmethod
    def nome(self) -> str:
        """Nome do algoritmo de busca."""


class BuscaLargura(AlgoritmoBusca):
    """Busca em Largura (BFS): busca cega com fronteira FIFO, ótima para custo unitário."""

    def _buscar(self, inicial: Estado) -> No | None:
        raiz = No(inicial)
        self._nos_gerados = 1
        self._fronteira_maxima = 1

        if inicial.eh_objetivo():
            return raiz

        fronteira = deque([raiz])
        alcancados = {inicial}

        while fronteira:
            if self._limite_atingido():
                return None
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


class AEstrela(AlgoritmoBusca):
    """Busca A* (A-Star): busca informada que minimiza f(n) = g(n) + h(n)."""

    def __init__(
        self,
        heuristica: Heuristica,
        limite_nos: int | None = None,
        limite_tempo: float | None = None,
    ):
        super().__init__(limite_nos, limite_tempo)
        self._heuristica = heuristica

    def _buscar(self, inicial: Estado) -> No | None:
        contador = itertools.count()
        raiz = No(inicial)
        h_raiz = self._heuristica.calcular(inicial)
        fronteira = [(h_raiz, h_raiz, next(contador), raiz)]
        melhor_g = {inicial: 0}

        self._nos_gerados = 1
        self._fronteira_maxima = 1

        while fronteira:
            no = heapq.heappop(fronteira)[3]

            if no.custo_caminho > melhor_g[no.estado]:
                continue
            if no.estado.eh_objetivo():
                return no
            if self._limite_atingido():
                return None

            self._nos_expandidos += 1
            g_filho = no.custo_caminho + 1

            for acao, estado_filho in no.estado.sucessores():
                if g_filho >= melhor_g.get(estado_filho, float("inf")):
                    continue

                melhor_g[estado_filho] = g_filho
                filho = No(estado_filho, no, acao, g_filho)
                h = self._heuristica.calcular(estado_filho)

                heapq.heappush(fronteira, (g_filho + h, h, next(contador), filho))

                self._nos_gerados += 1
                self._fronteira_maxima = max(self._fronteira_maxima, len(fronteira))

        return None

    def nome(self) -> str:
        return f"A* ({self._heuristica.nome()})"
