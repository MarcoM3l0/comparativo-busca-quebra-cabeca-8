"""
Analisa os CSV brutos do experimento: tabelas, médias por profundidade e gráficos.

Uso (na raiz do projeto):
    python -m experimentos.analisar [--brutos resultados/resultados_brutos.csv]
        [--limite resultados/resultados_limite_10000.csv] [--saida resultados]

Regras: só execuções concluídas entram nas médias; execuções interrompidas são
apenas contadas. Os arquivos brutos nunca são alterados.
Requer matplotlib (requirements-experimentos.txt) apenas para os gráficos.
"""

import argparse
import csv
import json
import statistics
from dataclasses import dataclass
from pathlib import Path

from experimentos.executar import COLUNAS_BASE

STATUS_VALIDOS = ("concluida", "sem_solucao", "interrompida")
BFS = "BFS"
H1 = "A* (PecasForaDoLugar)"
H2 = "A* (DistanciaManhattan)"


@dataclass(frozen=True)
class Execucao:
    """Uma linha do CSV bruto: uma instância resolvida por um algoritmo."""

    id_instancia: int
    grupo: str
    profundidade: int
    algoritmo: str
    status: str
    motivo: str
    custo: int | None
    expandidos: int
    gerados: int
    fronteira: int
    tempos: tuple[float, ...]

    @property
    def concluida(self) -> bool:
        """Indica se a busca terminou com solução."""
        return self.status == "concluida"

    @property
    def tempo(self) -> float:
        """Mediana dos tempos das repetições, em segundos."""
        return statistics.median(self.tempos)

    @property
    def variacao_tempo(self) -> float:
        """(máximo - mínimo) / mediana entre as repetições; 0 se a mediana for 0."""
        mediana = self.tempo
        return (max(self.tempos) - min(self.tempos)) / mediana if mediana > 0 else 0.0


def ler_resultados(caminho: Path) -> list[Execucao]:
    """Lê um CSV bruto; recusa cabeçalho inesperado e status desconhecido."""
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        campos = tuple(leitor.fieldnames or ())
        colunas_tempo = campos[len(COLUNAS_BASE) :]
        esperado_tempos = tuple(f"tempo_{i}" for i in range(1, len(colunas_tempo) + 1))
        if (
            campos[: len(COLUNAS_BASE)] != COLUNAS_BASE
            or not colunas_tempo
            or colunas_tempo != esperado_tempos
        ):
            raise ValueError(f"Cabeçalho inesperado em {caminho}.")
        execucoes = []
        for linha in leitor:
            if linha["status"] not in STATUS_VALIDOS:
                raise ValueError(f"Status desconhecido: {linha['status']!r}.")
            execucoes.append(
                Execucao(
                    id_instancia=int(linha["id_instancia"]),
                    grupo=linha["grupo"],
                    profundidade=int(linha["profundidade_otima"]),
                    algoritmo=linha["algoritmo"],
                    status=linha["status"],
                    motivo=linha["motivo_interrupcao"],
                    custo=int(linha["custo"]) if linha["custo"] != "" else None,
                    expandidos=int(linha["nos_expandidos"]),
                    gerados=int(linha["nos_gerados"]),
                    fronteira=int(linha["fronteira_maxima"]),
                    tempos=tuple(float(linha[c]) for c in colunas_tempo),
                )
            )
    return execucoes


def _media(valores: list[float]) -> float:
    return statistics.fmean(valores)


def _desvio(valores: list[float]) -> float:
    return statistics.stdev(valores) if len(valores) > 1 else 0.0


def _ordem_algoritmos(execucoes: list[Execucao]) -> dict[str, int]:
    ordem: dict[str, int] = {}
    for e in execucoes:
        ordem.setdefault(e.algoritmo, len(ordem))
    return ordem


