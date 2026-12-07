"""
Module de estado do jogo de quebra-cabeça 8.
"""

class Estado:
    """Configuração do tabuleiro do jogo de quebra-cabeça 8 3x3."""

    OBJETIVO_JOGO = (1, 2, 3, 4, 5, 6, 7, 8, 0)
    TAMANHO_TABULEIRO = 9

    def __init__(self, tabuleiro):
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
    def tabuleiro(self):
        """Retorna o tabuleiro atual como uma tupla."""
        return self._tabuleiro

    def posicao_vazia(self) -> int:
        """Retorna a posição do espaço vazio (representado por 0) no tabuleiro."""
        return self._tabuleiro.index(0)

    def eh_objetivo(self) -> bool:
        """Verifica se o estado atual é o objetivo do jogo."""
        return self._tabuleiro == self.OBJETIVO_JOGO

    def __eq__(self, outro):
        if not isinstance(outro, Estado):
            return NotImplemented
        return self._tabuleiro == outro._tabuleiro

    def __hash__(self):
        return hash(self._tabuleiro)

    def __str__(self):
        linhas = []
        for i in range(0, self.TAMANHO_TABULEIRO, 3):
            linha = self._tabuleiro[i:i + 3]
            linhas.append(' '.join("_" if j == 0 else str(j) for j in linha))
        return '\n'.join(linhas)
