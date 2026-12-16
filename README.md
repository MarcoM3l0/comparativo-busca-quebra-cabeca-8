# Comparativo de Busca no Quebra-Cabeça de 8 Peças

Repositório do projeto final da disciplina de Inteligência Artificial (IFS – Campus Itabaiana), desenvolvido para comparar o desempenho entre algoritmos de busca cega e busca heurística aplicados ao quebra-cabeça de 8 peças.

- **Instituição:** Instituto Federal de Sergipe (IFS) – Campus Itabaiana (CCOMP)
- **Disciplina:** Inteligência Artificial
- **Autores:** José Marco Melo Nascimento
- **Status:** Concluído (Entrega 4 – Experimentos, análise comparativa e documentação final)

---

## Sobre o projeto

O quebra-cabeça de 8 peças consiste em um tabuleiro 3x3 com oito peças numeradas e um espaço vazio. O objetivo é reorganizar uma configuração inicial embaralhada até atingir o estado final abaixo, deslizando uma peça por vez para o espaço livre:

```text
1 2 3
4 5 6
7 8 _
```

Toda a lógica de busca foi escrita do zero em Python, sem bibliotecas prontas para grafos ou algoritmos de busca, permitindo instrumentar e comparar o custo computacional de cada abordagem.

### Funcionalidades implementadas

* Modelagem de estados, ações válidas e verificação de objetivo em grade 3x3.
* Validação prévia de solvabilidade por paridade de inversões (metade das configurações possíveis do tabuleiro não possui solução).
* Implementação da **Busca em Largura (BFS)** como estratégia de busca cega.
* Implementação do **A*** com duas funções heurísticas admissíveis e consistentes: **peças fora do lugar** ($h_1$) e **distância de Manhattan** ($h_2$).
* Controle de orçamento de busca (`limite_nos`) e registro de `status` (`concluida`, `interrompida`, `sem_solucao`).
* Coleta de métricas por execução: nós expandidos, nós gerados, fronteira máxima, tempo de execução e tamanho do caminho.
* Interface via terminal, suíte de 200 testes automatizados e pipeline reprodutível de experimentos (`experimentos/`).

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
| `gerar_instancias_por_profundidade` | Gera instâncias solucionáveis rotuladas pela profundidade ótima real (A* com Manhattan). | Implementada |

Notas técnicas:

* A BFS testa o objetivo ao gerar o nó; o A* testa ao retirá-lo da fronteira (condição para a otimalidade).
* No A*, a `fronteira_maxima` é o tamanho do heap e pode incluir entradas obsoletas (estados reinseridos com custo `g` menor), não sendo comparável 1:1 com a fila da BFS.
* Na contagem de `nos_gerados`, a BFS contabiliza cada sucessor antes do teste de objetivo/visitados, enquanto o A* contabiliza a raiz e os filhos que melhoram `melhor_g`.
* A demonstração de que as heurísticas são admissíveis e de que $h_2$ domina $h_1$ está nas docstrings de `src/heuristicas.py`.