def agregar_por_profundidade(
    execucoes: list[Execucao], grupo: str = "principal"
) -> list[dict]:
    """
    Médias por (profundidade, algoritmo) do grupo informado.
    Só execuções concluídas entram nas médias; as interrompidas são contadas.
    """
    ordem = _ordem_algoritmos(execucoes)
    celulas: dict[tuple[int, str], list[Execucao]] = {}
    for e in execucoes:
        if e.grupo == grupo:
            celulas.setdefault((e.profundidade, e.algoritmo), []).append(e)

    linhas = []
    for profundidade, algoritmo in sorted(celulas, key=lambda c: (c[0], ordem[c[1]])):
        itens = celulas[(profundidade, algoritmo)]
        concluidas = [e for e in itens if e.concluida]
        linha: dict = {
            "algoritmo": algoritmo,
            "profundidade": profundidade,
            "n_concluidas": len(concluidas),
            "n_interrompidas": sum(1 for e in itens if e.status == "interrompida"),
        }
        metricas = (
            "expandidos_media",
            "expandidos_desvio",
            "gerados_media",
            "fronteira_media",
            "custo_medio",
            "tempo_media_s",
            "tempo_desvio_s",
            "variacao_tempo_media",
            "tempo_por_no_us",
        )
        if concluidas:
            expandidos = [e.expandidos for e in concluidas]
            tempos = [e.tempo for e in concluidas]
            linha.update(
                expandidos_media=_media(expandidos),
                expandidos_desvio=_desvio(expandidos),
                gerados_media=_media([e.gerados for e in concluidas]),
                fronteira_media=_media([e.fronteira for e in concluidas]),
                custo_medio=_media([e.custo for e in concluidas]),
                tempo_media_s=_media(tempos),
                tempo_desvio_s=_desvio(tempos),
                variacao_tempo_media=_media([e.variacao_tempo for e in concluidas]),
                tempo_por_no_us=sum(tempos) / sum(expandidos) * 1e6,
            )
        else:
            linha.update({m: None for m in metricas})
        linhas.append(linha)
    return linhas


def _razoes(numeradores: list[int], denominadores: list[int]) -> float | None:
    """Média das razões instância a instância (ignora denominador zero)."""
    razoes = [n / d for n, d in zip(numeradores, denominadores) if d > 0]
    return _media(razoes) if razoes else None


def comparar_pareado(execucoes: list[Execucao], grupo: str = "principal") -> list[dict]:
    """
    Por profundidade, compara nós expandidos instância a instância.
    Só entram instâncias concluídas pelos três algoritmos.
    """
    por_instancia: dict[tuple[int, int], dict[str, Execucao]] = {}
    for e in execucoes:
        if e.grupo == grupo and e.concluida:
            por_instancia.setdefault((e.profundidade, e.id_instancia), {})[
                e.algoritmo
            ] = e

    por_profundidade: dict[int, list[dict[str, Execucao]]] = {}
    for (profundidade, _), algoritmos in sorted(por_instancia.items()):
        if all(nome in algoritmos for nome in (BFS, H1, H2)):
            por_profundidade.setdefault(profundidade, []).append(algoritmos)

    linhas = []
    for profundidade, grupos in sorted(por_profundidade.items()):
        bfs = [g[BFS].expandidos for g in grupos]
        h1 = [g[H1].expandidos for g in grupos]
        h2 = [g[H2].expandidos for g in grupos]
        linhas.append(
            {
                "profundidade": profundidade,
                "n_instancias": len(grupos),
                "h2_expande_mais_que_h1": sum(b > a for a, b in zip(h1, h2)),
                "h2_igual_h1": sum(b == a for a, b in zip(h1, h2)),
                "h2_expande_menos_que_h1": sum(b < a for a, b in zip(h1, h2)),
                "razao_bfs_h1": _razoes(bfs, h1),
                "razao_bfs_h2": _razoes(bfs, h2),
                "razao_h1_h2": _razoes(h1, h2),
            }
        )
    return linhas


def tabela_extremos(execucoes: list[Execucao]) -> list[dict]:
    """Execuções do grupo `extremo`, uma linha por instância e algoritmo."""
    ordem = _ordem_algoritmos(execucoes)
    extremos = [e for e in execucoes if e.grupo == "extremo"]
    extremos.sort(key=lambda e: (e.id_instancia, ordem[e.algoritmo]))
    return [
        {
            "id_instancia": e.id_instancia,
            "profundidade": e.profundidade,
            "algoritmo": e.algoritmo,
            "status": e.status,
            "custo": e.custo,
            "expandidos": e.expandidos,
            "gerados": e.gerados,
            "fronteira": e.fronteira,
            "tempo_s": e.tempo,
        }
        for e in extremos
    ]


