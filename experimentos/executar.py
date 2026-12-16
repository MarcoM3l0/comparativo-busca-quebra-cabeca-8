"""
Executa o experimento comparativo (BFS, A* com h1 e A* com h2) sobre as
instâncias do CSV e grava os dados brutos.

Uso (na raiz do projeto):
    python -m experimentos.executar [--instancias resultados/instancias.csv]
        [--saida resultados/resultados_brutos.csv] [--limite-nos 200000]
        [--repeticoes 3] [--por-celula N]

Saídas: o CSV bruto (uma linha por instância e algoritmo) e, ao lado dele, um
JSON `<saida>_condicoes.json` com as condições da execução.
"""

import argparse
import csv
import hashlib
import json
import platform
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

from experimentos.gerar_instancias import CABECALHO as CABECALHO_INSTANCIAS
from src.busca import AEstrela, AlgoritmoBusca, BuscaLargura
from src.comparador import Comparador
from src.estado import Estado
from src.heuristicas import DistanciaManhattan, PecasForaDoLugar
from src.instancias import Instancia
from src.resultado import Resultado, StatusBusca

LIMITE_NOS_PADRAO = 200_000
REPETICOES_PADRAO = 3
COLUNAS_BASE = (
    "id_instancia",
    "grupo",
    "profundidade_otima",
    "estado",
    "algoritmo",
    "status",
    "motivo_interrupcao",
    "custo",
    "custo_igual_rotulo",
    "nos_expandidos",
    "nos_gerados",
    "fronteira_maxima",
)

RegistroInstancia = tuple[int, str, Instancia]  # (id, grupo, instância)


def colunas(repeticoes: int) -> tuple[str, ...]:
    """Colunas do CSV bruto: as métricas e um tempo por repetição."""
    return COLUNAS_BASE + tuple(f"tempo_{i}" for i in range(1, repeticoes + 1))


def ler_instancias(caminho: Path) -> list[RegistroInstancia]:
    """Lê o CSV de instâncias; recusa cabeçalho incorreto e estados insolúveis."""
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        if tuple(leitor.fieldnames or ()) != CABECALHO_INSTANCIAS:
            raise ValueError(f"Cabeçalho inesperado em {caminho}: esperado {CABECALHO_INSTANCIAS}.")
        registros = []
        for linha in leitor:
            estado = Estado.de_string(linha["estado"])
            if not estado.eh_solucionavel():
                raise ValueError(f"Instância {linha['id']} é insolúvel: {linha['estado']}.")
            instancia = Instancia(estado, int(linha["profundidade_otima"]))
            registros.append((int(linha["id"]), linha["grupo"], instancia))
    return registros


def selecionar_por_celula(
    registros: list[RegistroInstancia], quantidade: int
) -> list[RegistroInstancia]:
    """Mantém as `quantidade` primeiras instâncias de cada (grupo, profundidade)."""
    contagem: Counter = Counter()
    selecionados = []
    for registro in registros:
        celula = (registro[1], registro[2].profundidade_otima)
        if contagem[celula] < quantidade:
            contagem[celula] += 1
            selecionados.append(registro)
    return selecionados


def criar_algoritmos(limite_nos: int | None) -> list[AlgoritmoBusca]:
    """BFS, A* com h1 e A* com h2, todos com o mesmo limite de nós."""
    return [
        BuscaLargura(limite_nos=limite_nos),
        AEstrela(PecasForaDoLugar(), limite_nos=limite_nos),
        AEstrela(DistanciaManhattan(), limite_nos=limite_nos),
    ]


def _assinatura(resultado: Resultado) -> tuple:
    """Tudo o que é determinístico em um Resultado (o tempo fica de fora)."""
    return (
        resultado.status,
        resultado.motivo_interrupcao,
        tuple(resultado.acoes),
        resultado.nos_expandidos,
        resultado.nos_gerados,
        resultado.fronteira_maxima,
    )


def executar_instancia(
    comparador: Comparador,
    registro: RegistroInstancia,
    repeticoes: int,
) -> list[dict]:
    """
    Resolve a instância com todos os algoritmos, `repeticoes` vezes.
    As métricas devem ser idênticas entre as repetições (senão, RuntimeError);
    só o tempo varia e é registrado em uma coluna por repetição.
    """
    numero, grupo, instancia = registro
    rodadas = [comparador.comparar(instancia.estado) for _ in range(repeticoes)]
    linhas = []
    for posicao in range(len(comparador.algoritmos)):
        resultados = [rodada[posicao] for rodada in rodadas]
        base = resultados[0]
        if any(_assinatura(r) != _assinatura(base) for r in resultados[1:]):
            raise RuntimeError(
                f"Métricas não determinísticas: {base.algoritmo}, instância {numero}."
            )
        concluida = base.status is StatusBusca.CONCLUIDA
        custo = base.tamanho_caminho() if concluida else ""
        linha = {
            "id_instancia": numero,
            "grupo": grupo,
            "profundidade_otima": instancia.profundidade_otima,
            "estado": instancia.texto,
            "algoritmo": base.algoritmo,
            "status": base.status.value,
            "motivo_interrupcao": base.motivo_interrupcao or "",
            "custo": custo,
            "custo_igual_rotulo": (custo == instancia.profundidade_otima) if concluida else "",
            "nos_expandidos": base.nos_expandidos,
            "nos_gerados": base.nos_gerados,
            "fronteira_maxima": base.fronteira_maxima,
        }
        for i, resultado in enumerate(resultados, start=1):
            linha[f"tempo_{i}"] = f"{resultado.tempo_execucao:.6f}"
        linhas.append(linha)
    return linhas


