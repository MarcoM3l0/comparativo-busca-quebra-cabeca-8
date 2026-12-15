"""
Testes do núcleoda classe Estado.
"""

import pytest

from src.estado import Estado
from tests.auxiliares import OPOSTA


def test_construcao():
    """Testa a construção de um objeto Estado com um tabuleiro válido."""
    estado = Estado([1, 2, 3, 4, 5, 6, 7, 8, 0])
    assert estado.tabuleiro == (1, 2, 3, 4, 5, 6, 7, 8, 0)
    assert isinstance(estado.tabuleiro, tuple)


@pytest.mark.parametrize(
    "invalido",
    [
        (1, 2, 3),
        (1, 2, 3, 4, 5, 6, 7, 8, 0, 9),
        (1, 1, 3, 4, 5, 6, 7, 8, 0),
        (1, 2, 3, 4, 5, 6, 7, 8, 9),
        (1, 2, 3, 4, 5, 6, 7, 8, -1),
    ],
)
def test_construcao_invalida(invalido):
    """Testa a construção de um objeto Estado com tabuleiros inválidos."""
    with pytest.raises(ValueError):
        Estado(invalido)


@pytest.mark.parametrize(
    "tabuleiro, esperado",
    [
        ((0, 1, 2, 3, 4, 5, 6, 7, 8), 0),
        ((1, 2, 3, 4, 0, 5, 6, 7, 8), 4),
        ((1, 2, 3, 4, 5, 6, 7, 8, 0), 8),
    ],
)
def test_posicao_vazia(tabuleiro, esperado):
    """Testa se a função `posicao_vazia` retorna a posição correta do espaço vazio."""
    estado = Estado(tabuleiro)
    assert estado.posicao_vazia() == esperado


def test_eh_objetivo():
    """
    Testa se a função `eh_objetivo` retorna True para o estado objetivo e False
    para outros estados.
    """
    estado_objetivo = Estado(Estado.OBJETIVO_JOGO)
    estado_nao_objetivo = Estado([1, 2, 3, 4, 5, 6, 0, 7, 8])
    assert estado_objetivo.eh_objetivo() is True
    assert estado_nao_objetivo.eh_objetivo() is False


def test_igualdade_e_hash():
    """Testa a igualdade e o hash de objetos Estado."""
    estado1 = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    estado2 = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    estado3 = Estado((1, 2, 3, 4, 5, 6, 7, 0, 8))

    assert estado1 == estado2
    assert estado1 != estado3
    assert estado1 != "não é um estado"
    assert hash(estado1) == hash(estado2)
    assert hash(estado1) != hash(estado3)
    assert len({estado1, estado2, estado3}) == 2


def test_str():
    """Testa a representação em string de um objeto Estado."""
    estado = Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))
    representacao_esperada = "1 2 3\n4 5 6\n7 8 _"
    assert str(estado) == representacao_esperada


# Sucessores


def _acoes(estado):
    """Retorna as ações possíveis a partir do estado atual."""
    return [acao for acao, _ in estado.sucessores()]


def test_sucessores_vazio_canto():
    """Testa os sucessores quando o espaço vazio está em um canto do tabuleiro."""
    assert _acoes(Estado((1, 2, 3, 4, 5, 6, 7, 8, 0))) == ["cima", "esquerda"]
    assert _acoes(Estado((0, 1, 2, 3, 4, 5, 6, 7, 8))) == ["baixo", "direita"]


def test_sucessores_vazio_borda():
    """Testa os sucessores quando o espaço vazio está em uma borda do tabuleiro."""
    assert _acoes(Estado((1, 0, 2, 3, 4, 5, 6, 7, 8))) == [
        "baixo",
        "esquerda",
        "direita",
    ]


def test_sucessores_vazio_centro():
    """Testa os sucessores quando o espaço vazio está no centro do tabuleiro."""
    estado = Estado((1, 2, 3, 4, 0, 5, 6, 7, 8))
    assert _acoes(estado) == ["cima", "baixo", "esquerda", "direita"]


