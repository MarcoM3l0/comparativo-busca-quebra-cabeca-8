"""
Testes do Comparador.
"""

import pytest

from src.busca import AEstrela, AlgoritmoBusca, BuscaLargura
from src.comparador import Comparador
from src.estado import Estado
from src.heuristicas import DistanciaManhattan, PecasForaDoLugar

INSOLUVEL = Estado((1, 2, 3, 4, 5, 6, 8, 7, 0))


class BuscaRegistradora(AlgoritmoBusca):
    """Busca falsa que registra os estados recebidos em `resolver`."""

    def __init__(self, rotulo):
        super().__init__()
        self.rotulo = rotulo
        self.recebidos = []

    def resolver(self, inicial):
        self.recebidos.append(inicial)
        return super().resolver(inicial)

    def _buscar(self, inicial):
        return None

    def nome(self) -> str:
        return self.rotulo


def test_lista_vazia_de_algoritmos_levanta_erro():
    """Comparador exige ao menos um algoritmo."""
    with pytest.raises(ValueError):
        Comparador([])


def test_resultados_na_ordem_dos_algoritmos():
    """Cada Resultado carrega o nome do algoritmo correspondente, na ordem."""
    comparador = Comparador([BuscaRegistradora("A"), BuscaRegistradora("B")])
    resultados = comparador.comparar(Estado((1, 2, 3, 4, 5, 6, 0, 7, 8)))
    assert [r.algoritmo for r in resultados] == ["A", "B"]


def test_mesmas_instancias_para_todos_os_algoritmos():
    """Todos os algoritmos recebem exatamente os mesmos estados, na mesma ordem."""
    a, b = BuscaRegistradora("A"), BuscaRegistradora("B")
    estados = [Estado.gerar_estado_aleatorio(semente=s) for s in range(4)]
    Comparador([a, b]).comparar_instancias(estados)
    assert len(a.recebidos) == 4
    assert all(x is y for x, y in zip(a.recebidos, b.recebidos))
    assert all(x is y for x, y in zip(a.recebidos, estados))


def test_forma_do_resultado_por_instancia():
    """comparar_instancias devolve [instância][algoritmo]; lista vazia gera []."""
    comparador = Comparador([BuscaRegistradora("A"), BuscaRegistradora("B")])
    estados = [Estado.gerar_estado_aleatorio(semente=s) for s in range(3)]
    resultados = comparador.comparar_instancias(estados)
    assert len(resultados) == 3
    assert all(len(linha) == 2 for linha in resultados)
    assert comparador.comparar_instancias([]) == []


def test_integracao_bfs_e_a_estrela_mesmo_custo():
    """Algoritmos reais retornam o mesmo custo ótimo em instâncias com seed."""
    comparador = Comparador(
        [BuscaLargura(), AEstrela(PecasForaDoLugar()), AEstrela(DistanciaManhattan())]
    )
    estados = [Estado.gerar_estado_aleatorio(semente=s) for s in range(3)]
    for linha in comparador.comparar_instancias(estados):
        assert all(r.encontrou_solucao for r in linha)
        assert len({r.tamanho_caminho() for r in linha}) == 1
        assert [r.algoritmo for r in linha] == [
            "BFS", "A* (PecasForaDoLugar)", "A* (DistanciaManhattan)"
        ]


def test_insoluvel_sem_solucao_em_todos():
    """Estado insolúvel resulta em 'sem solução' para todos os algoritmos."""
    comparador = Comparador([BuscaLargura(), AEstrela(DistanciaManhattan())])
    resultados = comparador.comparar(INSOLUVEL)
    assert all(not r.encontrou_solucao for r in resultados)