def gravar_resultados(linhas: list[dict], caminho: Path, repeticoes: int) -> None:
    """Grava o CSV bruto (UTF-8, quebra de linha '\\n')."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(
            arquivo, fieldnames=colunas(repeticoes), lineterminator="\n"
        )
        escritor.writeheader()
        escritor.writerows(linhas)


def _git(*argumentos: str) -> str | None:
    """Saída de um comando git, ou None se o git não estiver disponível."""
    try:
        saida = subprocess.run(
            ["git", *argumentos], capture_output=True, text=True, check=True, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return saida.stdout.strip()


def coletar_condicoes(
    caminho_instancias: Path, limite_nos: int | None, repeticoes: int, por_celula: int | None
) -> dict:
    """Condições da execução, para rastrear com que código e instâncias foi obtida."""
    alteracoes = _git("status", "--porcelain")
    return {
        "data_hora": datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "sistema": platform.platform(),
        "processador": platform.processor(),
        "limite_nos": limite_nos,
        "repeticoes": repeticoes,
        "por_celula": por_celula,
        "instancias_arquivo": str(caminho_instancias),
        "instancias_sha256": hashlib.sha256(caminho_instancias.read_bytes()).hexdigest(),
        "commit": _git("rev-parse", "--short", "HEAD"),
        "arvore_limpa": None if alteracoes is None else alteracoes == "",
    }


def resumir(linhas: list[dict]) -> dict:
    """Contagem de execuções por algoritmo e status, e de custos divergentes do rótulo."""
    por_status: Counter = Counter((linha["algoritmo"], linha["status"]) for linha in linhas)
    divergentes = sum(1 for linha in linhas if linha["custo_igual_rotulo"] is False)
    return {"por_status": dict(por_status), "divergentes": divergentes}


def main(argv: list[str] | None = None) -> None:
    """Executa o experimento e grava o CSV bruto e o JSON de condições."""
    parser = argparse.ArgumentParser(description="Experimento comparativo BFS vs. A*.")
    parser.add_argument("--instancias", type=Path, default=Path("resultados/instancias.csv"))
    parser.add_argument("--saida", type=Path, default=Path("resultados/resultados_brutos.csv"))
    parser.add_argument("--limite-nos", type=int, default=LIMITE_NOS_PADRAO)
    parser.add_argument("--repeticoes", type=int, default=REPETICOES_PADRAO)
    parser.add_argument("--por-celula", type=int, default=None)
    args = parser.parse_args(argv)
    if args.repeticoes < 1:
        parser.error("--repeticoes deve ser >= 1.")
    if args.por_celula is not None and args.por_celula < 1:
        parser.error("--por-celula deve ser >= 1.")

    registros = ler_instancias(args.instancias)
    if args.por_celula is not None:
        registros = selecionar_por_celula(registros, args.por_celula)
    comparador = Comparador(criar_algoritmos(args.limite_nos))

    linhas: list[dict] = []
    for indice, registro in enumerate(registros, start=1):
        linhas.extend(executar_instancia(comparador, registro, args.repeticoes))
        print(f"[{indice}/{len(registros)}] instância {registro[0]} "
              f"({registro[1]}, profundidade {registro[2].profundidade_otima})")

    gravar_resultados(linhas, args.saida, args.repeticoes)
    caminho_condicoes = args.saida.with_name(args.saida.stem + "_condicoes.json")
    condicoes = coletar_condicoes(
        args.instancias, args.limite_nos, args.repeticoes, args.por_celula
    )
    caminho_condicoes.write_text(
        json.dumps(condicoes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    resumo = resumir(linhas)
    print(f"\n{len(linhas)} linhas gravadas em {args.saida} (condições: {caminho_condicoes}).")
    for (algoritmo, status), quantidade in sorted(resumo["por_status"].items()):
        print(f"  {algoritmo:<26} {status:<13} {quantidade}")
    if resumo["divergentes"]:
        print(f"ATENÇÃO: {resumo['divergentes']} custo(s) diferente(s) do rótulo.")
    else:
        print("Custos de todas as execuções concluídas iguais ao rótulo.")


if __name__ == "__main__":
    main()
