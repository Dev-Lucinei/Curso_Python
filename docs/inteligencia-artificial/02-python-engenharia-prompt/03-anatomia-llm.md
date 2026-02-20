---
id: ia-anatomia-llm
course_id: especialista-ia
title: 'Anatomia de um LLM: Tokens e Probabilidades'
order: 3
description: 'Abra a caixa preta das IAs! Entenda o que são tokens e como modelos de linguagem prevêem a próxima palavra.'
learning_objectives:
    - 'Explicar o conceito de token e por que as IAs não leem letras.'
    - 'Diferenciar tokenização de palavras e caracteres.'
    - 'Compreender o cálculo de probabilidade na geração de texto.'
    - 'Identificar como a temperatura afeta a criatividade da IA.'
key_concepts:
    - 'Tokens'
    - 'Tokenização'
    - 'Predição de Próximo Token'
    - 'Temperatura'
estimated_time_minutes: 30
---

# Anatomia de um LLM: Por trás da Magia

Muitos acham que a IA entende o significado das palavras como um humano. Na verdade, ela é uma **calculadora de probabilidades estatísticas** extremamente sofisticada.

## 1. O que são Tokens?

As IAs (LLMs) não processam palavras ou letras diretamente. Elas quebram o texto em pequenos pedaços chamados **Tokens**.

- Um token pode ser uma palavra inteira (`gato`), um sufixo (`mente`), ou apenas um caractere especial (`!`).
- **Regra de ouro:** ~1.000 tokens equivalem a aproximadamente 750 palavras em inglês.

### Por que usar Tokens?

1. **Eficiência:** Reduz o tamanho do vocabulário que a IA precisa aprender.
2. **Compressão:** Permite representar conceitos complexos com menos recursos.

## 2. O Processo de Tokenização

Existem diferentes formas de quebrar um texto em tokens:

- **Por Palavra:** Falha com palavras novas ou erros de digitação.
- **Por Caractere:** Gera sequências longas demais e perde o sentido semântico.
- **Subword (BPE):** O padrão atual! Quebra palavras raras em pedaços comuns (ex: `inconstitucionalmente` vira `in-const-it-ucional-mente`).

> **💡 Dica:** Você pode visualizar isso usando o [Tokenizer da OpenAI](https://platform.openai.com/tokenizer).

## 3. Predição de Próximo Token

A única tarefa de um LLM é: **"Dado o texto anterior, qual é o próximo token mais provável?"**.

**Exemplo:**
"O céu hoje está azul e..."

- IA calcula: `ensolarado` (40%), `bonito` (20%), `triste` (5%), `pizza` (0.01%).

A IA escolhe um desses tokens e repete o processo até terminar a frase.

## 4. O Parâmetro da Temperatura

Você pode controlar o quão "ousada" ou "conservadora" a IA é na escolha do próximo token:

- **Temperatura 0 (Fria):** A IA sempre escolhe o token mais provável. É determinística e ótima para tarefas técnicas ou fatos.
- **Temperatura 1 (Quente):** A IA arrisca mais nos tokens menos prováveis. Ótima para poesias, contos e escrita criativa.

## Exercício de Reflexão

1. Se você pedir para a IA contar quantas vezes a letra "r" aparece na palavra "strawberry" e ela errar, isso tem a ver com tokens? (Dica: A palavra é um único token para muitas IAs).
2. Em um chatbot de suporte técnico, você usaria uma temperatura alta ou baixa? Por quê?

---

### Resumo do Aprendizado

- Tokens são a unidade de medida das IAs.
- Tokenização Subword é o equilíbrio ideal entre flexibilidade e sentido.
- IAs são motores de probabilidade: elas prevêem o próximo pedaço do texto.
- Temperatura controla o nível de aleatoriedade/criatividade da resposta.