def test_sucessores_tabuleiros_esperados():
    """Testa se os sucessores geram os tabuleiros esperados."""
    estado = Estado((1, 2, 3, 4, 0, 5, 6, 7, 8))
    esperado = {
        "cima": (1, 0, 3, 4, 2, 5, 6, 7, 8),
        "baixo": (1, 2, 3, 4, 7, 5, 6, 0, 8),
        "esquerda": (1, 2, 3, 0, 4, 5, 6, 7, 8),
        "direita": (1, 2, 3, 4, 5, 0, 6, 7, 8),
    }
    obtido = {acao: s.tabuleiro for acao, s in estado.sucessores()}
    assert obtido == esperado


def test_sucessores_nao_altera_original():
    """Testa se a função `sucessores` não altera o estado original."""
    estado = Estado((1, 2, 3, 4, 0, 5, 6, 7, 8))
    estado.sucessores()
    assert estado.tabuleiro == (1, 2, 3, 4, 0, 5, 6, 7, 8)


def test_sucessores_reversibilidade():
    """Testa a reversibilidade dos sucessores."""
    estado = Estado((1, 2, 3, 4, 0, 5, 6, 7, 8))
    for acao, filho in estado.sucessores():
        voltas = dict(filho.sucessores())
        assert voltas[OPOSTA[acao]] == estado


# Geração aleatória


def test_objetivo_solucionavel():
    """Testa se o estado objetivo é solucionável."""
    assert Estado(Estado.OBJETIVO_JOGO).eh_solucionavel()


def test_duas_pecas_trocadas_nao_solucionavel():
    """Testa se um tabuleiro com duas peças trocadas é não solucionável."""
    assert not Estado((1, 2, 3, 4, 5, 6, 8, 7, 0)).eh_solucionavel()


def test_sucessores_preservam_solucionabilidade():
    """Testa se os sucessores preservam a solucionabilidade do estado."""
    for tabuleiro in [
        (1, 2, 3, 4, 0, 5, 6, 7, 8),
        (1, 2, 3, 4, 5, 6, 0, 7, 8),
        (1, 2, 3, 4, 5, 6, 7, 0, 8),
    ]:
        estado = Estado(tabuleiro)
        assert estado.eh_solucionavel()
        for _, filho in estado.sucessores():
            assert filho.eh_solucionavel() == estado.eh_solucionavel()


def test_aleatorio_sempre_valido_solucionavel():
    """Testa se a função `gerar_estado_aleatorio` sempre retorna um estado válido e solucionável."""
    for _ in range(150):
        estado = Estado.gerar_estado_aleatorio()
        assert isinstance(estado, Estado)
        assert estado.eh_solucionavel()


def test_aleatorio_mesma_semente_mesmo_estado():
    """Testa se a função `gerar_estado_aleatorio` retorna o mesmo estado para a mesma semente."""
    assert Estado.gerar_estado_aleatorio(semente=42) == Estado.gerar_estado_aleatorio(
        semente=42
    )


# Criação a partir de string


def test_string_valida():
    """Testa a criação de um Estado a partir de uma string numérica válida."""
    estado = Estado.de_string("123456780")
    assert estado.tabuleiro == (1, 2, 3, 4, 5, 6, 7, 8, 0)


def test_string_com_espacos_equivale():
    """Testa se strings com e sem espaços produzem o mesmo Estado."""
    assert Estado.de_string("1 2 3 4 5 6 7 8 0") == Estado.de_string("123456780")


@pytest.mark.parametrize(
    "invalido",
    [
        "12345678a",  # letra
        "1234567-0",  # símbolo
        "",  # vazio
        "12345678",  # curto
        "1234567800",  # longo
        "112345678",  # repetido
        "123456789",  # contém 9
    ],
)
def test_string_rejeita_invalido(invalido):
    """Testa se `de_string` rejeita strings com formato ou dígitos inválidos."""
    with pytest.raises(ValueError):
        Estado.de_string(invalido)


@pytest.mark.parametrize("nao_texto", [None, [1, 2, 3, 4, 5, 6, 7, 8, 0], 123456780])
def test_string_rejeita_nao_texto(nao_texto):
    """Testa se `de_string` rejeita entradas que não sejam strings."""
    with pytest.raises(ValueError):
        Estado.de_string(nao_texto)


def test_string_mensagem_informativa():
    """Testa se a exceção lançada por `de_string` contém uma mensagem explicativa."""
    with pytest.raises(ValueError, match="apenas dígitos"):
        Estado.de_string("12345678a")
