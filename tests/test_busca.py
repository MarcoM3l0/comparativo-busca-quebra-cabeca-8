"""
Testes do método resolver de AlgoritmoBusca (com buscas falsas).
"""

# pylint: disable=protected-access

from src.busca import AlgoritmoBusca
from src.estado import Estado
from src.no import No

SOLUCIONAVEL = Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
INSOLUVEL = Estado((1, 2, 3, 4, 5, 6, 8, 7, 0))


class BuscaFixa(AlgoritmoBusca):
    """Busca falsa que devolve um nó pré-definido e preenche as métricas."""

    def __init__(self, no_resposta):
        super().__init__()
        self.no_resposta = no_resposta
        self.chamadas = 0

    def _buscar(self, inicial):
        self.chamadas += 1
        self._nos_expandidos += 4
        self._nos_gerados += 9
        self._fronteira_maxima = max(self._fronteira_maxima, 5)
        return self.no_resposta

    def nome(self) -> str:
        return "Fixa"


def _no_com_duas_acoes():
    raiz = No(SOLUCIONAVEL)
    filho = No(SOLUCIONAVEL, raiz, "esquerda", 1)
    return No(SOLUCIONAVEL, filho, "cima", 2)


def test_insoluvel_nao_chama_buscar():
    """Estado insolúvel retorna sem solução e não executa `_buscar`."""
    busca = BuscaFixa(_no_com_duas_acoes())
    resultado = busca.resolver(INSOLUVEL)
    assert busca.chamadas == 0
    assert resultado.encontrou_solucao is False
    assert not resultado.acoes
    assert resultado.algoritmo == "Fixa"


def test_resultado_com_solucao():
    """O Resultado reflete o nó devolvido e as métricas da busca."""
    busca = BuscaFixa(_no_com_duas_acoes())
    resultado = busca.resolver(SOLUCIONAVEL)
    assert resultado.encontrou_solucao is True
    assert resultado.acoes == ["esquerda", "cima"]
    assert resultado.nos_expandidos == 4
    assert resultado.nos_gerados == 9
    assert resultado.fronteira_maxima == 5
    assert resultado.algoritmo == "Fixa"


def test_buscar_retorna_none():
    """`_buscar` retornando None gera Resultado sem solução, com métricas."""
    resultado = BuscaFixa(None).resolver(SOLUCIONAVEL)
    assert resultado.encontrou_solucao is False
    assert not resultado.acoes
    assert resultado.nos_expandidos == 4


def test_contadores_zerados_entre_execucoes():
    """Duas chamadas seguidas não acumulam contadores."""
    busca = BuscaFixa(None)
    busca.resolver(SOLUCIONAVEL)
    resultado = busca.resolver(SOLUCIONAVEL)
    assert resultado.nos_expandidos == 4
    assert resultado.nos_gerados == 9
    assert resultado.fronteira_maxima == 5


def test_tempo_execucao_nao_negativo():
    """O tempo medido é não negativo."""
    assert BuscaFixa(None).resolver(SOLUCIONAVEL).tempo_execucao >= 0
