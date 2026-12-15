"""
Testes do script experimentos.gerar_instancias.
"""

import csv

import pytest

from experimentos.gerar_instancias import (
    CABECALHO,
    EXTREMOS,
    PROFUNDIDADES_PRINCIPAIS,
    POR_PROFUNDIDADE,
    gravar_csv,
    montar_conjunto,
)
from src.estado import Estado
from src.instancias import GeradorInstancias


@pytest.fixture(name="conjunto", scope="module")
def fixture_conjunto():
    """Conjunto completo de instâncias do experimento."""
    return montar_conjunto(GeradorInstancias(semente=42))


def test_composicao_do_conjunto(conjunto):
    """100 principais (20 por profundidade) e 5 extremos, todos distintos."""
    principais = [i for g, i in conjunto if g == "principal"]
    extremos = [i for g, i in conjunto if g == "extremo"]
    assert len(principais) == POR_PROFUNDIDADE * len(PROFUNDIDADES_PRINCIPAIS) == 100
    assert len(extremos) == sum(EXTREMOS.values()) == 5
    assert len({i.estado for _, i in conjunto}) == 105
    assert sorted({i.profundidade_otima for i in principais}) == [5, 10, 15, 20, 25]
    assert sorted({i.profundidade_otima for i in extremos}) == [30, 31]


def test_csv_ida_e_volta(conjunto, tmp_path):
    """O CSV tem cabeçalho, 105 linhas e estados que reconstroem as instâncias."""
    caminho = tmp_path / "saida" / "instancias.csv"
    gravar_csv(conjunto, caminho)
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert tuple(linhas[0].keys()) == CABECALHO
    assert len(linhas) == 105
    for linha, (grupo, instancia) in zip(linhas, conjunto):
        assert linha["grupo"] == grupo
        assert int(linha["profundidade_otima"]) == instancia.profundidade_otima
        assert Estado.de_string(linha["estado"]) == instancia.estado


def test_gravacao_deterministica(conjunto, tmp_path):
    """Gerar de novo com a mesma semente produz um arquivo idêntico."""
    primeiro = tmp_path / "a.csv"
    segundo = tmp_path / "b.csv"
    gravar_csv(conjunto, primeiro)
    gravar_csv(montar_conjunto(GeradorInstancias(semente=42)), segundo)
    assert primeiro.read_bytes() == segundo.read_bytes()