O diagrama de classes (UML) está disponível no diretório [`docs/`](https://github.com/MarcoM3l0/comparativo-busca-quebra-cabeca-8/blob/main/docs/diagrama_classes.png).

---

## Estrutura do repositório

```text
comparativo-busca-quebra-cabeca-8/
├── docs/
│   ├── Documento de Definição.pdf
│   ├── diagrama_classes.puml
│   └── diagrama_classes.png
├── experimentos/
│   ├── __init__.py
│   ├── analisar.py
│   ├── executar.py
│   └── gerar_instancias.py
├── resultados/
│   ├── graficos/
│   │   ├── fronteira.png
│   │   ├── limite_reduzido.png
│   │   ├── nos_expandidos.png
│   │   ├── tempo.png
│   │   └── tempo_vs_nos.png
│   ├── instancias.csv
│   ├── resultados_brutos.csv
│   ├── resultados_brutos_condicoes.json
│   ├── resultados_limite_10000.csv
│   ├── resultados_limite_10000_condicoes.json
│   └── tabelas.md
├── src/
│   ├── __init__.py
│   ├── busca.py
│   ├── comparador.py
│   ├── estado.py
│   ├── heuristicas.py
│   ├── instancias.py
│   ├── interface.py
│   ├── main.py
│   ├── no.py
│   └── resultado.py
├── tests/
│   ├── __init__.py
│   ├── auxiliares.py
│   ├── test_a_estrela.py
│   ├── test_analisar.py
│   ├── test_busca.py
│   ├── test_busca_largura.py
│   ├── test_comparador.py
│   ├── test_estado.py
│   ├── test_executar.py
│   ├── test_gerar_instancias.py
│   ├── test_hello_world.py
│   ├── test_heuristicas.py
│   ├── test_instancias.py
│   ├── test_interface.py
│   ├── test_interfaces.py
│   ├── test_limite_execucao.py
│   ├── test_no.py
│   └── test_resultado.py
├── .gitignore
├── pytest.ini
├── README.md
├── requirements-experimentos.txt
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

O programa pede o estado inicial (9 dígitos, `0` = espaço vazio, ou `a` para um estado aleatório solucionável) e o algoritmo (BFS, A* com Peças Fora do Lugar, A* com Distância Manhattan ou comparar todos). Estados insolúveis são recusados antes da busca. Exemplo medido no terminal:

```text
Estado inicial (9 dígitos, 0 = vazio; ex: 123456708) ou 'a' para aleatório: 851263074
Escolha uma opção: 4
Resolvendo...
Algoritmo               | Movimentos | Expandidos | Gerados | Fronteira máx. | Tempo (s) | Status   
------------------------+------------+------------+---------+----------------+-----------+----------
BFS                     | 24         | 110003     | 133495  | 23972          | 0.8176    | concluida
A* (PecasForaDoLugar)   | 24         | 11934      | 18499   | 6541           | 0.1192    | concluida
A* (DistanciaManhattan) | 24         | 840        | 1342    | 487            | 0.0077    | concluida
```

Exemplo com estado insolúvel (`123456870`, número ímpar de inversões):

```text
Estado inicial (9 dígitos, 0 = vazio; ex: 123456708) ou 'a' para aleatório: 123456870
Este estado é insolúvel (número ímpar de inversões). Informe outro.
```

### Reprodução dos experimentos

Para gerar os gráficos, instale também `requirements-experimentos.txt` (`matplotlib`):

```bash
pip install -r requirements-experimentos.txt
python -m experimentos.gerar_instancias
python -m experimentos.executar
python -m experimentos.analisar
```

## Testes

```bash
pytest
```

Cobertura atual dos testes unitários (**200 testes** passando via `pytest -q`):

| Arquivo | O que valida |
| --- | --- |
| `test_estado.py` | Validação do tabuleiro, criação a partir de texto, posição vazia, objetivo, igualdade/hash, `__str__`, sucessores, solvabilidade e geração aleatória. |
| `test_heuristicas.py` | Valores calculados à mão, h = 0 no objetivo, dominância h2 ≥ h1 e admissibilidade (h1 ≤ h2 ≤ h*) em todos os 181.440 estados alcançáveis. |
| `test_busca.py` | `resolver()`: insolúvel sem buscar, métricas no `Resultado`, contadores sem acúmulo. |
| `test_busca_largura.py` | Soluções de 1, 2 e N movimentos (até 31), estado inicial = objetivo, validação das ações e métricas. |
| `test_a_estrela.py` | Custo igual ao da BFS, Manhattan expande ≤ Peças Fora do Lugar, injeção de heurísticas, reabertura de nós e casos especiais. |
| `test_limite_execucao.py` | Interrupção por `limite_nos`, preservação do status (`concluida`/`interrompida`/`sem_solucao`) e integridade de métricas. |
| `test_comparador.py` | Mesmas instâncias para todos os algoritmos e forma dos resultados. |
| `test_interface.py` | Leitura e validação do estado, menu, exibição da solução e do comparativo, fluxo de ponta a ponta e `main`. |
| `test_no.py` | Reconstrução do caminho de ações e de estados, custo `g` e caminhos longos. |
| `test_resultado.py` | Valores padrão, tamanho do caminho, fronteira máxima, status e resumo da execução. |
| `test_interfaces.py` | Classes abstratas não instanciáveis, subclasses concretas e reinício dos contadores. |
| `test_instancias.py` | Geração controlada por profundidade ótima e propriedades das instâncias geradas. |
| `test_gerar_instancias.py` | Script de geração de instâncias e formato de `resultados/instancias.csv`. |
| `test_executar.py` | Pipeline de coleta experimental, registro de condições e integridade do CSV bruto. |
| `test_analisar.py` | Agregação de médias, comparação pareada, contagem de interrupções, tabelas e geração dos gráficos. |
| `test_hello_world.py` | Verificação do ambiente (Hello World). |

---

## Cronograma de entregas

| Entrega | Data | Escopo | Status |
| --- | --- | --- | --- |
| 1 | 26/11/2026 | Definição do problema, UML e configuração do repositório | Concluída |
| 2 | 03/12/2026 | Classes base (`Estado`, `No`, `Resultado`) e testes iniciais | Concluída |
| 3 | 10/12/2026 | Implementação de BFS, A*, heurísticas, `Comparador`, interface de terminal e testes ampliados | Concluída |
| 4 | 17/12/2026 | Refatoração, coleta de resultados, relatório e apresentação | Concluída |

---

## Resultados

### Condições experimentais

Os experimentos foram executados em **Python 3.13.5** no **Windows 11** (`Intel64 Family 6 Model 154 Stepping 4`, commit `5cfa1d4`), sobre **105 instâncias solucionáveis** ([`resultados/instancias.csv`](resultados/instancias.csv)):
- **Grupo principal:** 100 instâncias distribuídas uniformemente nas profundidades ótimas **5, 10, 15, 20 e 25** (20 instâncias por faixa).
- **Grupo extremo:** 5 instâncias nas profundidades **30 e 31** (limite máximo do quebra-cabeça de 8 peças).
- **Rodada principal (`limite_nos = 200.000`):** 315 execuções (3 repetições por execução, tempo registrado pela mediana), com **100% de conclusão** (105/105 em cada algoritmo).
- **Rodada com limite reduzido (`limite_nos = 10.000`):** avalia o ponto de ruptura de cada abordagem sob orçamento restrito de memória/nós.

Os dados completos estão em [`resultados/tabelas.md`](resultados/tabelas.md) e nos arquivos CSV em `resultados/`.

### Médias por profundidade (grupo principal)

| Prof. | Algoritmo | Concl. | Expandidos (média ± dp) | Gerados (média) | Fronteira máx. (média) | Tempo (s, média ± dp) | µs/nó | Custo |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 5 | BFS | 20 | 26,1 ± 4,1 | 46,9 | 20,1 | 0,0002 ± 0,0001 | 7,32 | 5,00 |
| 5 | A* (`PecasForaDoLugar`) | 20 | 5,5 ± 0,8 | 12,6 | 7,2 | 0,0001 ± 0,0000 | 14,50 | 5,00 |
| 5 | A* (`DistanciaManhattan`) | 20 | 5,0 ± 0,2 | 11,8 | 6,8 | 0,0001 ± 0,0000 | 14,07 | 5,00 |
| 10 | BFS | 20 | 363,4 ± 69,2 | 595,4 | 231,2 | 0,0023 ± 0,0009 | 6,29 | 10,00 |
| 10 | A* (`PecasForaDoLugar`) | 20 | 32,2 ± 8,8 | 59,0 | 26,7 | 0,0003 ± 0,0001 | 10,26 | 10,00 |
| 10 | A* (`DistanciaManhattan`) | 20 | 13,7 ± 4,4 | 27,4 | 13,8 | 0,0002 ± 0,0001 | 11,95 | 10,00 |
| 15 | BFS | 20 | 4.189,2 ± 500,1 | 6.677,2 | 2.487,2 | 0,0260 ± 0,0052 | 6,21 | 15,00 |
| 15 | A* (`PecasForaDoLugar`) | 20 | 285,5 ± 45,4 | 474,4 | 188,8 | 0,0025 ± 0,0005 | 8,82 | 15,00 |
| 15 | A* (`DistanciaManhattan`) | 20 | 57,6 ± 19,6 | 101,2 | 43,4 | 0,0005 ± 0,0002 | 9,52 | 15,00 |
| 20 | BFS | 20 | 34.429,9 ± 3.219,2 | 49.165,7 | 14.735,2 | 0,4147 ± 0,1458 | 12,05 | 20,00 |
| 20 | A* (`PecasForaDoLugar`) | 20 | 2.317,2 ± 399,8 | 3.734,0 | 1.413,1 | 0,0489 ± 0,0222 | 21,08 | 20,00 |
| 20 | A* (`DistanciaManhattan`) | 20 | 322,6 ± 195,7 | 527,2 | 200,6 | 0,0076 ± 0,0063 | 23,68 | 20,00 |
| 25 | BFS | 20 | 132.296,9 ± 5.614,6 | 151.190,8 | 25.133,8 | 3,0895 ± 1,9862 | 23,35 | 25,00 |
| 25 | A* (`PecasForaDoLugar`) | 20 | 19.809,5 ± 2.091,8 | 29.779,0 | 9.921,9 | 0,7477 ± 0,5339 | 37,74 | 25,00 |
| 25 | A* (`DistanciaManhattan`) | 20 | 853,2 ± 387,6 | 1.370,2 | 508,1 | 0,0313 ± 0,0262 | 36,67 | 25,00 |

### Comparação pareada e instâncias extremas (prof. 30–31)

| Prof. | Instâncias | $h_2 > h_1$ | $h_2 = h_1$ | $h_2 < h_1$ | Razão BFS / $h_1$ | Razão BFS / $h_2$ | Razão $h_1$ / $h_2$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 20 | 0 | 14 | 6 | 4,84 | 5,16 | 1,08 |
| 10 | 20 | 0 | 0 | 20 | 11,82 | 28,85 | 2,45 |
| 15 | 20 | 0 | 0 | 20 | 14,93 | 78,92 | 5,33 |
| 20 | 20 | 0 | 0 | 20 | 15,12 | 148,09 | 9,50 |
| 25 | 20 | 0 | 0 | 20 | 6,73 | 186,75 | 27,49 |

Nas duas instâncias de profundidade máxima **31** (instâncias 101 e 102):
- **BFS:** `181.410` e `181.347` nós expandidos (praticamente todo o espaço alcançável de 181.440 estados), em `3,9438 s` e `2,8326 s`.
- **A* (`PecasForaDoLugar`):** `121.527` e `121.528` nós expandidos, em `5,0210 s` e `4,4349 s`.
- **A* (`DistanciaManhattan`):** apenas **`6.744`** nós expandidos em ambas, em **`0,2639 s`** e **`0,1494 s`**.

### Gráficos comparativos

![Nós expandidos por profundidade](resultados/graficos/nos_expandidos.png)

![Tempo de execução por profundidade](resultados/graficos/tempo.png)

![Tamanho máximo da fronteira por profundidade](resultados/graficos/fronteira.png)

![Tempo de execução vs. nós expandidos](resultados/graficos/tempo_vs_nos.png)

![Execuções com limite reduzido de nós](resultados/graficos/limite_reduzido.png)

### Análise crítica e limitações

1. **Otimalidade confirmada:** os três algoritmos obtiveram exatamente o mesmo custo ótimo em todas as 105 instâncias, validando na prática a admissibilidade das duas heurísticas e o critério de parada do A*.
2. **Poder de poda exponencial da distância de Manhattan ($h_2$):** $h_2$ nunca expandiu mais nós que $h_1$ e venceu em 100% das instâncias a partir da profundidade 10, reduzindo a expansão média em **186,75×** frente à BFS e **27,49×** frente a $h_1$ na profundidade 25.
3. **Custo por nó vs. tempo total:** a BFS tem menor custo unitário por nó em profundidades baixas/médias (`6,21–7,32 µs/nó` até prof. 15) por não usar heap nem calcular heurística. Porém, em profundidades altas a redução exponencial de nós do A* ($h_2$) domina amplamente o tempo. Já uma heurística fraca ($h_1$) pode ser **mais lenta que a BFS** em casos extremos (instâncias 101 e 102: `~4,4–5,0 s` no $h_1$ vs. `~2,8–3,9 s` na BFS), porque paga o custo por nó mais alto ainda expandindo mais de 121 mil nós.
4. **Comportamento sob orçamento restrito (`limite_nos = 10.000`):** a BFS é interrompida em **100%** das instâncias a partir da profundidade 20, e o A* ($h_1$) em **100%** a partir da profundidade 25. Apenas o A* ($h_2$) concluiu **100%** de todas as instâncias (inclusive prof. 30 e 31) dentro do limite de 10.000 nós.
5. **Limitações metodológicas observadas:**
   - **Determinismo:** `nos_expandidos` é determinístico e reproduzível; `tempo_execucao` varia conforme carga de CPU e coletor de lixo (desvio alto na prof. 25).
   - **Comparabilidade de métricas:** `fronteira_maxima` do A* pode superar a da BFS nas extremas (`25.973` vs. `25.136` na instância 101) por manter entradas obsoletas no heap; e `nos_gerados` segue convenções distintas entre BFS e A*.

---

## Integridade acadêmica

O núcleo dos algoritmos de busca e a modelagem do problema serão desenvolvidos integralmente pelo autor. Ferramentas de IA generativa atuam apenas como apoio pontual para consultas conceituais e revisão, em estrita conformidade com as diretrizes do projeto.

## Referências

* RUSSELL, Stuart; NORVIG, Peter. *Inteligência Artificial: Uma Abordagem Moderna*. 4. ed. Rio de Janeiro: Elsevier.