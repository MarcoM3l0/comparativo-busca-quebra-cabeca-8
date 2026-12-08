"""
Resultado do jogo do quebra-cabeça 8.
Contém o estado final do jogo, o nó final da árvore de busca,
"""

class Resultado:
    """Representa o resultado do jogo do quebra-cabeça 8."""

    def __init__(self, algoritmo, encontrou_solucao=False, acoes=None,
                 nos_expandidos=0, nos_gerados=0, tempo_execucao=0.0,
                 fronteira_maxima=0):
        self.algoritmo = algoritmo
        self.encontrou_solucao = encontrou_solucao
        self.acoes = list(acoes) if acoes is not None else []
        self.nos_expandidos = nos_expandidos
        self.nos_gerados = nos_gerados
        self.tempo_execucao = tempo_execucao
        self.fronteira_maxima = fronteira_maxima

    def tamanho_caminho(self):
        """Retorna o tamanho do caminho de ações."""
        return len(self.acoes)

    def resumo(self) -> str:
        """Retorna um resumo do resultado do jogo."""
        if self.encontrou_solucao:
            situacao = f"Solução com {self.tamanho_caminho()} ações de movimento."
        else:
            situacao = "Sem solução encontrada."
        return (
            f"{self.algoritmo}: {situacao} | expandidos: {self.nos_expandidos} "
            f"| gerados: {self.nos_gerados} | fronteira máx.: {self.fronteira_maxima} "
            f"| tempo: {self.tempo_execucao:.4f} s"
        )
