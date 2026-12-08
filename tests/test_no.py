"""Testes para a classe No"""

from src.estado import Estado
from src.no import No

def _criar_cadeia():
    raiz = No(Estado([1, 2, 3, 4, 0, 5, 6, 7, 8]))
    acao1, estado1 = raiz.estado.sucessores()[0]
    filho1 = No(estado1, raiz, acao1, raiz.custo_caminho + 1)
    acao2, estado2 = filho1.estado.sucessores()[-1]
    neto = No(estado2, filho1, acao2, filho1.custo_caminho + 1)
    return raiz, filho1, neto


def test_raiz_valores_padrao():
    """Testa a criação de um nó raiz com valores padrão."""
    raiz = No(Estado(Estado.OBJETIVO_JOGO))
    assert raiz.pai is None
    assert raiz.acao is None
    assert raiz.custo_caminho == 0
    assert raiz.caminho_acoes() == []
    assert raiz.caminho_estados() == [raiz.estado]


def test_caminho_de_acoes_na_ordem():
    """Testa a ordem das ações no caminho."""
    _, filho, neto = _criar_cadeia()
    assert neto.caminho_acoes() == [filho.acao, neto.acao]
    assert filho.caminho_acoes() == [filho.acao]


def test_caminho_de_estados_na_ordem():
    """Testa a ordem dos estados no caminho."""
    raiz, filho, neto = _criar_cadeia()
    estados = neto.caminho_estados()
    assert estados == [raiz.estado, filho.estado, neto.estado]
    assert estados[0] == raiz.estado
    assert estados[-1] == neto.estado


def test_guarda_custo_e_pai():
    """Testa se o nó guarda corretamente o custo do caminho e o nó pai."""
    raiz, filho, neto = _criar_cadeia()
    assert filho.pai is raiz
    assert neto.pai is filho
    assert (raiz.custo_caminho, filho.custo_caminho, neto.custo_caminho) == (0, 1, 2)


def test_caminho_longo_sem_estouro_de_recursao():
    """
    Testa se o caminho de ações e estados funciona para uma cadeia longa sem estourar a recursão.
    """
    no = No(Estado(Estado.OBJETIVO_JOGO))
    for _ in range(5000):
        no = No(no.estado, no, "cima", no.custo_caminho + 1)
    assert len(no.caminho_acoes()) == 5000
    assert len(no.caminho_estados()) == 5001
