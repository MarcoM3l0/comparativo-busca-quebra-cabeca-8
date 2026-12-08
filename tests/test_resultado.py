from src.resultado import Resultado

def test_valores_padrao():

    resultado = Resultado("BFS")
    assert resultado.algoritmo == "BFS"
    assert resultado.encontrou_solucao is False
    assert not resultado.acoes
    assert resultado.nos_expandidos == 0
    assert resultado.nos_gerados == 0
    assert resultado.tempo_execucao == 0.0

def test_lista_padrao_nao_compartilhada():
    resultado1 = Resultado("BFS")
    resultado2 = Resultado("BFS")
    resultado1.acoes.append("cima")
    assert not resultado2.acoes

def test_tamnho_caminho():
    assert Resultado("BFS").tamanho_caminho() == 0
    resultado = Resultado("BFS", True, ["cima", "baixo", "direita"])
    assert resultado.tamanho_caminho() == 3

def test_resumo():
    resultado = Resultado("A* (Manhattan)", True, ["cima"] * 12, 45, 80, 0.0021)
    texto_resumo = resultado.resumo()
    assert "A* (Manhattan)" in texto_resumo
    assert "Solução com 12 ações de movimento." in texto_resumo
    assert "Nos expandidos: 45" in texto_resumo
    assert "Nos gerados: 80" in texto_resumo
    assert "Tempo de execução: 0.0021" in texto_resumo

def test_resumo_sem_solucao():
    texto_resumo = Resultado("BFS").resumo()
    assert "Sem solução encontrada." in texto_resumo
    assert "movimentos" not in texto_resumo
