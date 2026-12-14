"""
Resultado do jogo do quebra-cabeça 8.
Contém o estado final do jogo, o nó final da árvore de busca,
"""

from enum import Enum


class StatusBusca(Enum):
    """Desfecho de uma busca."""

    CONCLUIDA = "concluida"
    SEM_SOLUCAO = "sem_solucao"
    INTERROMPIDA = "interrompida"


class Resultado:
    """Representa o resultado do jogo do quebra-cabeça 8."""

    def __init__(
        self,
        algoritmo,
        encontrou_solucao=False,
        acoes=None,
        nos_expandidos=0,
        nos_gerados=0,
        tempo_execucao=0.0,
        fronteira_maxima=0,
        status=None,
        motivo_interrupcao=None,
    ):
        if status is None:
            status = (
                StatusBusca.CONCLUIDA if encontrou_solucao else StatusBusca.SEM_SOLUCAO
            )
        if status is StatusBusca.INTERROMPIDA and encontrou_solucao:
            raise ValueError("Uma busca interrompida não pode ter solução.")

        self.status = status
        self.motivo_interrupcao = motivo_interrupcao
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
        if self.status is StatusBusca.INTERROMPIDA:
            rotulo = {"nos": "nós", "tempo": "tempo"}.get(
                self.motivo_interrupcao, "execução")
            situacao = f"Busca interrompida (limite de {rotulo})."
        elif self.encontrou_solucao:
            situacao = f"Solução com {self.tamanho_caminho()} ações de movimento."
        else:
            situacao = "Sem solução encontrada."
        return (
            f"{self.algoritmo}: {situacao} | expandidos: {self.nos_expandidos} "
            f"| gerados: {self.nos_gerados} | fronteira máx.: {self.fronteira_maxima} "
            f"| tempo: {self.tempo_execucao:.4f} s"
        )
