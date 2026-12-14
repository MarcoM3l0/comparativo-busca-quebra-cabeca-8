"""
Testes da InterfaceTerminal e da integração com main.
"""

# pylint: disable=redefined-outer-name

import builtins

import pytest

from src.busca import AEstrela, BuscaLargura
from src.estado import Estado
from src.heuristicas import DistanciaManhattan
from src.interface import InterfaceTerminal
from src.main import main
from src.resultado import Resultado, StatusBusca

OBJETIVO_TEXTO = "1 2 3\n4 5 6\n7 8 _"


def _interface(*respostas, algoritmos=None):
    """Cria interface com entradas simuladas; retorna (interface, linhas_de_saida)."""
    fila = iter(respostas)
    saida = []
    interface = InterfaceTerminal(
        algoritmos=algoritmos, entrada=lambda _prompt="": next(fila), saida=saida.append
    )
    return interface, saida


def test_ler_estado_valido():
    """Aceita 9 dígitos, com ou sem espaços."""
    interface, _ = _interface("123456708")
    assert interface.ler_estado() == Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))
    interface, _ = _interface("1 2 3 4 5 6 7 0 8")
    assert interface.ler_estado() == Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))


def test_ler_estado_aleatorio_solucionavel():
    """A opção 'a' gera um estado solucionável."""
    interface, _ = _interface("a")
    assert interface.ler_estado().eh_solucionavel()


def test_ler_estado_invalido_pede_novamente():
    """Entrada inválida mostra erro e pede de novo."""
    interface, saida = _interface("abc", "12345", "123456708")
    assert interface.ler_estado() == Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))
    assert sum(1 for linha in saida if linha.startswith("Erro")) == 2


def test_ler_estado_insoluvel_e_rejeitado():
    """Estado insolúvel é informado e um novo é solicitado."""
    interface, saida = _interface("123456870", "123456708")
    assert interface.ler_estado().eh_solucionavel()
    assert any("insolúvel" in linha for linha in saida)


def test_escolher_algoritmo_cada_opcao():
    """As opções 1 a 3 devolvem os algoritmos e a 4 devolve None (todos)."""
    nomes = ["BFS", "A* (PecasForaDoLugar)", "A* (DistanciaManhattan)"]
    for numero, nome in enumerate(nomes, start=1):
        interface, _ = _interface(str(numero))
        assert interface.escolher_algoritmo().nome() == nome
    interface, _ = _interface("4")
    assert interface.escolher_algoritmo() is None


def test_escolher_algoritmo_opcao_invalida():
    """Opção inválida é recusada e a escolha é repetida."""
    interface, saida = _interface("0", "x", "9", "1")
    assert interface.escolher_algoritmo().nome() == "BFS"
    assert sum(1 for linha in saida if "inválida" in linha) == 3


def test_exibir_solucao_passo_a_passo():
    """Mostra movimentos, passos, tabuleiro final igual ao objetivo e métricas."""
    estado = Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))
    interface, saida = _interface()
    resultado = AEstrela(DistanciaManhattan()).resolver(estado)
    interface.exibir_solucao(estado, resultado)
    texto = "\n".join(saida)
    assert "Solução com 1 movimentos: direita" in texto
    assert "Passo 1 (direita)" in texto
    assert OBJETIVO_TEXTO in texto
    assert "expandidos:" in texto


def test_exibir_solucao_caminho_vazio_e_sem_solucao():
    """Avisa quando o estado já é o objetivo e quando não há solução."""
    objetivo = Estado(Estado.OBJETIVO_JOGO)
    interface, saida = _interface()
    interface.exibir_solucao(objetivo, Resultado("BFS", True))
    assert any("já é o objetivo" in linha for linha in saida)
    interface, saida = _interface()
    interface.exibir_solucao(objetivo, Resultado("BFS"))
    assert any("Sem solução" in linha for linha in saida)


def test_exibir_comparativo():
    """A tabela contém todos os algoritmos e as colunas de métricas."""
    estado = Estado((1, 2, 3, 4, 5, 6, 0, 7, 8))
    algoritmos = [BuscaLargura(), AEstrela(DistanciaManhattan())]
    interface, saida = _interface()
    interface.exibir_comparativo([a.resolver(estado) for a in algoritmos])
    texto = "\n".join(saida)
    for trecho in (
        "BFS",
        "A* (DistanciaManhattan)",
        "Expandidos",
        "Gerados",
        "Fronteira máx.",
        "Tempo (s)",
        "Movimentos",
    ):
        assert trecho in texto


def test_executar_ponta_a_ponta_astar():
    """Fluxo completo com A* (Manhattan)."""
    interface, saida = _interface("123456078", "3", "s")
    interface.executar()
    texto = "\n".join(saida)
    assert "Solução com 2 movimentos: direita, direita" in texto
    assert OBJETIVO_TEXTO in texto


def test_executar_comparar_todos():
    """Fluxo completo com a opção 'comparar todos'."""
    interface, saida = _interface("123456078", "4", "s")
    interface.executar()
    texto = "\n".join(saida)
    assert "BFS" in texto and "A* (PecasForaDoLugar)" in texto
    assert "A* (DistanciaManhattan)" in texto


def test_main_com_argv_executa_interface(monkeypatch, capsys):
    """main([]) executa a interface de terminal."""
    respostas = iter(["123456708", "1", "s"])
    monkeypatch.setattr(builtins, "input", lambda _prompt="": next(respostas))
    main([])
    assert "Solução com 1 movimentos: direita" in capsys.readouterr().out


def test_main_sem_argumentos_mantem_hello_world(capsys):
    """main() sem argumentos preserva o comportamento da Etapa 1."""
    main()
    assert "Hello, world!" in capsys.readouterr().out


@pytest.mark.parametrize("entrada", ["", "   "])
def test_ler_estado_vazio_pede_novamente(entrada):
    """Entrada vazia é tratada como inválida."""
    interface, saida = _interface(entrada, "123456708")
    interface.ler_estado()
    assert any(linha.startswith("Erro") for linha in saida)


def test_exibir_solucao_interrompida():
    """Busca interrompida é informada como tal, e não como 'sem solução'."""
    interface, saida = _interface()
    resultado = Resultado(
        "BFS", status=StatusBusca.INTERROMPIDA, motivo_interrupcao="nos"
    )
    interface.exibir_solucao(Estado(Estado.OBJETIVO_JOGO), resultado)
    texto = "\n".join(saida)
    assert "Busca interrompida: limite de execução atingido." in texto
    assert "Sem solução encontrada." not in texto


def test_comparativo_mostra_status():
    """A tabela traz a coluna Status e diferencia concluída de interrompida."""
    estado = Estado.de_string("867254301")
    algoritmos = [BuscaLargura(limite_nos=10), AEstrela(DistanciaManhattan())]
    interface, saida = _interface()
    interface.exibir_comparativo([a.resolver(estado) for a in algoritmos])
    texto = "\n".join(saida)
    assert "Status" in texto
    assert "interrompida" in texto
    assert "concluida" in texto
