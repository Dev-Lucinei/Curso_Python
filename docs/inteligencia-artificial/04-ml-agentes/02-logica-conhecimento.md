---
id: ia-logica-conhecimento
course_id: especialista-ia
title: 'Lógica Formal e Representação do Conhecimento'
order: 2
description: 'Descubra como traduzir o conhecimento humano para a linguagem das máquinas através da lógica simbólica.'
learning_objectives:
    - 'Compreender os fundamentos da Lógica Proposicional e de Primeira Ordem.'
    - 'Diferenciar Raciocínio Dedutivo de Raciocínio Indutivo.'
    - 'Identificar o papel das Ontologias e Grafos de Conhecimento na IA.'
    - 'Explorar como sistemas especialistas utilizam regras SE-ENTÃO.'
key_concepts:
    - 'Lógica Simbólica'
    - 'Dedução vs Indução'
    - 'Sistemas Especialistas'
    - 'Ontologias'
estimated_time_minutes: 30
---

# Lógica Formal e Representação do Conhecimento

Enquanto a Busca (Módulo 4.1) foca em "como chegar lá", a Representação do Conhecimento foca em "o que a IA sabe sobre o mundo".

## 1. IA Simbólica (GOFAI)

Antes do Deep Learning, a IA era baseada em símbolos e regras lógicas. É o que chamamos de _Good Old-Fashioned AI_ (IA Clássica).

- **A premissa:** Se pudermos descrever o mundo em regras lógicas, a máquina pode raciocinar sobre ele.

## 2. Lógica e Raciocínio

Existem duas formas principais da IA processar informações:

### Raciocínio Dedutivo (Do Geral para o Particular)

A partir de fatos conhecidos, chegamos a uma conclusão garantida.

- **Fato 1:** Todo homem é mortal.
- **Fato 2:** Sócrates é homem.
- **Conclusão:** Sócrates é mortal.

### Raciocínio Indutivo (Do Particular para o Geral)

A partir de padrões observados, criamos uma regra provável. É a base do **Machine Learning**.

- **Observação:** O sol nasceu hoje, ontem e anteontem.
- **Conclusão provável:** O sol nasce todos os dias.

## 3. Sistemas Especialistas

São programas que imitam a tomada de decisão de um especialista humano (ex: um médico ou engenheiro). Eles usam uma **Base de Conhecimento** e um **Motor de Interferência**.

- **Regra:** SE (Paciente tem febre) E (Manchas vermelhas) ENTÃO (Possibilidade de Sarampo).

## 4. Ontologias e Grafos de Conhecimento

Uma ontologia é um "dicionário inteligente" que define as relações entre as coisas.

- **Exemplo:** "Python" é uma "Linguagem", que é um "Software", que é criado por "Humanos".

Os **Grafos de Conhecimento** (como o do Google) conectam bilhões de fatos para que a IA entenda o contexto ("Manga" pode ser uma fruta ou uma peça de roupa).

## Exercício de Reflexão

1. Um robô aspirador que "sabe" que não deve cair da escada está usando lógica dedutiva ou um padrão aprendido?
2. Como você criaria uma regra "SE-ENTÃO" para uma IA que decide se um e-mail é urgente?

---

### Resumo do Aprendizado

- Lógica Proposicional é o alicerce do raciocínio computacional.
- Dedução foca na certeza; Indução foca em padrões e probabilidades.
- Sistemas Especialistas automatizam o conhecimento técnico humano.
- Grafos de Conhecimento dão "contexto" e significado para os dados da IA.
