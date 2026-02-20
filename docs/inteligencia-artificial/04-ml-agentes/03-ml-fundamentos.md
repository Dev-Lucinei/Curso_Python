---
id: ia-ml-fundamentos
course_id: especialista-ia
title: 'Fundamentos de Machine Learning'
order: 3
description: 'Entenda como as máquinas aprendem a partir de dados e a diferença entre os principais estilos de aprendizado.'
learning_objectives:
    - 'Definir o que é Machine Learning segundo Arthur Samuel.'
    - 'Diferenciar Aprendizado Supervisionado de Não Supervisionado.'
    - 'Identificar problemas de Classificação vs. Regressão.'
    - 'Compreender o conceito de Clustering (Agrupamento).'
key_concepts:
    - 'Dados de Treino vs Teste'
    - 'Supervisionado'
    - 'Não Supervisionado'
    - 'Labels (Rótulos)'
estimated_time_minutes: 35
---

# Fundamentos de Machine Learning (ML)

Machine Learning é o campo de estudo que dá às máquinas a habilidade de aprender sem serem explicitamente programadas. Em vez de regras "SE-ENTÃO", usamos **Dados**.

## 1. O Paradigma do Aprendizado

- **Programação Tradicional:** Dados + Regras -> Resultados.
- **Machine Learning:** Dados + Resultados -> Regras.

## 2. Aprendizado Supervisionado (Com "Professor")

Neste modelo, fornecemos à IA dados que já têm a **resposta correta** (chamada de **Label** ou Rótulo).

### Classificação (Categorias)

A IA tenta prever a qual categoria algo pertence.

- **Exemplo:** "Este e-mail é Spam ou Não Spam?", "Esta imagem é um gato ou um cachorro?".

### Regressão (Números)

A IA tenta prever um valor numérico contínuo.

- **Exemplo:** "Qual será o preço desta casa baseado no tamanho?", "Quantas vendas teremos amanhã?".

## 3. Aprendizado Não Supervisionado (Descoberta)

Aqui, a IA recebe dados **sem rótulos**. Ela deve encontrar padrões e estruturas por conta própria.

### Clustering (Agrupamento)

A IA agrupa itens semelhantes sem saber o que eles são.

- **Exemplo:** Agrupar clientes de um e-commerce em "Perfis de Compra" (ex: Econômicos, Gastadores, Tecnológicos).

### Redução de Dimensionalidade

Simplificar dados complexos mantendo o que é importante.

## 4. O Fluxo de Trabalho (Pipeline)

Para treinar qualquer modelo, dividimos nossos dados:

1. **Dados de Treino (80%):** Onde a IA estuda e aprende os padrões.
2. **Dados de Teste (20%):** Onde verificamos se a IA realmente aprendeu ou se apenas decorou.

> **⚠️ O Perigo do Overfitting:** É quando a IA "decora" os dados de treino tão bem que não consegue lidar com nada novo. É como um aluno que decora o gabarito mas não entende a matéria.

## Exercício Prático de Fixação

1. Classifique os problemas abaixo como Supervisionado ou Não Supervisionado:
    - Prever o preço de uma ação na bolsa: \***\*\_\_\*\***
    - Identificar rostos em uma foto (sem nomes): \***\*\_\_\*\***
    - Filtrar comentários tóxicos em uma rede social: \***\*\_\_\*\***
2. Qual a diferença entre Classificação e Regressão?

---

### Resumo do Aprendizado

- ML troca regras manuais por padrões aprendidos em dados.
- Supervisionado usa rótulos (Labels) para ensinar a IA.
- Não Supervisionado encontra grupos (Clusters) escondidos nos dados.
- Treinar e Testar são as duas pernas de qualquer projeto de ML.
