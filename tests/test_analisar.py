"""
Testes do script experimentos.analisar (com dados sintéticos).
"""

import json
import statistics

import pytest

from experimentos.analisar import (
    BFS,
    COLUNAS_RESUMO,
    H1,
    H2,
    agregar_por_profundidade,
    comparar_pareado,
    contar_status,
    listar_incompletas,
    main,
    para_markdown,
    ler_resultados,
    relatorio_integridade,
    tabela_extremos,
)
from experimentos.executar import colunas, gravar_resultados


def _linha(
    id_, grupo, prof, algoritmo, status="concluida", exp=10, tempos=(0.1, 0.2, 0.3)
):
    concluida = status == "concluida"
    linha = {
        "id_instancia": id_,
        "grupo": grupo,
        "profundidade_otima": prof,
        "estado": "123456780",
        "algoritmo": algoritmo,
        "status": status,
        "motivo_interrupcao": "" if concluida else "nos",
        "custo": prof if concluida else "",
        "custo_igual_rotulo": True if concluida else "",
        "nos_expandidos": exp,
        "nos_gerados": exp * 2,
        "fronteira_maxima": exp // 2,
    }
    for i, tempo in enumerate(tempos, start=1):
        linha[f"tempo_{i}"] = f"{tempo:.6f}"
    return linha


def _gravar(tmp_path, linhas, nome="brutos.csv"):
    caminho = tmp_path / nome
    gravar_resultados(linhas, caminho, 3)
    return caminho


def _ler(tmp_path, linhas):
    return ler_resultados(_gravar(tmp_path, linhas))


def test_ler_resultados_converte_tipos_e_mediana(tmp_path):
    """Converte tipos; o tempo da execução é a mediana das repetições."""
    execucao = _ler(tmp_path, [_linha(1, "principal", 5, BFS, exp=7)])[0]
    assert execucao.profundidade == 5 and execucao.custo == 5
    assert execucao.expandidos == 7 and execucao.fronteira == 3
    assert execucao.tempo == pytest.approx(0.2)
    assert execucao.variacao_tempo == pytest.approx(1.0)  # (0,3 - 0,1) / 0,2
    assert execucao.concluida


def test_ler_resultados_cabecalho_invalido(tmp_path):
    """Cabeçalho diferente do esperado é recusado."""
    caminho = tmp_path / "ruim.csv"
    caminho.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        ler_resultados(caminho)


def test_ler_resultados_status_desconhecido(tmp_path):
    """Status fora de concluida/sem_solucao/interrompida é recusado."""
    linha = _linha(1, "principal", 5, BFS, status="outro")
    with pytest.raises(ValueError):
        _ler(tmp_path, [linha])


def test_media_exclui_interrompidas_e_conta_cada_status(tmp_path):
    """Interrompidas não entram nas médias; são apenas contadas."""
    execucoes = _ler(
        tmp_path,
        [
            _linha(1, "principal", 10, BFS, exp=10),
            _linha(2, "principal", 10, BFS, exp=20),
            _linha(3, "principal", 10, BFS, status="interrompida", exp=999),
        ],
    )
    (linha,) = agregar_por_profundidade(execucoes)
    assert linha["n_concluidas"] == 2 and linha["n_interrompidas"] == 1
    assert linha["expandidos_media"] == pytest.approx(15)
    assert linha["expandidos_desvio"] == pytest.approx(statistics.stdev([10, 20]))
    assert linha["tempo_media_s"] == pytest.approx(0.2)
    assert linha["variacao_tempo_media"] == pytest.approx(1.0)
    assert linha["tempo_por_no_us"] == pytest.approx(0.4 / 30 * 1e6)
    assert linha["custo_medio"] == 10


def test_celula_sem_concluidas_nao_tem_medias(tmp_path):
    """Se tudo foi interrompido, as métricas ficam vazias (None)."""
    execucoes = _ler(tmp_path, [_linha(1, "principal", 25, BFS, status="interrompida")])
    (linha,) = agregar_por_profundidade(execucoes)
    assert linha["n_concluidas"] == 0 and linha["n_interrompidas"] == 1
    assert linha["expandidos_media"] is None and linha["tempo_por_no_us"] is None


def test_agregacao_separa_grupos_e_ordena(tmp_path):
    """Só o grupo pedido entra; ordem por profundidade e depois por algoritmo."""
    execucoes = _ler(
        tmp_path,
        [
            _linha(1, "principal", 10, H2),
            _linha(1, "principal", 10, BFS),
            _linha(2, "principal", 5, BFS),
            _linha(3, "extremo", 31, BFS),
        ],
    )
    linhas = agregar_por_profundidade(execucoes)
    assert [(l["profundidade"], l["algoritmo"]) for l in linhas] == [
        (5, BFS),
        (10, H2),
        (10, BFS),
    ]
    assert agregar_por_profundidade(execucoes, "extremo")[0]["profundidade"] == 31


def test_comparacao_pareada(tmp_path):
    """Conta h2 > h1, = e <; razões médias; ignora instância incompleta."""
    dados = [(1, 100, 20, 10), (2, 80, 10, 10), (3, 60, 5, 6)]
    linhas = []
    for id_, bfs, h1, h2 in dados:
        linhas += [
            _linha(id_, "principal", 10, BFS, exp=bfs),
            _linha(id_, "principal", 10, H1, exp=h1),
            _linha(id_, "principal", 10, H2, exp=h2),
        ]
    linhas += [
        _linha(4, "principal", 10, BFS),
        _linha(4, "principal", 10, H1),
        _linha(4, "principal", 10, H2, status="interrompida"),
    ]
    (linha,) = comparar_pareado(_ler(tmp_path, linhas))
    assert linha["n_instancias"] == 3
    assert (
        linha["h2_expande_mais_que_h1"],
        linha["h2_igual_h1"],
        linha["h2_expande_menos_que_h1"],
    ) == (1, 1, 1)
    assert linha["razao_bfs_h2"] == pytest.approx((10 + 8 + 10) / 3)
    assert linha["razao_h1_h2"] == pytest.approx((2 + 1 + 5 / 6) / 3)


