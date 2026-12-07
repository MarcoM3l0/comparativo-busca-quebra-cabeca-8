"""
Testes para a função `mensagem_hello_world` e a função `main` do módulo `src.main`.
"""

from src.main import mensagem_hello_world, main

def testar_mensagem_hello_world():
    """Testa se a função `mensagem_hello_world` retorna a mensagem correta."""
    assert "Hello, world!" in mensagem_hello_world()

def testar_main_saida_mensagem(capsys):
    """Testa se a função `main` imprime a mensagem correta."""    
    main()
    saida = capsys.readouterr().out
    assert mensagem_hello_world() in saida
