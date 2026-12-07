"""
Testes do núcleoda classe Estado.
"""

import pytest

from src.estado import Estado

def test_construcao():
    """Testa a construção de um objeto Estado com um tabuleiro válido."""
    estado = Estado([1, 2, 3, 4, 5, 6, 7, 8, 0])
    assert estado.tabuleiro == (1, 2, 3, 4, 5, 6, 7, 8, 0)
    assert isinstance(estado.tabuleiro, tuple)

@pytest.mark.parametrize("invalido", [
    (1, 2, 3),
    (1, 2, 3, 4, 5, 6, 7, 8, 0, 9),
    (1, 1, 3, 4, 5, 6, 7, 8, 0),
    (1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 2, 3, 4, 5, 6, 7, 8, -1),
])
def test_construcao_invalida(invalido):
    """Testa a construção de um objeto Estado com tabuleiros inválidos."""
    with pytest.raises(ValueError):
        Estado(invalido)

@pytest.mark.parametrize("tabuleiro, esperado", [
    ((0, 1, 2, 3, 4, 5, 6, 7, 8), 0),
    ((1, 2, 3, 4, 0, 5, 6, 7, 8), 4),
    ((1, 2, 3, 4, 5, 6, 7, 8, 0), 8),
])
def test_posicao_vazia(tabuleiro, esperado):
    """Testa se a função `posicao_vazia` retorna a posição correta do espaço vazio."""
    estado = Estado(tabuleiro)
    assert estado.posicao_vazia() == esperado

def test_eh_objetivo():
    """
    Testa se a função `eh_objetivo` retorna True para o estado objetivo e False 
    para outros estados.
    """
    estado_objetivo = Estado(Estado.OBJETIVO_JOGO)
    estado_nao_objetivo = Estado([1, 2, 3, 4, 5, 6, 0, 7, 8])
    assert estado_objetivo.eh_objetivo() is True
    assert estado_nao_objetivo.eh_objetivo() is False

def test_igualdade_e_hash():
    """Testa a igualdade e o hash de objetos Estado."""
    estado1 = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    estado2 = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    estado3 = Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))

    assert estado1 == estado2
    assert estado1 != estado3
    assert estado1 != "não é um estado"
    assert hash(estado1) == hash(estado2)
    assert hash(estado1) != hash(estado3)
    assert len({estado1, estado2, estado3}) == 2

def test_str():
    """Testa a representação em string de um objeto Estado."""
    estado = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    representacao_esperada = "1 2 3\n4 5 6\n7 8 _"
    assert str(estado) == representacao_esperada