def test_extremos_ficam_em_tabela_propria(tmp_path):
    """Extremos aparecem por instância e algoritmo, sem médias."""
    execucoes = _ler(
        tmp_path,
        [
            _linha(2, "extremo", 31, H2),
            _linha(2, "extremo", 31, BFS),
            _linha(1, "principal", 5, BFS),
        ],
    )
    linhas = tabela_extremos(execucoes)
    assert [(l["id_instancia"], l["algoritmo"]) for l in linhas] == [(2, H2), (2, BFS)]
    assert linhas[0]["tempo_s"] == pytest.approx(0.2)


def test_contar_status_e_incompletas(tmp_path):
    """Contagem por profundidade e algoritmo, incluindo percentual interrompido."""
    execucoes = _ler(
        tmp_path,
        [
            _linha(1, "principal", 20, BFS),
            _linha(2, "principal", 20, BFS, status="interrompida"),
            _linha(3, "extremo", 31, BFS, status="interrompida"),
        ],
    )
    linhas = {l["profundidade"]: l for l in contar_status(execucoes)}
    assert linhas[20]["n_total"] == 2 and linhas[20]["pct_interrompidas"] == 50
    assert linhas[31]["n_concluidas"] == 0
    assert [i["id_instancia"] for i in listar_incompletas(execucoes)] == [2, 3]


def test_relatorio_de_integridade(tmp_path):
    """Informa total, status por algoritmo e instâncias por grupo."""
    execucoes = _ler(
        tmp_path,
        [
            _linha(1, "principal", 5, BFS),
            _linha(2, "extremo", 31, BFS, status="interrompida"),
        ],
    )
    texto = "\n".join(relatorio_integridade(execucoes))
    assert "2 execuções no total." in texto
    assert f"{BFS}: 1 interrompida" in texto and f"{BFS}: 1 concluida" in texto
    assert "Grupo extremo: 1 instâncias" in texto


def test_para_markdown_formata_e_trata_ausentes():
    """Cabeçalho, separador, formatos numéricos e '-' para valores ausentes."""
    tabela = para_markdown(
        [{"a": 1234.5, "b": None}], [("a", "A", ",.1f"), ("b", "B", ".2f")]
    )
    assert tabela.splitlines() == ["| A | B |", "|---|---|", "| 1.234,5 | - |"]
    assert {c[0] for c in COLUNAS_RESUMO} >= {
        "algoritmo",
        "profundidade",
        "tempo_media_s",
    }


def _dados_sinteticos():
    linhas = []
    for id_, prof in ((1, 5), (2, 10)):
        for algoritmo, exp in ((BFS, 100 * prof), (H1, 20 * prof), (H2, 5 * prof)):
            linhas.append(_linha(id_, "principal", prof, algoritmo, exp=exp))
    for algoritmo in (BFS, H1, H2):
        linhas.append(_linha(3, "extremo", 31, algoritmo, exp=5000))
    return linhas


def test_ponta_a_ponta_gera_tabelas_e_graficos(tmp_path):
    """Gera tabelas, CSV e PNG sem alterar os arquivos brutos."""
    pytest.importorskip("matplotlib")
    brutos = _gravar(tmp_path, _dados_sinteticos())
    limite = _gravar(
        tmp_path,
        [
            _linha(1, "principal", 5, BFS),
            _linha(2, "principal", 10, BFS, status="interrompida"),
            _linha(1, "principal", 5, H2),
            _linha(2, "principal", 10, H2),
        ],
        "limite.csv",
    )
    (tmp_path / "brutos_condicoes.json").write_text(
        json.dumps({"python": "3.13", "limite_nos": 200000}), encoding="utf-8"
    )
    bytes_antes = (brutos.read_bytes(), limite.read_bytes())

    saida = tmp_path / "analise"
    main(["--brutos", str(brutos), "--limite", str(limite), "--saida", str(saida)])

    for nome in (
        "tabelas.md",
        "tabela_resumo.csv",
        "comparacao_pareada.csv",
        "extremos.csv",
        "incompletas.csv",
        "limite_contagens.csv",
    ):
        assert (saida / nome).exists(), nome
    for nome in (
        "nos_expandidos",
        "tempo",
        "fronteira",
        "tempo_vs_nos",
        "limite_reduzido",
    ):
        assert (saida / "graficos" / f"{nome}.png").stat().st_size > 0, nome
    texto = (saida / "tabelas.md").read_text(encoding="utf-8")
    assert "## Integridade" in texto and "**limite_nos:** 200000" in texto
    assert "## Rodada com limite reduzido" in texto
    assert (brutos.read_bytes(), limite.read_bytes()) == bytes_antes


def test_ponta_a_ponta_sem_arquivo_de_limite(tmp_path, capsys):
    """Sem o CSV do limite reduzido, a etapa é ignorada com aviso."""
    pytest.importorskip("matplotlib")
    brutos = _gravar(tmp_path, _dados_sinteticos())
    saida = tmp_path / "analise"
    main(
        [
            "--brutos",
            str(brutos),
            "--limite",
            str(tmp_path / "nao_existe.csv"),
            "--saida",
            str(saida),
        ]
    )
    assert "etapa ignorada" in capsys.readouterr().out
    assert not (saida / "limite_contagens.csv").exists()
    assert "Rodada com limite reduzido" not in (saida / "tabelas.md").read_text("utf-8")
    assert len(colunas(3)) == 15
