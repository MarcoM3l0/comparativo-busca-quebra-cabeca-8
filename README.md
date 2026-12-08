# Comparativo de Busca no Quebra-Cabeça de 8 Peças

Repositório do projeto final da disciplina de Inteligência Artificial (IFS – Campus Itabaiana), **em desenvolvimento** para comparar o desempenho entre algoritmos de busca cega e busca heurística aplicados ao quebra-cabeça de 8 peças.

- **Instituição:** Instituto Federal de Sergipe (IFS) – Campus Itabaiana (CCOMP)
- **Disciplina:** Inteligência Artificial
- **Autores:** José Marco Melo Nascimento
- **Status:** Em desenvolvimento (Entrega 2 – Protótipo 1: classes base)

---

## Sobre o projeto

O quebra-cabeça de 8 peças consiste em um tabuleiro 3x3 com oito peças numeradas e um espaço vazio. O objetivo é reorganizar uma configuração inicial embaralhada até atingir o estado final abaixo, deslizando uma peça por vez para o espaço livre:

```text
1 2 3
4 5 6
7 8 _
```

Toda a lógica de busca está sendo escrita do zero em Python, sem bibliotecas prontas para grafos ou algoritmos de busca, permitindo instrumentar e comparar o custo computacional de cada abordagem.

### Escopo previsto

* Modelagem de estados, ações válidas e verificação de objetivo em grade 3x3.
* Validação prévia de solvabilidade (metade das configurações possíveis do tabuleiro não possui solução).
* Implementação da **Busca em Largura (BFS)** como estratégia de busca cega.
* Implementação do **A*** com duas funções heurísticas: **peças fora do lugar** e **distância de Manhattan**.
* Coleta de métricas por execução: nós expandidos, nós gerados, tempo de execução e tamanho do caminho.
* Interface via terminal e testes unitários para a lógica principal.

*Observação: por explorar os níveis em largura sem heurística, a BFS tende a consumir bastante memória em instâncias mais profundas.*

---

## Arquitetura planejada

A modelagem foi definida em orientação a objetos para separar a representação do problema, os algoritmos e a entrada/saída no terminal (`Estado`, `No`, `Resultado` e as interfaces `Heuristica` e `AlgoritmoBusca` na Entrega 2; as demais previstas para a Entrega 3):

| Classe | Papel no sistema | Situação |
| --- | --- | --- |
| `Estado` | Configuração do tabuleiro, criação a partir de texto, geração de sucessores, teste de objetivo, verificação de solvabilidade e geração aleatória. | Implementada |
| `No` | Nó da árvore de busca (`estado`, `pai`, `acao` e custo acumulado `g`). | Implementada |
| `Resultado` | Armazenamento do caminho encontrado, contadores de nós, fronteira máxima e tempo gasto. | Implementada |
| `Heuristica` | Classe base abstrata que define o contrato `calcular(estado) -> int`. | Interface implementada |
| `PecasForaDoLugar` | Heurística que conta quantas peças estão fora de suas posições finais. | Entrega 3 |
| `DistanciaManhattan` | Heurística que soma a distância ortogonal de cada peça até sua posição objetivo. | Entrega 3 |
| `AlgoritmoBusca` | Classe base abstrata com contadores de nós e o contrato `_buscar()`; `resolver(estado_inicial) -> Resultado` virá na Entrega 3. | Interface implementada |
| `BuscaLargura` | Implementação da Busca em Largura (BFS). | Entrega 3 |
| `AEstrela` | Implementação do A* utilizando `f(n) = g(n) + h(n)`. | Entrega 3 |
| `InterfaceTerminal` | Gerenciamento da interação no terminal de forma desacoplada da lógica de busca. | Entrega 3 |

O diagrama de classes (UML) está disponível no diretório [`docs/`](https://github.com/MarcoM3l0/comparativo-busca-quebra-cabeca-8/blob/main/docs/diagrama_classes.png).

---

## Estrutura alvo do repositório

```text
comparativo-busca-quebra-cabeca-8/
├── docs/
│   ├── Documento de Definição.pdf
│   ├── diagrama_classes.puml
│   └── diagrama_classes.png
├── src/
│   ├── __init__.py
│   ├── busca.py
│   ├── estado.py
│   ├── heuristicas.py
│   ├── interface.py
│   ├── main.py
│   ├── no.py
│   └── resultado.py
├── tests/
│   ├── __init__.py
│   ├── test_estado.py
│   ├── test_hello_word.py
│   ├── test_no.py
│   └── test_resultado.py
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt
```

Na Entrega 3, `busca.py` e `heuristicas.py` receberão as implementações concretas e `interface.py` será criado.

---

## Instalação

**Pré-requisitos:** Python 3.10 ou superior e Git.

```bash
# 1. Clonar o repositório
git clone https://github.com/MarcoM3l0/comparativo-busca-quebra-cabeca-8.git
cd comparativo-busca-quebra-cabeca-8

# 2. Criar e ativar um ambiente virtual
python -m venv .venv
.venv\Scripts\activate

# 3. Instalar as dependências
pip install -r requirements.txt
```

## Execução

```bash
python -m src.main
```

Nesta etapa, o programa ainda exibe apenas uma mensagem de teste e a versão do Python, confirmando que o ambiente está configurado. A execução das buscas e a interface serão adicionadas na Entrega 3.

## Testes

```bash
pytest
```

Cobertura atual dos testes unitários:

| Arquivo | O que valida |
| --- | --- |
| `test_estado.py` | Validação do tabuleiro, criação a partir de texto, posição vazia, objetivo, igualdade/hash, `__str__`, sucessores, solvabilidade e geração aleatória. |
| `test_no.py` | Reconstrução do caminho de ações e de estados, custo `g` e caminhos longos. |
| `test_resultado.py` | Valores padrão, tamanho do caminho, fronteira máxima e resumo da execução. |
| `test_interfaces.py` | Classes abstratas não instanciáveis, subclasses concretas e reinício dos contadores. |
| `test_hello_world.py` | Verificação do ambiente (Hello World). |

---

## Cronograma de entregas

| Entrega | Data | Escopo | Status |
| --- | --- | --- | --- |
| 1 | 26/11/2026 | Definição do problema, UML e configuração do repositório | Concluída |
| 2 | 03/12/2026 | Classes base (`Estado`, `No`, `Resultado`) e testes iniciais | Concluída |
| 3 | 10/12/2026 | Implementação de BFS, A*, heurísticas e testes ampliados | Pendente |
| 4 | A confirmar | Refatoração, coleta de resultados, relatório e apresentação | Pendente |

---

## Resultados

Seção reservada para a Entrega 4, onde serão incluídos exemplos de execução, a tabela comparativa entre BFS e A* (com ambas as heurísticas) e a análise de limitações e casos de falha observados.

---

## Integridade acadêmica

O núcleo dos algoritmos de busca e a modelagem do problema serão desenvolvidos integralmente pelo autor. Ferramentas de IA generativa atuam apenas como apoio pontual para consultas conceituais e revisão, em estrita conformidade com as diretrizes do projeto.

## Referências

* RUSSELL, Stuart; NORVIG, Peter. *Inteligência Artificial: Uma Abordagem Moderna*. 4. ed. Rio de Janeiro: Elsevier.