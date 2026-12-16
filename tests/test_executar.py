"""
Testes do script experimentos.executar.
"""

import csv
import hashlib
import json

import pytest

from experimentos.executar import (
    colunas,
    criar_algoritmos,
    executar_instancia,
    ler_instancias,
    main,
    resumir,
    selecionar_por_celula,
)
from src.busca import AlgoritmoBusca
from src.comparador import Comparador
from src.estado import Estado
from src.instancias import Instancia

# Estados de profundidade conhecida (testes de BFS/A* do projeto)
D1 = Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))
D1_OUTRO = Estado((1, 2, 3, 4, 5, 0, 7, 8, 6))
D2 = Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
D31 = Estado.de_string("867254301")

CSV_INSTANCIAS = (
    "id,grupo,profundidade_otima,estado\n"
    "1,principal,1,123456708\n"
    "2,principal,1,123450786\n"
    "3,principal,2,123456078\n"
    "4,extremo,31,867254301\n"
)


@pytest.fixture(name="arquivo_instancias")
def fixture_arquivo_instancias(tmp_path):
    """CSV pequeno de instâncias, escrito à mão."""
    caminho = tmp_path / "instancias.csv"
    caminho.write_text(CSV_INSTANCIAS, encoding="utf-8")
    return caminho


def _comparador(limite_nos=None):
    return Comparador(criar_algoritmos(limite_nos))


def test_colunas_dependem_das_repeticoes():
    """12 colunas de métricas mais um tempo por repetição."""
    assert len(colunas(3)) == 15
    assert colunas(2)[-2:] == ("tempo_1", "tempo_2")


def test_ler_instancias(arquivo_instancias):
    """Lê id, grupo, profundidade e estado de cada linha."""
    registros = ler_instancias(arquivo_instancias)
    assert [r[0] for r in registros] == [1, 2, 3, 4]
    assert registros[3][1] == "extremo"
    assert registros[3][2] == Instancia(D31, 31)


def test_ler_instancias_cabecalho_invalido(tmp_path):
    """Cabeçalho diferente do esperado é recusado."""
    caminho = tmp_path / "ruim.csv"
    caminho.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        ler_instancias(caminho)


def test_ler_instancias_insoluvel(tmp_path):
    """Estado insolúvel no arquivo é recusado."""
    caminho = tmp_path / "insoluvel.csv"
    caminho.write_text(
        "id,grupo,profundidade_otima,estado\n1,principal,3,123456870\n", encoding="utf-8"
    )
    with pytest.raises(ValueError):
        ler_instancias(caminho)


def test_selecionar_por_celula(arquivo_instancias):
    """Mantém as N primeiras de cada (grupo, profundidade)."""
    registros = ler_instancias(arquivo_instancias)
    assert [r[0] for r in selecionar_por_celula(registros, 1)] == [1, 3, 4]
    assert len(selecionar_por_celula(registros, 2)) == 4


def test_executar_instancia_concluida():
    """Uma linha por algoritmo, concluída e com custo igual ao rótulo."""
    linhas = executar_instancia(_comparador(), (7, "principal", Instancia(D2, 2)), 2)
    assert [l["algoritmo"] for l in linhas] == [
        "BFS", "A* (PecasForaDoLugar)", "A* (DistanciaManhattan)"
    ]
    for linha in linhas:
        assert linha["id_instancia"] == 7
        assert linha["status"] == "concluida"
        assert linha["custo"] == 2
        assert linha["custo_igual_rotulo"] is True
        assert linha["estado"] == "123456078"
        assert "tempo_1" in linha and "tempo_2" in linha and "tempo_3" not in linha
        assert set(linha) == set(colunas(2))


def test_rotulo_divergente_e_detectado():
    """Se o custo difere do rótulo, custo_igual_rotulo é False."""
    linhas = executar_instancia(_comparador(), (1, "principal", Instancia(D2, 5)), 1)
    assert all(l["custo_igual_rotulo"] is False for l in linhas)
    assert resumir(linhas)["divergentes"] == 3


def test_execucao_interrompida_nao_tem_custo():
    """Interrompida: sem custo, sem comparação com o rótulo e com o motivo."""
    linhas = executar_instancia(_comparador(1), (1, "principal", Instancia(D2, 2)), 1)
    for linha in linhas:
        assert linha["status"] == "interrompida"
        assert linha["motivo_interrupcao"] == "nos"
        assert linha["custo"] == ""
        assert linha["custo_igual_rotulo"] == ""
    assert resumir(linhas)["divergentes"] == 0


def test_metricas_nao_deterministicas_levantam_erro():
    """Métricas diferentes entre repetições indicam erro no experimento."""

    class BuscaInstavel(AlgoritmoBusca):
        """Busca falsa cujo número de expansões muda a cada chamada."""

        def __init__(self):
            super().__init__()
            self._chamadas = 0

        def _buscar(self, inicial):
            self._chamadas += 1
            self._nos_expandidos = self._chamadas
            return None

        def nome(self) -> str:
            return "Instavel"

    with pytest.raises(RuntimeError):
        executar_instancia(
            Comparador([BuscaInstavel()]), (1, "principal", Instancia(D2, 2)), 2
        )


def test_resumir_conta_por_algoritmo_e_status():
    """O resumo agrupa por (algoritmo, status)."""
    linhas = executar_instancia(_comparador(), (1, "principal", Instancia(D1, 1)), 1)
    linhas += executar_instancia(_comparador(1), (2, "principal", Instancia(D2, 2)), 1)
    por_status = resumir(linhas)["por_status"]
    assert por_status[("BFS", "concluida")] == 1
    assert por_status[("BFS", "interrompida")] == 1


def test_ponta_a_ponta(arquivo_instancias, tmp_path, capsys):
    """Gera o CSV bruto e o JSON de condições, com limite baixo na instância difícil."""
    saida = tmp_path / "res" / "bruto.csv"
    main(["--instancias", str(arquivo_instancias), "--saida", str(saida),
          "--limite-nos", "50", "--repeticoes", "2", "--por-celula", "1"])

    with saida.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    assert len(linhas) == 9  # 3 instâncias (por célula) x 3 algoritmos
    assert tuple(linhas[0]) == colunas(2)
    status = {(l["id_instancia"], l["algoritmo"]): l["status"] for l in linhas}
    assert status[("1", "BFS")] == "concluida"
    assert status[("4", "BFS")] == "interrompida"
    assert all(l["custo"] == "" for l in linhas if l["status"] == "interrompida")
    assert "iguais ao rótulo" in capsys.readouterr().out

    condicoes = json.loads((tmp_path / "res" / "bruto_condicoes.json").read_text("utf-8"))
    assert condicoes["limite_nos"] == 50
    assert condicoes["repeticoes"] == 2
    assert condicoes["por_celula"] == 1
    assert condicoes["instancias_sha256"] == hashlib.sha256(
        arquivo_instancias.read_bytes()
    ).hexdigest()
    assert {"python", "sistema", "processador", "data_hora", "commit"} <= set(condicoes)


def test_parametros_invalidos(arquivo_instancias, tmp_path):
    """Repetições ou amostra por célula menores que 1 são recusadas."""
    base = ["--instancias", str(arquivo_instancias), "--saida", str(tmp_path / "x.csv")]
    with pytest.raises(SystemExit):
        main(base + ["--repeticoes", "0"])
    with pytest.raises(SystemExit):
        main(base + ["--por-celula", "0"])
