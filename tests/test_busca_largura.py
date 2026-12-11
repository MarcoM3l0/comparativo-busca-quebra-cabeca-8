"""Testes da BuscaLargura (BFS)."""

import random

import pytest

from src.busca import BuscaLargura
from src.estado import Estado

OPOSTA = {"cima": "baixo", "baixo": "cima", "esquerda": "direita", "direita": "esquerda"}


def _aplicar(estado, acoes):
    """Aplica a sequência de ações ao estado e retorna o estado final."""
    for acao in acoes:
        estado = dict(estado.sucessores())[acao]
    return estado


def _a_k_passos(passos, semente):
    """Estado a `passos` movimentos do objetivo (ótimo para passos <= 5)."""
    gerador = random.Random(semente)
    estado = Estado(Estado.OBJETIVO_JOGO)
    ultima = None
    for _ in range(passos):
        opcoes = [(a, s) for a, s in estado.sucessores() if a != OPOSTA.get(ultima)]
        ultima, estado = gerador.choice(opcoes)
    return estado


def test_nome():
    """O nome do algoritmo é BFS."""
    assert BuscaLargura().nome() == "BFS"


def test_solucao_em_1_movimento():
    """Estado a 1 movimento do objetivo."""
    resultado = BuscaLargura().resolver(Estado((1, 2, 3, 4, 5, 6, 7, 0, 8)))
    assert resultado.encontrou_solucao
    assert resultado.acoes == ["direita"]


def test_solucao_em_2_movimentos():
    """Estado a 2 movimentos do objetivo."""
    resultado = BuscaLargura().resolver(Estado((1, 2, 3, 4, 5, 6, 0, 7, 8)))
    assert resultado.acoes == ["direita", "direita"]


@pytest.mark.parametrize("passos", [3, 4, 5])
def test_solucao_em_n_movimentos_conhecidos(passos):
    """Estados a k <= 5 movimentos têm solução ótima de exatamente k ações."""
    for semente in range(10):
        estado = _a_k_passos(passos, semente)
        resultado = BuscaLargura().resolver(estado)
        assert resultado.tamanho_caminho() == passos
        assert _aplicar(estado, resultado.acoes).eh_objetivo()


def test_estado_mais_dificil_31_movimentos():
    """O estado 867254301 exige 31 movimentos (profundidade máxima do 8-puzzle)."""
    estado = Estado.de_string("867254301")
    resultado = BuscaLargura().resolver(estado)
    assert resultado.tamanho_caminho() == 31
    assert _aplicar(estado, resultado.acoes).eh_objetivo()


def test_estado_inicial_igual_ao_objetivo():
    """Caminho vazio, sem expansões, com a raiz contada como gerada."""
    resultado = BuscaLargura().resolver(Estado(Estado.OBJETIVO_JOGO))
    assert resultado.encontrou_solucao
    assert not resultado.acoes
    assert resultado.nos_expandidos == 0
    assert resultado.nos_gerados == 1


def test_acoes_levam_ao_objetivo_em_instancias_aleatorias():
    """Aplicar as ações retornadas realmente alcança o objetivo."""
    for semente in range(5):
        estado = Estado.gerar_estado_aleatorio(semente=semente)
        resultado = BuscaLargura().resolver(estado)
        assert resultado.encontrou_solucao
        assert _aplicar(estado, resultado.acoes).eh_objetivo()


def test_rejeita_insoluvel():
    """Estado insolúvel retorna sem solução."""
    resultado = BuscaLargura().resolver(Estado((1, 2, 3, 4, 5, 6, 8, 7, 0)))
    assert not resultado.encontrou_solucao
    assert not resultado.acoes
    assert resultado.nos_expandidos == 0


def test_metricas_coerentes():
    """Métricas: gerados >= expandidos e fronteira máxima positiva."""
    resultado = BuscaLargura().resolver(Estado((1, 2, 3, 4, 5, 6, 0, 7, 8)))
    assert resultado.nos_gerados >= resultado.nos_expandidos > 0
    assert resultado.fronteira_maxima > 0


def test_contadores_nao_acumulam_entre_execucoes():
    """Reutilizar a mesma instância produz as mesmas métricas."""
    busca = BuscaLargura()
    estado = Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
    primeiro = busca.resolver(estado)
    segundo = busca.resolver(estado)
    assert primeiro.nos_expandidos == segundo.nos_expandidos
    assert primeiro.nos_gerados == segundo.nos_gerados
    assert primeiro.fronteira_maxima == segundo.fronteira_maxima
