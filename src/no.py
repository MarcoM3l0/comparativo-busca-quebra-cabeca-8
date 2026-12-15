"""
Nó da árvore de busca.
Contém o estado do quebra-cabeça, o nó pai, a ação que levou a este nó
e o custo acumulado do caminho desde a raiz (g).
"""

from src.estado import Estado


class No:
    """Representa um nó na árvore de busca."""

    def __init__(
        self,
        estado: Estado,
        pai: "No | None" = None,
        acao: str | None = None,
        custo_caminho: int = 0,
    ) -> None:
        self.estado = estado
        self.pai = pai
        self.acao = acao
        self.custo_caminho = custo_caminho

    def _caminho_nos(self) -> list["No"]:
        """Retorna a lista de nós do caminho da raiz até este nó."""
        nos = []
        atual = self
        while atual is not None:
            nos.append(atual)
            atual = atual.pai
        nos.reverse()
        return nos

    def caminho_acoes(self) -> list[str]:
        """Retorna a lista de ações do caminho da raiz até este nó."""
        return [no.acao for no in self._caminho_nos() if no.pai is not None]

    def caminho_estados(self) -> list[Estado]:
        """Retorna a lista de estados do caminho da raiz até este nó."""
        return [no.estado for no in self._caminho_nos()]
