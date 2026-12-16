"""
Módulo de estado do jogo de quebra-cabeça 8.
"""

import random
from collections.abc import Iterable


class Estado:
    """Configuração do tabuleiro do jogo de quebra-cabeça 8 3x3."""

    OBJETIVO_JOGO = (1, 2, 3, 4, 5, 6, 7, 8, 0)
    TAMANHO_TABULEIRO = 9
    LADO_TABULEIRO = 3

    MOVIMENTACAOES = {
        "cima": (-1, 0),
        "baixo": (1, 0),
        "esquerda": (0, -1),
        "direita": (0, 1),
    }

    def __init__(self, tabuleiro: Iterable[int]) -> None:
        """Inicializa o estado do tabuleiro"""
        tabuleiro = tuple(tabuleiro)

        if len(tabuleiro) != self.TAMANHO_TABULEIRO:
            raise ValueError(f"Tabuleiro deve ter {self.TAMANHO_TABULEIRO} posições.")
        if sorted(tabuleiro) != list(range(self.TAMANHO_TABULEIRO)):
            raise ValueError(
                f"Tabuleiro deve conter os números de 0 a {self.TAMANHO_TABULEIRO - 1}."
            )
        self._tabuleiro = tabuleiro

    @property
    def tabuleiro(self) -> tuple[int, ...]:
        """Retorna o tabuleiro atual como uma tupla."""
        return self._tabuleiro

    def posicao_vazia(self) -> int:
        """Retorna a posição do espaço vazio (representado por 0) no tabuleiro."""
        return self._tabuleiro.index(0)

    def eh_objetivo(self) -> bool:
        """Verifica se o estado atual é o objetivo do jogo."""
        return self._tabuleiro == self.OBJETIVO_JOGO

    def sucessores(self) -> list[tuple[str, "Estado"]]:
        """
        Gera todas as configurações possíveis a partir do estado atual, movendo o espaço vazio.
        """
        pos_vazio = self.posicao_vazia()
        linha_vazio, coluna_vazio = divmod(pos_vazio, self.LADO_TABULEIRO)
        resultado = []

        for acao, (d_linha, d_coluna) in self.MOVIMENTACAOES.items():
            nova_linha = linha_vazio + d_linha
            nova_coluna = coluna_vazio + d_coluna

            if not (
                0 <= nova_linha < self.LADO_TABULEIRO
                and 0 <= nova_coluna < self.LADO_TABULEIRO
            ):
                continue

            destino = nova_linha * self.LADO_TABULEIRO + nova_coluna
            novo_tabuleiro = list(self._tabuleiro)
            novo_tabuleiro[pos_vazio], novo_tabuleiro[destino] = (
                novo_tabuleiro[destino],
                novo_tabuleiro[pos_vazio],
            )

            resultado.append((acao, Estado(novo_tabuleiro)))

        return resultado

    @staticmethod
    def de_string(texto: str) -> "Estado":
        """Cria um Estado a partir de um texto como '123456780'."""
        if not isinstance(texto, str):
            raise ValueError(
                "Entrada inválida: o estado deve ser informado como texto."
            )

        digitos = "".join(texto.split())

        if not digitos.isascii() or not digitos.isdigit():
            raise ValueError("Entrada inválida: use apenas dígitos de 0 a 8.")

        return Estado(int(d) for d in digitos)

    def eh_solucionavel(self) -> bool:
        """
        Verifica se o estado atual é solucionável.
        Um estado é solucionável se o número de inversões for par.
        """
        pecas = [p for p in self._tabuleiro if p != 0]
        inversoes = sum(
            1
            for i in range(len(pecas))
            for j in range(i + 1, len(pecas))
            if pecas[i] > pecas[j]
        )

        return inversoes % 2 == 0

    @staticmethod
    def gerar_estado_aleatorio(semente: int | None = None) -> "Estado":
        """Gera um estado aleatório solucionável do jogo de quebra-cabeça 8."""
        gerador = random.Random(semente)
        valores = list(range(Estado.TAMANHO_TABULEIRO))
        while True:
            gerador.shuffle(valores)
            estado = Estado(valores)
            if estado.eh_solucionavel():
                return estado

    def __eq__(self, outro: object) -> bool:
        if not isinstance(outro, Estado):
            return NotImplemented
        return self._tabuleiro == outro._tabuleiro

    def __hash__(self) -> int:
        return hash(self._tabuleiro)

    def __str__(self) -> str:
        linhas = []
        lado = self.LADO_TABULEIRO
        for i in range(0, self.TAMANHO_TABULEIRO, lado):
            linha = self._tabuleiro[i : i + lado]
            linhas.append(" ".join("_" if j == 0 else str(j) for j in linha))
        return "\n".join(linhas)
