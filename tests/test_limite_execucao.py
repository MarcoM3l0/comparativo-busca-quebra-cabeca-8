"""
Testes do limite de execução e do status da busca (BFS e A*).
"""

# pylint: disable=protected-access

import itertools
from types import SimpleNamespace

import pytest

from src.busca import AEstrela, AlgoritmoBusca, BuscaLargura
from src.estado import Estado
from src.heuristicas import DistanciaManhattan
from src.resultado import StatusBusca

DIFICIL = Estado.de_string("867254301")  # 31 movimentos
FACIL = Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
MEDIO = Estado.gerar_estado_aleatorio(semente=0)
INSOLUVEL = Estado((1, 2, 3, 4, 5, 6, 8, 7, 0))


def _bfs(**limites):
    return BuscaLargura(**limites)


def _astar(**limites):
    return AEstrela(DistanciaManhattan(), **limites)


@pytest.fixture(name="fabrica", params=[_bfs, _astar], ids=["BFS", "A*"])
def fixture_fabrica(request):
    """Cria a busca (BFS ou A*) com os limites informados."""
    return request.param


def test_sem_limite_conclui(fabrica):
    """Sem limites, a busca conclui com status CONCLUIDA."""
    resultado = fabrica().resolver(FACIL)
    assert resultado.status is StatusBusca.CONCLUIDA
    assert resultado.encontrou_solucao
    assert resultado.motivo_interrupcao is None


def test_limite_de_nos_interrompe(fabrica):
    """Limite pequeno interrompe: sem solução, sem ações, expansões = limite."""
    resultado = fabrica(limite_nos=10).resolver(DIFICIL)
    assert resultado.status is StatusBusca.INTERROMPIDA
    assert resultado.motivo_interrupcao == "nos"
    assert not resultado.encontrou_solucao
    assert resultado.tamanho_caminho() == 0
    assert resultado.nos_expandidos == 10


def test_fronteira_do_limite(fabrica):
    """Com limite = expansões necessárias conclui; com limite - 1 interrompe."""
    necessarias = fabrica().resolver(MEDIO).nos_expandidos
    assert necessarias > 1
    exato = fabrica(limite_nos=necessarias).resolver(MEDIO)
    assert exato.status is StatusBusca.CONCLUIDA
    abaixo = fabrica(limite_nos=necessarias - 1).resolver(MEDIO)
    assert abaixo.status is StatusBusca.INTERROMPIDA


def test_limite_folgado_nao_altera_resultado(fabrica):
    """Limite maior que o necessário produz o mesmo resultado que sem limite."""
    livre = fabrica().resolver(MEDIO)
    folgado = fabrica(limite_nos=10**9, limite_tempo=10**6).resolver(MEDIO)
    assert folgado.status is StatusBusca.CONCLUIDA
    assert folgado.acoes == livre.acoes
    assert folgado.nos_expandidos == livre.nos_expandidos
    assert folgado.nos_gerados == livre.nos_gerados


@pytest.mark.parametrize("invalido", [0, -1])
def test_limites_invalidos(fabrica, invalido):
    """Limites não positivos são recusados."""
    with pytest.raises(ValueError):
        fabrica(limite_nos=invalido)
    with pytest.raises(ValueError):
        fabrica(limite_tempo=invalido)


def test_limite_de_tempo(fabrica, monkeypatch):
    """Com relógio simulado (1 s por consulta), interrompe após 2 expansões."""
    contagem = itertools.count()
    relogio = SimpleNamespace(perf_counter=lambda: float(next(contagem)))
    monkeypatch.setattr("src.busca.time", relogio)
    resultado = fabrica(limite_tempo=3.0).resolver(DIFICIL)
    assert resultado.status is StatusBusca.INTERROMPIDA
    assert resultado.motivo_interrupcao == "tempo"
    assert not resultado.encontrou_solucao
    assert resultado.nos_expandidos == 2


def test_interrupcao_nao_vaza_para_proxima_execucao(fabrica):
    """Reutilizar a instância após uma interrupção não herda o motivo."""
    limite = fabrica().resolver(FACIL).nos_expandidos
    busca = fabrica(limite_nos=limite)
    assert busca.resolver(DIFICIL).status is StatusBusca.INTERROMPIDA
    resultado = busca.resolver(FACIL)
    assert resultado.status is StatusBusca.CONCLUIDA
    assert resultado.motivo_interrupcao is None


def test_insoluvel_nunca_e_interrompida(fabrica):
    """Estado insolúvel é SEM_SOLUCAO, mesmo com limite mínimo."""
    resultado = fabrica(limite_nos=1).resolver(INSOLUVEL)
    assert resultado.status is StatusBusca.SEM_SOLUCAO
    assert resultado.motivo_interrupcao is None


def test_busca_esgotada_sem_interrupcao_e_sem_solucao():
    """Busca que devolve None sem atingir limite resulta em SEM_SOLUCAO."""

    class BuscaVazia(AlgoritmoBusca):
        """Busca falsa que esgota o espaço sem achar solução."""

        def _buscar(self, inicial):
            return None

        def nome(self) -> str:
            return "Vazia"

    resultado = BuscaVazia(limite_nos=5).resolver(FACIL)
    assert resultado.status is StatusBusca.SEM_SOLUCAO
