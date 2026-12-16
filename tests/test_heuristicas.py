"""
Testes das heurísticas PecasForaDoLugar e DistanciaManhattan.
"""

from collections import deque

import pytest

from src.estado import Estado
from src.heuristicas import DistanciaManhattan, PecasForaDoLugar
from tests.auxiliares import estado_a_k_passos


@pytest.fixture(name="h1")
def fixture_h1():
    """Instância de PecasForaDoLugar."""
    return PecasForaDoLugar()


@pytest.fixture(name="h2")
def fixture_h2():
    """Instância de DistanciaManhattan."""
    return DistanciaManhattan()


# Valores calculados à mão: (tabuleiro, h1, h2)
CASOS_CONHECIDOS = [
    ((1, 2, 3, 4, 5, 6, 0, 7, 8), 2, 2),  # 7 e 8 deslocadas uma casa
    ((7, 2, 4, 5, 0, 6, 8, 3, 1), 6, 14),  # exemplo clássico (Russell & Norvig)
    ((1, 2, 3, 4, 5, 6, 8, 7, 0), 2, 2),  # 7 e 8 trocadas
    ((0, 8, 7, 6, 5, 4, 3, 2, 1), 7, 20),  # tabuleiro invertido
]


@pytest.mark.parametrize("tabuleiro, esperado_h1, _", CASOS_CONHECIDOS)
def test_h1_valores_conhecidos(h1, tabuleiro, esperado_h1, _):
    """h1 coincide com o valor calculado manualmente."""
    assert h1.calcular(Estado(tabuleiro)) == esperado_h1


@pytest.mark.parametrize("tabuleiro, _, esperado_h2", CASOS_CONHECIDOS)
def test_h2_valores_conhecidos(h2, tabuleiro, _, esperado_h2):
    """h2 coincide com o valor calculado manualmente."""
    assert h2.calcular(Estado(tabuleiro)) == esperado_h2


def test_h_zero_no_objetivo(h1, h2):
    """Ambas as heurísticas valem 0 no estado objetivo."""
    objetivo = Estado(Estado.OBJETIVO_JOGO)
    assert h1.calcular(objetivo) == 0
    assert h2.calcular(objetivo) == 0


def test_espaco_vazio_nao_conta(h1, h2):
    """Só o vazio fora do lugar (peças corretas) não gera custo."""
    # Todas as peças 1..8 nas posições corretas exige vazio no fim; aqui o vazio
    # está deslocado e apenas uma peça ocupa o lugar dele: custo 1 em ambas.
    estado = Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))
    assert h1.calcular(estado) == 1
    assert h2.calcular(estado) == 1


def test_h2_domina_h1(h1, h2):
    """h2(n) >= h1(n) em uma amostra reproduzível."""
    for semente in range(200):
        estado = Estado.gerar_estado_aleatorio(semente=semente)
        assert h2.calcular(estado) >= h1.calcular(estado)


@pytest.mark.parametrize("passos", range(1, 6))
def test_admissibilidade_distancia_conhecida(h1, h2, passos):
    """
    Para k <= 5, caminhos sem retrocesso a partir do objetivo são ótimos
    (o menor ciclo do espaço de estados tem 12 movimentos), logo h*(n) = k.
    """
    for semente in range(50):
        estado = estado_a_k_passos(passos, semente)
        assert h1.calcular(estado) <= passos
        assert h2.calcular(estado) <= passos


def test_nome_retorna_nome_da_classe(h1, h2):
    """nome() herdado retorna o nome da classe."""
    assert h1.nome() == "PecasForaDoLugar"
    assert h2.nome() == "DistanciaManhattan"


@pytest.fixture(name="distancias_otimas", scope="module")
def fixture_distancias_otimas():
    """
    Custo ótimo h*(n) de todos os estados alcançáveis: uma BFS a partir do
    objetivo (os movimentos são reversíveis, então a distância é simétrica).
    """
    objetivo = Estado(Estado.OBJETIVO_JOGO)
    distancias = {objetivo: 0}
    fila = deque([objetivo])
    while fila:
        atual = fila.popleft()
        for _, filho in atual.sucessores():
            if filho not in distancias:
                distancias[filho] = distancias[atual] + 1
                fila.append(filho)
    return distancias


def test_admissibilidade_completa(h1, h2, distancias_otimas):
    """h1 <= h2 <= h* em todos os 181.440 estados alcançáveis."""
    assert len(distancias_otimas) == 181440
    for estado, custo_real in distancias_otimas.items():
        valor_h1 = h1.calcular(estado)
        valor_h2 = h2.calcular(estado)
        assert valor_h1 <= valor_h2 <= custo_real


def test_consistencia_completa(h1, h2, distancias_otimas):
    """h(n) <= 1 + h(n') para todo estado alcançável n e todo sucessor n'."""
    valores_h1 = {estado: h1.calcular(estado) for estado in distancias_otimas}
    valores_h2 = {estado: h2.calcular(estado) for estado in distancias_otimas}
    for estado in distancias_otimas:
        for _, filho in estado.sucessores():
            assert valores_h1[estado] <= 1 + valores_h1[filho]
            assert valores_h2[estado] <= 1 + valores_h2[filho]
