# Tabelas do experimento


## Condições da execução principal

- **data_hora:** 2026-12-15T17:08:55
- **python:** 3.13.5
- **sistema:** Windows-11-10.0.26300-SP0
- **processador:** Intel64 Family 6 Model 154 Stepping 4, GenuineIntel
- **limite_nos:** 200000
- **repeticoes:** 3
- **por_celula:** None
- **instancias_arquivo:** resultados\instancias.csv
- **instancias_sha256:** 7d8a9ef9c3399cdbe60b5cbf338a769d1bb2737f8709579cff3c487cf8fe0f85
- **commit:** 5cfa1d4
- **arvore_limpa:** False

## Integridade

- 315 execuções no total.
- A* (DistanciaManhattan): 105 concluida
- A* (PecasForaDoLugar): 105 concluida
- BFS: 105 concluida
- Grupo extremo: 5 instâncias
- Grupo principal: 100 instâncias

## Médias por profundidade (grupo principal; somente execuções concluídas)

| Prof. | Algoritmo | Concl. | Interr. | Expandidos (média) | Desvio | Gerados (média) | Fronteira máx. (média) | Tempo (s, média) | Desvio (s) | Variação entre repetições | µs por nó expandido | Custo (média) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | BFS | 20 | 0 | 26,1 | 4,1 | 46,9 | 20,1 | 0,0002 | 0,0001 | 0,65 | 7,32 | 5,00 |
| 5 | A* (PecasForaDoLugar) | 20 | 0 | 5,5 | 0,8 | 12,6 | 7,2 | 0,0001 | 0,0000 | 0,44 | 14,50 | 5,00 |
| 5 | A* (DistanciaManhattan) | 20 | 0 | 5,0 | 0,2 | 11,8 | 6,8 | 0,0001 | 0,0000 | 0,38 | 14,07 | 5,00 |
| 10 | BFS | 20 | 0 | 363,4 | 69,2 | 595,4 | 231,2 | 0,0023 | 0,0009 | 0,61 | 6,29 | 10,00 |
| 10 | A* (PecasForaDoLugar) | 20 | 0 | 32,2 | 8,8 | 59,0 | 26,7 | 0,0003 | 0,0001 | 0,52 | 10,26 | 10,00 |
| 10 | A* (DistanciaManhattan) | 20 | 0 | 13,7 | 4,4 | 27,4 | 13,8 | 0,0002 | 0,0001 | 0,47 | 11,95 | 10,00 |
| 15 | BFS | 20 | 0 | 4.189,2 | 500,1 | 6.677,2 | 2.487,2 | 0,0260 | 0,0052 | 0,27 | 6,21 | 15,00 |
| 15 | A* (PecasForaDoLugar) | 20 | 0 | 285,5 | 45,4 | 474,4 | 188,8 | 0,0025 | 0,0005 | 0,29 | 8,82 | 15,00 |
| 15 | A* (DistanciaManhattan) | 20 | 0 | 57,6 | 19,6 | 101,2 | 43,4 | 0,0005 | 0,0002 | 0,52 | 9,52 | 15,00 |
| 20 | BFS | 20 | 0 | 34.429,9 | 3.219,2 | 49.165,7 | 14.735,2 | 0,4147 | 0,1458 | 0,52 | 12,05 | 20,00 |
| 20 | A* (PecasForaDoLugar) | 20 | 0 | 2.317,2 | 399,8 | 3.734,0 | 1.413,1 | 0,0489 | 0,0222 | 0,78 | 21,08 | 20,00 |
| 20 | A* (DistanciaManhattan) | 20 | 0 | 322,6 | 195,7 | 527,2 | 200,6 | 0,0076 | 0,0063 | 0,82 | 23,68 | 20,00 |
| 25 | BFS | 20 | 0 | 132.296,9 | 5.614,6 | 151.190,8 | 25.133,8 | 3,0895 | 1,9862 | 0,51 | 23,35 | 25,00 |
| 25 | A* (PecasForaDoLugar) | 20 | 0 | 19.809,5 | 2.091,8 | 29.779,0 | 9.921,9 | 0,7477 | 0,5339 | 0,86 | 37,74 | 25,00 |
| 25 | A* (DistanciaManhattan) | 20 | 0 | 853,2 | 387,6 | 1.370,2 | 508,1 | 0,0313 | 0,0262 | 1,28 | 36,67 | 25,00 |

## Comparação pareada de nós expandidos (grupo principal)

| Prof. | Instâncias | h2 > h1 | h2 = h1 | h2 < h1 | BFS / h1 | BFS / h2 | h1 / h2 |
|---|---|---|---|---|---|---|---|
| 5 | 20 | 0 | 14 | 6 | 4,84 | 5,16 | 1,08 |
| 10 | 20 | 0 | 0 | 20 | 11,82 | 28,85 | 2,45 |
| 15 | 20 | 0 | 0 | 20 | 14,93 | 78,92 | 5,33 |
| 20 | 20 | 0 | 0 | 20 | 15,12 | 148,09 | 9,50 |
| 25 | 20 | 0 | 0 | 20 | 6,73 | 186,75 | 27,49 |

