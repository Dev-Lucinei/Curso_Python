---
id: ia-busca-estados
course_id: especialista-ia
title: 'Espaço de Estados e Algoritmos de Busca'
order: 1
description: 'Entenda como as IAs tomam decisões complexas explorando labirintos de possibilidades.'
learning_objectives:
    - 'Definir o conceito de Espaço de Estados.'
    - 'Identificar o estado inicial, objetivo e operadores de transição.'
    - 'Diferenciar busca cega (BFS/DFS) de busca heurística (A*).'
    - 'Compreender como o GPS e o Deep Blue (Xadrez) utilizam estes conceitos.'
key_concepts:
    - 'Estado Inicial'
    - 'Estado Objetivo'
    - 'BFS (Busca em Largura)'
    - 'DFS (Busca em Profundidade)'
    - 'Heurística'
estimated_time_minutes: 35
---

# Espaço de Estados e Algoritmos de Busca

Antes das Redes Neurais dominarem o mundo, a IA era focada em "Busca". Quando você usa um GPS ou joga contra um computador no Xadrez, você está interagindo com algoritmos de busca.

## 1. O que é o Espaço de Estados?

Imagine um labirinto ou um tabuleiro de xadrez. Cada posição possível é um **Estado**. O conjunto de todas as posições possíveis é o **Espaço de Estados**.

**Componentes da Busca:**

- **Estado Inicial:** Onde começamos (ex: sua localização atual no GPS).
- **Operadores:** As ações possíveis (ex: "virar à esquerda", "mover peão").
- **Teste de Objetivo:** Como sabemos que chegamos? (ex: o destino final).

## 2. Busca Cega (Uninformed Search)

A IA não tem ideia de quão perto está do objetivo, ela apenas testa todas as possibilidades.

- **BFS (Busca em Largura):** Testa todos os vizinhos próximos antes de ir mais longe. Garante o caminho mais curto, mas gasta muita memória.
- **DFS (Busca em Profundidade):** Segue um caminho até o fim antes de voltar e tentar outro. Gasta menos memória, mas pode se perder em caminhos infinitos.

## 3. Busca Heurística: O "Palpite" Inteligente

IA moderna usa **Heurísticas** (uma estimativa) para decidir qual caminho parece mais promissor.

- **Algoritmo A\* (A-Estrela):** É a base do Google Maps. Ele combina a distância já percorrida com uma "estimativa" da distância que falta (a heurística).

## 4. O Exemplo do Xadrez

No xadrez, o número de estados é maior que o número de átomos no universo! A IA não consegue olhar todas as jogadas. Ela usa:

1. **Poda Alfa-Beta:** Descarta caminhos que já se provaram ruins.
2. **Função de Avaliação:** Atribui pontos para as peças (Peão=1, Rainha=9) para decidir se um estado é "bom" ou "ruim".

## Exercício de Reflexão

1. No jogo da velha (Tic-Tac-Toe), o espaço de estados é grande ou pequeno? Uma busca cega conseguiria resolvê-lo?
2. Ao planejar uma rota de entrega, qual heurística você usaria para ajudar o algoritmo? (Ex: distância em linha reta?).

---

### Resumo do Aprendizado

- O Espaço de Estados é o mapa de todas as decisões possíveis.
- Busca Cega é exaustiva; Busca Heurística é focada e inteligente.
- Algoritmos como A\* e Poda Alfa-Beta permitem que a IA resolva problemas impossíveis para humanos em tempo recorde.
