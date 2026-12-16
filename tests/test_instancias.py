"""
Testes do GeradorInstancias e da Instancia.
"""

import pytest

from src.busca import AEstrela, BuscaLargura
from src.estado import Estado
from src.heuristicas import DistanciaManhattan
from src.instancias import GeradorInstancias, Instancia


@pytest.fixture(name="gerador", scope="module")
def fixture_gerador():
    """Gerador compartilhado (a BFS completa roda uma única vez)."""
    return GeradorInstancias(semente=42)


def test_distribuicao_total(gerador):
    """Soma 181.440 estados, com 1 no objetivo, 20 na profundidade 5 e 2 na 31."""
    distribuicao = gerador.distribuicao()
    assert sum(distribuicao.values()) == 181440
    assert min(distribuicao) == 0 and max(distribuicao) == 31
    assert distribuicao[0] == 1
    assert distribuicao[5] == 20
    assert distribuicao[31] == 2


def test_mesma_semente_mesma_amostra(gerador):
    """A amostragem é reproduzível e depende da semente."""
    assert gerador.amostrar(15, 20) == gerador.amostrar(15, 20)
    assert GeradorInstancias(semente=7).amostrar(15, 20) != gerador.amostrar(15, 20)


def test_amostra_independe_de_outras_profundidades(gerador):
    """Pedir outras profundidades antes não altera a amostra de uma profundidade."""
    novo = GeradorInstancias(semente=42)
    novo.amostrar(10, 5)
    assert novo.amostrar(20, 5) == gerador.amostrar(20, 5)


@pytest.mark.parametrize("profundidade", [5, 10, 15, 20, 25])
def test_distintas_solucionaveis_e_rotuladas(gerador, profundidade):
    """20 instâncias distintas, solucionáveis e com o rótulo da profundidade."""
    instancias = gerador.amostrar(profundidade, 20)
    assert len(instancias) == 20
    assert len({i.estado for i in instancias}) == 20
    assert all(i.estado.eh_solucionavel() for i in instancias)
    assert all(i.profundidade_otima == profundidade for i in instancias)


@pytest.mark.parametrize(
    "profundidade, fabrica",
    [
        (5, BuscaLargura),
        (10, BuscaLargura),
        (15, lambda: AEstrela(DistanciaManhattan())),
        (20, lambda: AEstrela(DistanciaManhattan())),
        (31, lambda: AEstrela(DistanciaManhattan())),
    ],
)
def test_rotulo_confere_com_custo_da_busca(gerador, profundidade, fabrica):
    """O custo ótimo encontrado por um algoritmo independente iguala o rótulo."""
    for instancia in gerador.amostrar(profundidade, 2):
        resultado = fabrica().resolver(instancia.estado)
        assert resultado.encontrou_solucao
        assert resultado.tamanho_caminho() == instancia.profundidade_otima


@pytest.mark.parametrize("profundidade", [-1, 32, 100])
def test_profundidade_invalida(gerador, profundidade):
    """Profundidade fora do intervalo alcançável é recusada."""
    with pytest.raises(ValueError):
        gerador.amostrar(profundidade, 1)


@pytest.mark.parametrize("profundidade, quantidade", [(5, 21), (31, 3), (10, -1)])
def test_quantidade_invalida(gerador, profundidade, quantidade):
    """Pedir mais estados do que existem (ou quantidade negativa) é recusado."""
    with pytest.raises(ValueError):
        gerador.amostrar(profundidade, quantidade)


def test_quantidade_zero_retorna_lista_vazia(gerador):
    """Quantidade zero é válida e devolve lista vazia."""
    assert gerador.amostrar(10, 0) == []


def test_profundidade_5_com_todos_os_estados(gerador):
    """Pedir todos os 20 estados da profundidade 5 devolve estados distintos."""
    assert len({i.estado for i in gerador.amostrar(5, 20)}) == 20


def test_texto_converte_de_volta_para_estado():
    """`texto` é compatível com Estado.de_string."""
    estado = Estado.de_string("867254301")
    instancia = Instancia(estado, 31)
    assert instancia.texto == "867254301"
    assert Estado.de_string(instancia.texto) == estado