## Instâncias extremas

| Instância | Prof. | Algoritmo | Status | Custo | Expandidos | Gerados | Fronteira máx. | Tempo (s) |
|---|---|---|---|---|---|---|---|---|
| 101 | 31 | BFS | concluida | 31 | 181.410 | 181.440 | 25.136 | 3,9438 |
| 101 | 31 | A* (PecasForaDoLugar) | concluida | 31 | 121.527 | 146.153 | 25.973 | 5,0210 |
| 101 | 31 | A* (DistanciaManhattan) | concluida | 31 | 6.744 | 10.398 | 3.551 | 0,2639 |
| 102 | 31 | BFS | concluida | 31 | 181.347 | 181.439 | 25.134 | 2,8326 |
| 102 | 31 | A* (PecasForaDoLugar) | concluida | 31 | 121.528 | 146.155 | 25.973 | 4,4349 |
| 102 | 31 | A* (DistanciaManhattan) | concluida | 31 | 6.744 | 10.396 | 3.549 | 0,1494 |
| 103 | 30 | BFS | concluida | 30 | 181.191 | 181.438 | 24.049 | 2,8029 |
| 103 | 30 | A* (PecasForaDoLugar) | concluida | 30 | 93.293 | 119.184 | 25.361 | 2,9477 |
| 103 | 30 | A* (DistanciaManhattan) | concluida | 30 | 2.821 | 4.362 | 1.517 | 0,0946 |
| 104 | 30 | BFS | concluida | 30 | 180.873 | 181.370 | 24.048 | 2,4222 |
| 104 | 30 | A* (PecasForaDoLugar) | concluida | 30 | 102.532 | 129.304 | 26.190 | 3,0180 |
| 104 | 30 | A* (DistanciaManhattan) | concluida | 30 | 3.021 | 4.700 | 1.656 | 0,0663 |
| 105 | 30 | BFS | concluida | 30 | 180.701 | 181.315 | 24.048 | 2,6243 |
| 105 | 30 | A* (PecasForaDoLugar) | concluida | 30 | 92.584 | 117.853 | 24.890 | 2,5395 |
| 105 | 30 | A* (DistanciaManhattan) | concluida | 30 | 3.995 | 6.206 | 2.175 | 0,0989 |

## Rodada com limite reduzido (somente contagens; sem médias)

- **data_hora:** 2026-12-15T17:10:36
- **python:** 3.13.5
- **sistema:** Windows-11-10.0.26300-SP0
- **processador:** Intel64 Family 6 Model 154 Stepping 4, GenuineIntel
- **limite_nos:** 10000
- **repeticoes:** 3
- **por_celula:** None
- **instancias_arquivo:** resultados\instancias.csv
- **instancias_sha256:** 7d8a9ef9c3399cdbe60b5cbf338a769d1bb2737f8709579cff3c487cf8fe0f85
- **commit:** 5cfa1d4
- **arvore_limpa:** False

| Prof. | Algoritmo | Total | Concl. | Interr. | % interr. |
|---|---|---|---|---|---|
| 5 | BFS | 20 | 20 | 0 | 0 |
| 5 | A* (PecasForaDoLugar) | 20 | 20 | 0 | 0 |
| 5 | A* (DistanciaManhattan) | 20 | 20 | 0 | 0 |
| 10 | BFS | 20 | 20 | 0 | 0 |
| 10 | A* (PecasForaDoLugar) | 20 | 20 | 0 | 0 |
| 10 | A* (DistanciaManhattan) | 20 | 20 | 0 | 0 |
| 15 | BFS | 20 | 20 | 0 | 0 |
| 15 | A* (PecasForaDoLugar) | 20 | 20 | 0 | 0 |
| 15 | A* (DistanciaManhattan) | 20 | 20 | 0 | 0 |
| 20 | BFS | 20 | 0 | 20 | 100 |
| 20 | A* (PecasForaDoLugar) | 20 | 20 | 0 | 0 |
| 20 | A* (DistanciaManhattan) | 20 | 20 | 0 | 0 |
| 25 | BFS | 20 | 0 | 20 | 100 |
| 25 | A* (PecasForaDoLugar) | 20 | 0 | 20 | 100 |
| 25 | A* (DistanciaManhattan) | 20 | 20 | 0 | 0 |
| 30 | BFS | 3 | 0 | 3 | 100 |
| 30 | A* (PecasForaDoLugar) | 3 | 0 | 3 | 100 |
| 30 | A* (DistanciaManhattan) | 3 | 3 | 0 | 0 |
| 31 | BFS | 2 | 0 | 2 | 100 |
| 31 | A* (PecasForaDoLugar) | 2 | 0 | 2 | 100 |
| 31 | A* (DistanciaManhattan) | 2 | 2 | 0 | 0 |
