"""
Testes da classe Resultado.
"""

import pytest

from src.resultado import Resultado, StatusBusca


def test_valores_padrao():
    """Verifica os valores padrão dos atributos de Resultado."""
    resultado = Resultado("BFS")
    assert resultado.algoritmo == "BFS"
    assert resultado.encontrou_solucao is False
    assert not resultado.acoes
    assert resultado.nos_expandidos == 0
    assert resultado.nos_gerados == 0
    assert resultado.tempo_execucao == 0.0


def test_lista_padrao_nao_compartilhada():
    """Garante que a lista padrão de ações não seja compartilhada entre instâncias."""
    resultado1 = Resultado("BFS")
    resultado2 = Resultado("BFS")
    resultado1.acoes.append("cima")
    assert not resultado2.acoes


def test_tamnho_caminho():
    """Verifica o cálculo do tamanho do caminho de ações."""
    assert Resultado("BFS").tamanho_caminho() == 0
    resultado = Resultado("BFS", True, ["cima", "baixo", "direita"])
    assert resultado.tamanho_caminho() == 3


def test_resumo():
    """Verifica a formatação do resumo quando uma solução é encontrada."""
    resultado = Resultado(
        "A* (Manhattan)", True, ["cima"] * 12, 45, 80, 0.0021, fronteira_maxima=30
    )
    texto_resumo = resultado.resumo()
    assert "A* (Manhattan)" in texto_resumo
    assert "Solução com 12 movimentos." in texto_resumo
    assert "expandidos: 45" in texto_resumo
    assert "gerados: 80" in texto_resumo
    assert "fronteira máx.: 30" in texto_resumo
    assert "tempo: 0.0021 s" in texto_resumo


def test_resumo_sem_solucao():
    """Verifica a formatação do resumo quando não há solução."""
    texto_resumo = Resultado("BFS").resumo()
    assert "Sem solução encontrada." in texto_resumo
    assert "movimentos" not in texto_resumo


def test_fronteira_maxima_padrao():
    """Verifica se o valor padrão de fronteira_maxima é zero."""
    assert Resultado("BFS").fronteira_maxima == 0


def test_fronteira_maxima_guardada():
    """Verifica se o valor informado para fronteira_maxima é armazenado."""
    resultado = Resultado("BFS", True, ["cima"], 5, 9, 0.01, fronteira_maxima=7)
    assert resultado.fronteira_maxima == 7


def test_resumo_exibe_fronteira_maxima():
    """Verifica se o resumo exibe o tamanho máximo da fronteira."""
    com = Resultado("BFS", True, ["cima"], 5, 9, 0.01, fronteira_maxima=7)
    sem = Resultado("BFS", fronteira_maxima=3)
    assert "fronteira máx.: 7" in com.resumo()
    assert "fronteira máx.: 3" in sem.resumo()


def test_status_padrao_derivado():
    """Sem status explícito: CONCLUIDA com solução, SEM_SOLUCAO sem solução."""
    assert Resultado("BFS", True).status is StatusBusca.CONCLUIDA
    assert Resultado("BFS").status is StatusBusca.SEM_SOLUCAO
    assert Resultado("BFS").motivo_interrupcao is None


def test_resumo_interrompida():
    """O resumo de uma busca interrompida não diz 'sem solução'."""
    resultado = Resultado(
        "BFS", status=StatusBusca.INTERROMPIDA, motivo_interrupcao="nos"
    )
    texto = resultado.resumo()
    assert "Busca interrompida (limite de nós)." in texto
    assert "Sem solução" not in texto


def test_interrompida_com_solucao_e_invalida():
    """Uma busca interrompida não pode afirmar que encontrou solução."""
    with pytest.raises(ValueError):
        Resultado("BFS", True, ["cima"], status=StatusBusca.INTERROMPIDA)
