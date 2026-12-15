"""
Interface de terminal.
"""

from collections.abc import Callable

from src.busca import AEstrela, AlgoritmoBusca, BuscaLargura
from src.comparador import Comparador
from src.estado import Estado
from src.heuristicas import DistanciaManhattan, PecasForaDoLugar
from src.resultado import Resultado, StatusBusca


class InterfaceTerminal:
    """Interação com o usuário via terminal (entrada e saída injetáveis para testes)."""

    def __init__(
        self,
        algoritmos: list[AlgoritmoBusca] | None = None,
        entrada: Callable[[str], str] | None = None,
        saida: Callable[[str], None] = print,
    ) -> None:
        self._algoritmos = (
            list(algoritmos)
            if algoritmos
            else [
                BuscaLargura(),
                AEstrela(PecasForaDoLugar()),
                AEstrela(DistanciaManhattan()),
            ]
        )
        self._entrada = entrada if entrada is not None else input
        self._saida = saida

    def ler_estado(self) -> Estado | None:
        """
        Lê o estado inicial (9 dígitos, 0 = vazio) ou gera um aleatório com 'a'.
        Retorna None se o usuário digitar 's' (sair).
        Entradas inválidas e estados insolúveis são recusados antes da busca.
        """
        while True:
            texto = self._entrada(
                " \n Para sair digite 's'. \n Estado inicial "
                + "(9 dígitos, 0 = vazio; ex: 123456708) ou 'a' para aleatório: "
            ).strip()
            if texto.lower() == "a":
                estado = Estado.gerar_estado_aleatorio()
                self._saida(f"Estado gerado:\n{estado}")
                return estado
            if texto.lower() == "s":
                return None
            try:
                estado = Estado.de_string(texto)
            except ValueError as erro:
                self._saida(f"Erro: {erro}")
                continue
            if not estado.eh_solucionavel():
                self._saida(
                    "Este estado é insolúvel (número ímpar de inversões). Informe outro."
                )
                continue
            return estado

    def escolher_algoritmo(self) -> AlgoritmoBusca | None:
        """Menu de algoritmos. Retorna o escolhido, ou None para comparar todos."""
        self._saida("Algoritmos:")
        for numero, algoritmo in enumerate(self._algoritmos, start=1):
            self._saida(f"  {numero}) {algoritmo.nome()}")
        opcao_todos = len(self._algoritmos) + 1
        self._saida(f"  {opcao_todos}) Comparar todos")

        while True:
            texto = self._entrada("Escolha uma opção: ").strip()
            if texto.isdigit() and 1 <= int(texto) <= opcao_todos:
                numero = int(texto)
                return None if numero == opcao_todos else self._algoritmos[numero - 1]
            self._saida(f"Opção inválida. Digite um número de 1 a {opcao_todos}.")

    def exibir_solucao(self, inicial: Estado, resultado: Resultado) -> None:
        """Mostra o caminho encontrado, o tabuleiro passo a passo e as métricas."""
        if resultado.status is StatusBusca.INTERROMPIDA:
            self._saida("Busca interrompida: limite de execução atingido.")
        elif not resultado.encontrou_solucao:
            self._saida("Sem solução encontrada.")
        elif not resultado.acoes:
            self._saida("O estado inicial já é o objetivo (0 movimentos).")
        else:
            self._saida(
                f"Solução com {resultado.tamanho_caminho()} movimentos: "
                + ", ".join(resultado.acoes)
            )
            estado = inicial
            self._saida(f"\nEstado inicial:\n{estado}")
            for passo, acao in enumerate(resultado.acoes, start=1):
                estado = dict(estado.sucessores())[acao]
                self._saida(f"\nPasso {passo} ({acao}):\n{estado}")
        self._saida(f"\n{resultado.resumo()}")

    def exibir_comparativo(self, resultados: list[Resultado]) -> None:
        """Mostra uma tabela comparando as métricas dos algoritmos."""
        cabecalho = [
            "Algoritmo",
            "Movimentos",
            "Expandidos",
            "Gerados",
            "Fronteira máx.",
            "Tempo (s)",
            "Status",
        ]
        linhas = [
            [
                r.algoritmo,
                str(r.tamanho_caminho()) if r.encontrou_solucao else "-",
                str(r.nos_expandidos),
                str(r.nos_gerados),
                str(r.fronteira_maxima),
                f"{r.tempo_execucao:.4f}",
                r.status.value,
            ]
            for r in resultados
        ]
        larguras = [
            max(len(linha[i]) for linha in [cabecalho] + linhas)
            for i in range(len(cabecalho))
        ]

        def formatar(linha):
            return " | ".join(c.ljust(w) for c, w in zip(linha, larguras))

        self._saida(formatar(cabecalho))
        self._saida("-+-".join("-" * w for w in larguras))
        for linha in linhas:
            self._saida(formatar(linha))

    def executar(self) -> None:
        """Fluxo completo: lê o estado, escolhe o algoritmo e exibe o resultado."""
        while True:
            estado = self.ler_estado()

            if estado is None:
                return

            algoritmo = self.escolher_algoritmo()
            self._saida("Resolvendo...")
            if algoritmo is None:
                self.exibir_comparativo(Comparador(self._algoritmos).comparar(estado))
            else:
                self.exibir_solucao(estado, algoritmo.resolver(estado))
