"""Testes das interfaces abstratas Heuristica e AlgoritmoBusca."""

# pylint: disable=protected-access

import pytest

from src.busca import AlgoritmoBusca
from src.heuristicas import Heuristica


class HeuristicaZero(Heuristica):
    """Implementação concreta mínima de Heuristica para testes."""

    def calcular(self, estado) -> int:
        return 0


class BuscaFalsa(AlgoritmoBusca):
    """Implementação concreta mínima de AlgoritmoBusca para testes."""

    def _buscar(self, inicial):
        return None

    def nome(self) -> str:
        return "Falsa"


def test_heuristica_nao_instanciavel():
    """Verifica que Heuristica não pode ser instanciada diretamente."""
    with pytest.raises(TypeError):
        Heuristica()  # pylint: disable=abstract-class-instantiated


def test_algoritmo_busca_nao_instanciavel():
    """Verifica que AlgoritmoBusca não pode ser instanciada diretamente."""
    with pytest.raises(TypeError):
        AlgoritmoBusca()  # pylint: disable=abstract-class-instantiated


def test_subclasse_sem_metodo_abstrato_nao_instanciavel():
    """Verifica que subclasse sem implementar métodos abstratos falha ao instanciar."""

    class Incompleta(Heuristica):
        """Subclasse incompleta para teste de abstração."""

    with pytest.raises(TypeError):
        Incompleta()  # pylint: disable=abstract-class-instantiated


def test_heuristica_concreta_herda_nome():
    """Verifica o cálculo e o nome padrão herdado na heurística concreta."""
    h = HeuristicaZero()
    assert h.calcular(None) == 0
    assert h.nome() == "HeuristicaZero"


def test_busca_concreta_funciona():
    """Verifica o funcionamento básico de uma subclasse concreta de AlgoritmoBusca."""
    busca = BuscaFalsa()
    assert busca.nome() == "Falsa"
    assert busca._buscar(None) is None


def test_reiniciar_contadores():
    """Verifica se _reiniciar_contadores zera nos_expandidos e nos_gerados."""
    busca = BuscaFalsa()
    busca._nos_expandidos = 10
    busca._nos_gerados = 25
    busca._fronteira_maxima = 7
    busca._reiniciar_contadores()
    assert busca._nos_expandidos == 0
    assert busca._nos_gerados == 0
    assert busca._fronteira_maxima == 0