def contar_status(execucoes: list[Execucao]) -> list[dict]:
    """Concluídas e interrompidas por (profundidade, algoritmo), todos os grupos."""
    ordem = _ordem_algoritmos(execucoes)
    celulas: dict[tuple[int, str], list[Execucao]] = {}
    for e in execucoes:
        celulas.setdefault((e.profundidade, e.algoritmo), []).append(e)
    linhas = []
    for profundidade, algoritmo in sorted(celulas, key=lambda c: (c[0], ordem[c[1]])):
        itens = celulas[(profundidade, algoritmo)]
        interrompidas = sum(1 for e in itens if e.status == "interrompida")
        linhas.append(
            {
                "profundidade": profundidade,
                "algoritmo": algoritmo,
                "n_total": len(itens),
                "n_concluidas": sum(1 for e in itens if e.concluida),
                "n_interrompidas": interrompidas,
                "pct_interrompidas": 100 * interrompidas / len(itens),
            }
        )
    return linhas


def listar_incompletas(execucoes: list[Execucao]) -> list[dict]:
    """Execuções que não terminaram com solução (interrompidas ou sem solução)."""
    return [
        {
            "id_instancia": e.id_instancia,
            "grupo": e.grupo,
            "profundidade": e.profundidade,
            "algoritmo": e.algoritmo,
            "status": e.status,
            "motivo_interrupcao": e.motivo,
        }
        for e in execucoes
        if not e.concluida
    ]


def relatorio_integridade(execucoes: list[Execucao]) -> list[str]:
    """Resumo textual: totais por algoritmo e status, e instâncias por grupo."""
    linhas = [f"{len(execucoes)} execuções no total."]
    contagem: dict[tuple[str, str], int] = {}
    for e in execucoes:
        contagem[(e.algoritmo, e.status)] = contagem.get((e.algoritmo, e.status), 0) + 1
    for (algoritmo, status), quantidade in sorted(contagem.items()):
        linhas.append(f"{algoritmo}: {quantidade} {status}")
    for grupo in sorted({e.grupo for e in execucoes}):
        ids = {e.id_instancia for e in execucoes if e.grupo == grupo}
        linhas.append(f"Grupo {grupo}: {len(ids)} instâncias")
    return linhas


Coluna = tuple[str, str, str]  # (chave, título, formato)


def para_markdown(linhas: list[dict], colunas: list[Coluna]) -> str:
    """Tabela Markdown (números no padrão brasileiro); ausentes (None) aparecem como '-'."""

    def celula(valor, formato):
        if valor is None or valor == "":
            return "-"
        texto = format(valor, formato)
        if isinstance(valor, (int, float)):  # separadores no padrão brasileiro
            texto = texto.translate(str.maketrans(",.", ".,"))
        return texto

    cabecalho = "| " + " | ".join(titulo for _, titulo, _ in colunas) + " |"
    separador = "|" + "|".join("---" for _ in colunas) + "|"
    corpo = [
        "| "
        + " | ".join(celula(l[chave], formato) for chave, _, formato in colunas)
        + " |"
        for l in linhas
    ]
    return "\n".join([cabecalho, separador, *corpo])


