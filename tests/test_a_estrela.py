"""
Testes do A* (AEstrela).
"""

import pytest

from src.busca import AEstrela, BuscaLargura
from src.estado import Estado
from src.heuristicas import DistanciaManhattan, Heuristica, PecasForaDoLugar

SEMENTES = range(8)


class HeuristicaZero(Heuristica):
    """Heurística nula (A* se comporta como busca de custo uniforme)."""

    def calcular(self, estado) -> int:
        return 0


class HeuristicaInconsistente(Heuristica):
    """Admissível (<= Manhattan), mas inconsistente: força reabertura de nós."""

    def __init__(self):
        self._manhattan = DistanciaManhattan()

    def calcular(self, estado) -> int:
        if estado.posicao_vazia() % 2 == 0:
            return self._manhattan.calcular(estado)
        return 0


def _aplicar(estado, acoes):
    """Aplica as ações ao estado e retorna o estado final."""
    for acao in acoes:
        estado = dict(estado.sucessores())[acao]
    return estado


@pytest.fixture(name="otimos", scope="module")
def fixture_otimos():
    """Custo ótimo (via BFS) das instâncias reproduzíveis."""
    return {
        semente: BuscaLargura()
        .resolver(Estado.gerar_estado_aleatorio(semente=semente))
        .tamanho_caminho()
        for semente in SEMENTES
    }


@pytest.mark.parametrize(
    "fabrica, quantidade",
    [
        (PecasForaDoLugar, 8),
        (DistanciaManhattan, 8),
        (HeuristicaInconsistente, 8),
        (HeuristicaZero, 2),
    ],
)
def test_custo_igual_ao_da_bfs(fabrica, quantidade, otimos):
    """A* com heurística admissível encontra solução com o mesmo custo da BFS."""
    for semente in range(quantidade):
        estado = Estado.gerar_estado_aleatorio(semente=semente)
        resultado = AEstrela(fabrica()).resolver(estado)
        assert resultado.encontrou_solucao
        assert resultado.tamanho_caminho() == otimos[semente]
        assert _aplicar(estado, resultado.acoes).eh_objetivo()


def test_manhattan_expande_menos_ou_igual_que_pecas_fora_do_lugar():
    """Em uma amostra com seed, h2 nunca expande mais nós que h1 e é melhor no total."""
    total_h1 = total_h2 = 0
    for semente in range(15):
        estado = Estado.gerar_estado_aleatorio(semente=semente)
        h1 = AEstrela(PecasForaDoLugar()).resolver(estado).nos_expandidos
        h2 = AEstrela(DistanciaManhattan()).resolver(estado).nos_expandidos
        assert h2 <= h1
        total_h1 += h1
        total_h2 += h2
    assert total_h2 < total_h1


def test_estado_mais_dificil_31_movimentos():
    """A* com Manhattan encontra a solução ótima de 31 movimentos."""
    estado = Estado.de_string("867254301")
    resultado = AEstrela(DistanciaManhattan()).resolver(estado)
    assert resultado.tamanho_caminho() == 31
    assert _aplicar(estado, resultado.acoes).eh_objetivo()


def test_estado_inicial_igual_ao_objetivo():
    """Caminho vazio, sem expansões e com a raiz contada como gerada."""
    resultado = AEstrela(DistanciaManhattan()).resolver(Estado(Estado.OBJETIVO_JOGO))
    assert resultado.encontrou_solucao
    assert resultado.acoes == []
    assert resultado.nos_expandidos == 0
    assert resultado.nos_gerados == 1


def test_rejeita_insoluvel():
    """Estado insolúvel retorna sem solução, sem executar a busca."""
    resultado = AEstrela(DistanciaManhattan()).resolver(
        Estado((1, 2, 3, 4, 5, 6, 8, 7, 0))
    )
    assert not resultado.encontrou_solucao
    assert resultado.nos_expandidos == 0


def test_nome_inclui_heuristica():
    """O nome identifica a heurística injetada."""
    assert AEstrela(DistanciaManhattan()).nome() == "A* (DistanciaManhattan)"
    assert AEstrela(PecasForaDoLugar()).nome() == "A* (PecasForaDoLugar)"


def test_metricas_coerentes():
    """Métricas: gerados >= expandidos e fronteira máxima positiva."""
    resultado = AEstrela(DistanciaManhattan()).resolver(
        Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
    )
    assert resultado.nos_gerados >= resultado.nos_expandidos > 0
    assert resultado.fronteira_maxima > 0


def test_contadores_nao_acumulam_entre_execucoes():
    """Reutilizar a mesma instância produz as mesmas métricas."""
    busca = AEstrela(DistanciaManhattan())
    estado = Estado.gerar_estado_aleatorio(semente=3)
    primeiro = busca.resolver(estado)
    segundo = busca.resolver(estado)
    assert primeiro.nos_expandidos == segundo.nos_expandidos
    assert primeiro.nos_gerados == segundo.nos_gerados
    assert primeiro.fronteira_maxima == segundo.fronteira_maxima


def test_reabre_no_quando_encontra_g_menor(monkeypatch):
    """Com heurística inconsistente, um estado volta à fronteira com g menor."""
    # pylint: disable=import-outside-toplevel
    import heapq

    original = heapq.heappush
    reinseridos = []
    vistos = set()

    def heappush_espiao(fronteira, item):
        no = item[3]
        if no.estado in vistos:
            reinseridos.append(no)
        vistos.add(no.estado)
        original(fronteira, item)

    monkeypatch.setattr(heapq, "heappush", heappush_espiao)
    estado = Estado.gerar_estado_aleatorio(semente=0)
    resultado = AEstrela(HeuristicaInconsistente()).resolver(estado)
    assert reinseridos
    assert (
        resultado.tamanho_caminho() == BuscaLargura().resolver(estado).tamanho_caminho()
    )
