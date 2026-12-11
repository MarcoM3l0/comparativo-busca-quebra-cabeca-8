# Comparativo de Busca no Quebra-Cabeça de 8 Peças

Repositório do projeto final da disciplina de Inteligência Artificial (IFS – Campus Itabaiana), **em desenvolvimento** para comparar o desempenho entre algoritmos de busca cega e busca heurística aplicados ao quebra-cabeça de 8 peças.

- **Instituição:** Instituto Federal de Sergipe (IFS) – Campus Itabaiana (CCOMP)
- **Disciplina:** Inteligência Artificial
- **Autores:** José Marco Melo Nascimento
- **Status:** Em desenvolvimento (Entrega 3 – Protótipo 2: o "cérebro" do sistema)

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

## Arquitetura

A modelagem em orientação a objetos separa a representação do problema, os algoritmos e a entrada/saída no terminal:

| Classe | Papel no sistema | Situação |
| --- | --- | --- |
| `Estado` | Configuração do tabuleiro, criação a partir de texto, geração de sucessores, teste de objetivo, verificação de solvabilidade e geração aleatória. | Implementada |
| `No` | Nó da árvore de busca (`estado`, `pai`, `acao` e custo acumulado `g`). | Implementada |
| `Resultado` | Armazenamento do caminho encontrado, contadores de nós, fronteira máxima e tempo gasto. | Implementada |
| `Heuristica` | Classe base abstrata que define o contrato `calcular(estado) -> int`. | Implementada |
| `PecasForaDoLugar` | Heurística h1: conta quantas peças estão fora de suas posições finais. | Implementada |
| `DistanciaManhattan` | Heurística h2: soma a distância ortogonal de cada peça até sua posição objetivo. | Implementada |
| `AlgoritmoBusca` | Classe base abstrata (Template Method): `resolver(estado) -> Resultado` valida a solvabilidade, zera contadores, mede o tempo e chama `_buscar()`. | Implementada |
| `BuscaLargura` | Busca em Largura (BFS), com fronteira FIFO. | Implementada |
| `AEstrela` | A* com `f(n) = g(n) + h(n)`, fronteira em `heapq` e heurística injetada. | Implementada |
| `Comparador` | Executa vários algoritmos sobre as mesmas instâncias. | Implementada |
| `InterfaceTerminal` | Interação no terminal, desacoplada da lógica de busca. | Implementada |

Notas técnicas:

* A BFS testa o objetivo ao gerar o nó; o A* testa ao retirá-lo da fronteira (condição para a otimalidade).
* No A*, a `fronteira_maxima` é o tamanho do heap e pode incluir entradas obsoletas (estados reinseridos com custo `g` menor).
* A demonstração de que as heurísticas são admissíveis e de que h2 domina h1 está nas docstrings de `src/heuristicas.py`.

O diagrama de classes (UML) está disponível no diretório [`docs/`](https://github.com/MarcoM3l0/comparativo-busca-quebra-cabeca-8/blob/main/docs/diagrama_classes.png).

---

## Estrutura do repositório

```text
comparativo-busca-quebra-cabeca-8/
├── docs/
│   ├── Documento de Definição.pdf
│   ├── diagrama_classes.puml
│   └── diagrama_classes.png
├── src/
│   ├── __init__.py
│   ├── busca.py
│   ├── comparador.py
│   ├── estado.py
│   ├── heuristicas.py
│   ├── interface.py
│   ├── main.py
│   ├── no.py
│   └── resultado.py
├── tests/
│   ├── __init__.py
│   ├── test_a_estrela.py
│   ├── test_busca.py
│   ├── test_busca_largura.py
│   ├── test_comparador.py
│   ├── test_estado.py
│   ├── test_hello_word.py
│   ├── test_heuristicas.py
│   ├── test_interface.py
│   ├── test_interfaces.py
│   ├── test_no.py
│   └── test_resultado.py
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt
```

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

O programa pede o estado inicial (9 dígitos, `0` = espaço vazio, ou `a` para um estado aleatório solucionável) e o algoritmo (BFS, A* com Peças Fora do Lugar, A* com Distância Manhattan ou comparar todos). Estados insolúveis são recusados antes da busca. Exemplo:

```text
Estado inicial (9 dígitos, 0 = vazio; ex: 123456708) ou 'a' para aleatório: 851263074
Escolha uma opção: 4
Algoritmo               | Movimentos | Expandidos | Gerados | Fronteira máx. | Tempo (s)
------------------------+------------+------------+---------+----------------+----------
BFS                     | 24         | 110003     | 133495  | 23972          | 0.6152
A* (PecasForaDoLugar)   | 24         | 11934      | 18499   | 6541           | 0.1002
A* (DistanciaManhattan) | 24         | 840        | 1342    | 487            | 0.0071
```

## Testes

```bash
pytest
```

Cobertura atual dos testes unitários:

| Arquivo | O que valida |
| --- | --- |
| `test_estado.py` | Validação do tabuleiro, criação a partir de texto, posição vazia, objetivo, igualdade/hash, `__str__`, sucessores, solvabilidade e geração aleatória. |
| `test_heuristicas.py` | Valores calculados à mão, h = 0 no objetivo, dominância h2 ≥ h1 e admissibilidade (h1 ≤ h2 ≤ h*) em todos os 181.440 estados alcançáveis. |
| `test_busca.py` | `resolver()`: insolúvel sem buscar, métricas no `Resultado`, contadores sem acúmulo. |
| `test_busca_largura.py` | Soluções de 1, 2 e N movimentos (até 31), estado inicial = objetivo, validação das ações e métricas. |
| `test_a_estrela.py` | Custo igual ao da BFS, Manhattan expande ≤ Peças Fora do Lugar, injeção de heurísticas, reabertura de nós e casos especiais. |
| `test_comparador.py` | Mesmas instâncias para todos os algoritmos e forma dos resultados. |
| `test_interface.py` | Leitura e validação do estado, menu, exibição da solução e do comparativo, fluxo de ponta a ponta e `main`. |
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
| 3 | 10/12/2026 | Implementação de BFS, A*, heurísticas, `Comparador`, interface de terminal e testes ampliados | Concluída |
| 4 | A confirmar | Refatoração, coleta de resultados, relatório e apresentação | Pendente |

---

## Resultados

Seção reservada para a Entrega 4, onde serão incluídos exemplos de execução, a tabela comparativa entre BFS e A* (com ambas as heurísticas) e a análise de limitações e casos de falha observados.

---

## Integridade acadêmica

O núcleo dos algoritmos de busca e a modelagem do problema serão desenvolvidos integralmente pelo autor. Ferramentas de IA generativa atuam apenas como apoio pontual para consultas conceituais e revisão, em estrita conformidade com as diretrizes do projeto.

## Referências

* RUSSELL, Stuart; NORVIG, Peter. *Inteligência Artificial: Uma Abordagem Moderna*. 4. ed. Rio de Janeiro: Elsevier.