def gravar_csv(linhas: list[dict], colunas: list[str], caminho: Path) -> None:
    """Grava uma lista de dicionários em CSV (UTF-8, quebra de linha '\\n')."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas)


COLUNAS_RESUMO: list[Coluna] = [
    ("profundidade", "Prof.", "d"),
    ("algoritmo", "Algoritmo", "s"),
    ("n_concluidas", "Concl.", "d"),
    ("n_interrompidas", "Interr.", "d"),
    ("expandidos_media", "Expandidos (média)", ",.1f"),
    ("expandidos_desvio", "Desvio", ",.1f"),
    ("gerados_media", "Gerados (média)", ",.1f"),
    ("fronteira_media", "Fronteira máx. (média)", ",.1f"),
    ("tempo_media_s", "Tempo (s, média)", ".4f"),
    ("tempo_desvio_s", "Desvio (s)", ".4f"),
    ("variacao_tempo_media", "Variação entre repetições", ".2f"),
    ("tempo_por_no_us", "µs por nó expandido", ".2f"),
    ("custo_medio", "Custo (média)", ".2f"),
]
COLUNAS_PAREADO: list[Coluna] = [
    ("profundidade", "Prof.", "d"),
    ("n_instancias", "Instâncias", "d"),
    ("h2_expande_mais_que_h1", "h2 > h1", "d"),
    ("h2_igual_h1", "h2 = h1", "d"),
    ("h2_expande_menos_que_h1", "h2 < h1", "d"),
    ("razao_bfs_h1", "BFS / h1", ".2f"),
    ("razao_bfs_h2", "BFS / h2", ".2f"),
    ("razao_h1_h2", "h1 / h2", ".2f"),
]
COLUNAS_EXTREMOS: list[Coluna] = [
    ("id_instancia", "Instância", "d"),
    ("profundidade", "Prof.", "d"),
    ("algoritmo", "Algoritmo", "s"),
    ("status", "Status", "s"),
    ("custo", "Custo", "d"),
    ("expandidos", "Expandidos", ",d"),
    ("gerados", "Gerados", ",d"),
    ("fronteira", "Fronteira máx.", ",d"),
    ("tempo_s", "Tempo (s)", ".4f"),
]
COLUNAS_CONTAGEM: list[Coluna] = [
    ("profundidade", "Prof.", "d"),
    ("algoritmo", "Algoritmo", "s"),
    ("n_total", "Total", "d"),
    ("n_concluidas", "Concl.", "d"),
    ("n_interrompidas", "Interr.", "d"),
    ("pct_interrompidas", "% interr.", ".0f"),
]


def _pyplot():
    """Importa o matplotlib só quando um gráfico é gerado (backend sem janela)."""
    # pylint: disable=import-outside-toplevel
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def grafico_linhas(
    agregados: list[dict],
    chave: str,
    titulo: str,
    rotulo_y: str,
    caminho: Path,
    log_y: bool = False,
) -> None:
    """Uma linha por algoritmo: métrica média em função da profundidade."""
    plt = _pyplot()
    figura, eixo = plt.subplots(figsize=(7, 4.5))
    for algoritmo in dict.fromkeys(l["algoritmo"] for l in agregados):
        pontos = [
            (l["profundidade"], l[chave])
            for l in agregados
            if l["algoritmo"] == algoritmo and l[chave] is not None
        ]
        if pontos:
            eixo.plot(*zip(*pontos), marker="o", label=algoritmo)
    eixo.set_title(titulo)
    eixo.set_xlabel("Profundidade ótima (movimentos)")
    eixo.set_ylabel(rotulo_y)
    if log_y:
        eixo.set_yscale("log")
    eixo.grid(True, alpha=0.3)
    eixo.legend()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    figura.tight_layout()
    figura.savefig(caminho, dpi=150)
    plt.close(figura)


def grafico_tempo_vs_nos(execucoes: list[Execucao], caminho: Path) -> None:
    """Dispersão (log-log) do tempo contra os nós expandidos, por execução concluída."""
    plt = _pyplot()
    figura, eixo = plt.subplots(figsize=(7, 4.5))
    for algoritmo in _ordem_algoritmos(execucoes):
        pontos = [
            (e.expandidos, e.tempo)
            for e in execucoes
            if e.algoritmo == algoritmo
            and e.concluida
            and e.expandidos > 0
            and e.tempo > 0
        ]
        if pontos:
            eixo.scatter(*zip(*pontos), s=14, alpha=0.6, label=algoritmo)
    eixo.set_xscale("log")
    eixo.set_yscale("log")
    eixo.set_title("Tempo de execução x nós expandidos")
    eixo.set_xlabel("Nós expandidos")
    eixo.set_ylabel("Tempo (s, mediana das repetições)")
    eixo.grid(True, alpha=0.3)
    eixo.legend()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    figura.tight_layout()
    figura.savefig(caminho, dpi=150)
    plt.close(figura)


def grafico_limite(contagens: list[dict], titulo: str, caminho: Path) -> None:
    """Barras empilhadas de concluídas e interrompidas, um painel por algoritmo."""
    plt = _pyplot()
    algoritmos = list(dict.fromkeys(l["algoritmo"] for l in contagens))
    figura, eixos = plt.subplots(
        1,
        len(algoritmos),
        figsize=(4.5 * len(algoritmos), 4),
        sharey=True,
        squeeze=False,
    )
    for eixo, algoritmo in zip(eixos[0], algoritmos):
        linhas = [l for l in contagens if l["algoritmo"] == algoritmo]
        rotulos = [str(l["profundidade"]) for l in linhas]
        eixo.bar(rotulos, [l["n_concluidas"] for l in linhas], label="Concluídas")
        eixo.bar(
            rotulos,
            [l["n_interrompidas"] for l in linhas],
            bottom=[l["n_concluidas"] for l in linhas],
            label="Interrompidas",
        )
        eixo.set_title(algoritmo)
        eixo.set_xlabel("Profundidade ótima")
    eixos[0][0].set_ylabel("Execuções")
    eixos[0][-1].legend()
    figura.suptitle(titulo)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    figura.tight_layout()
    figura.savefig(caminho, dpi=150)
    plt.close(figura)


def _ler_condicoes(caminho_csv: Path) -> dict | None:
    caminho = caminho_csv.with_name(caminho_csv.stem + "_condicoes.json")
    if not caminho.exists():
        return None
    return json.loads(caminho.read_text(encoding="utf-8"))


def _texto_condicoes(condicoes: dict | None) -> str:
    if condicoes is None:
        return "_Arquivo de condições não encontrado._"
    return "\n".join(f"- **{chave}:** {valor}" for chave, valor in condicoes.items())


def main(argv: list[str] | None = None) -> None:
    """Lê os CSV brutos e gera tabelas (CSV e Markdown) e gráficos."""
    parser = argparse.ArgumentParser(description="Análise do experimento BFS vs. A*.")
    parser.add_argument(
        "--brutos", type=Path, default=Path("resultados/resultados_brutos.csv")
    )
    parser.add_argument(
        "--limite", type=Path, default=Path("resultados/resultados_limite_10000.csv")
    )
    parser.add_argument("--saida", type=Path, default=Path("resultados"))
    args = parser.parse_args(argv)

    execucoes = ler_resultados(args.brutos)
    resumo = agregar_por_profundidade(execucoes)
    pareado = comparar_pareado(execucoes)
    extremos = tabela_extremos(execucoes)
    incompletas = listar_incompletas(execucoes)
    integridade = relatorio_integridade(execucoes)

    gravar_csv(resumo, [c[0] for c in COLUNAS_RESUMO], args.saida / "tabela_resumo.csv")
    gravar_csv(
        pareado, [c[0] for c in COLUNAS_PAREADO], args.saida / "comparacao_pareada.csv"
    )
    gravar_csv(extremos, [c[0] for c in COLUNAS_EXTREMOS], args.saida / "extremos.csv")
    gravar_csv(
        incompletas,
        [
            "id_instancia",
            "grupo",
            "profundidade",
            "algoritmo",
            "status",
            "motivo_interrupcao",
        ],
        args.saida / "incompletas.csv",
    )

    secoes = [
        "# Tabelas do experimento\n",
        "## Condições da execução principal\n\n"
        + _texto_condicoes(_ler_condicoes(args.brutos)),
        "## Integridade\n\n" + "\n".join(f"- {linha}" for linha in integridade),
        "## Médias por profundidade (grupo principal; somente execuções concluídas)\n\n"
        + para_markdown(resumo, COLUNAS_RESUMO),
        "## Comparação pareada de nós expandidos (grupo principal)\n\n"
        + para_markdown(pareado, COLUNAS_PAREADO),
        "## Instâncias extremas\n\n" + para_markdown(extremos, COLUNAS_EXTREMOS),
    ]

    graficos = args.saida / "graficos"
    grafico_linhas(
        resumo,
        "expandidos_media",
        "Nós expandidos (média) por profundidade",
        "Nós expandidos",
        graficos / "nos_expandidos.png",
        log_y=True,
    )
    grafico_linhas(
        resumo,
        "tempo_media_s",
        "Tempo de execução (média) por profundidade",
        "Tempo (s)",
        graficos / "tempo.png",
    )
    grafico_linhas(
        resumo,
        "fronteira_media",
        "Tamanho máximo da fronteira (média)",
        "Nós na fronteira",
        graficos / "fronteira.png",
        log_y=True,
    )
    grafico_tempo_vs_nos(execucoes, graficos / "tempo_vs_nos.png")

    if args.limite.exists():
        exec_limite = ler_resultados(args.limite)
        contagens = contar_status(exec_limite)
        gravar_csv(
            contagens,
            [c[0] for c in COLUNAS_CONTAGEM],
            args.saida / "limite_contagens.csv",
        )
        grafico_limite(
            contagens,
            "Execuções com limite reduzido de nós",
            graficos / "limite_reduzido.png",
        )
        secoes.append(
            "## Rodada com limite reduzido (somente contagens; sem médias)\n\n"
            + _texto_condicoes(_ler_condicoes(args.limite))
            + "\n\n"
            + para_markdown(contagens, COLUNAS_CONTAGEM)
        )
    else:
        print(
            f"Arquivo do limite reduzido não encontrado: {args.limite} (etapa ignorada)."
        )

    (args.saida / "tabelas.md").write_text("\n\n".join(secoes) + "\n", encoding="utf-8")

    print("\n".join(integridade))
    print(f"{len(incompletas)} execução(ões) incompleta(s) no arquivo principal.")
    print(f"Tabelas e gráficos gravados em {args.saida}.")


if __name__ == "__main__":
    main()
