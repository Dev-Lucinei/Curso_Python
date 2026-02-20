---
id: ia-python-variaveis
course_id: especialista-ia
title: 'Variáveis, Tipos de Dados e Operadores'
order: 1
description: 'A base da programação em Python: como armazenar informações e realizar cálculos básicos.'
learning_objectives:
    - 'Declarar variáveis seguindo as boas práticas do Python.'
    - 'Identificar e utilizar tipos básicos: int, float, str, bool.'
    - 'Realizar operações aritméticas e de comparação.'
    - 'Compreender a tipagem dinâmica do Python.'
key_concepts:
    - 'Variáveis'
    - 'Tipos Dinâmicos'
    - 'Operadores Aritméticos'
    - 'F-strings'
estimated_time_minutes: 30
---

# Variáveis, Tipos de Dados e Operadores

Se o pensamento computacional é a planta de uma casa, o Python é o tijolo e o cimento. Começaremos entendendo como o Python armazena e manipula informações.

## 1. O que são Variáveis?

Uma variável é um espaço na memória do computador onde guardamos um valor e damos a ele um nome. No Python, não precisamos dizer "o tipo" da variável; ele descobre sozinho (**Tipagem Dinâmica**).

```python
# Declarando variáveis
nome_da_ia = "Gemini"
versao = 1.5
esta_ativa = True
tentativas = 10
```

### Boas Práticas (PEP 8):

- Use nomes descritivos em minúsculo: `salario_atual` em vez de `s`.
- Use sublinhado (snake_case) para separar palavras.

## 2. Tipos de Dados Básicos

| Tipo      | Nome      | Descrição                          | Exemplo            |
| :-------- | :-------- | :--------------------------------- | :----------------- |
| **int**   | Inteiro   | Números sem casas decimais         | `42`, `-5`         |
| **float** | Flutuante | Números com casas decimais         | `3.14`, `10.0`     |
| **str**   | String    | Textos (sempre entre aspas)        | `"Olá"`, `'Mundo'` |
| **bool**  | Booleano  | Valores lógicos (Verdadeiro/Falso) | `True`, `False`    |

## 3. Operadores Aritméticos

Python funciona como uma calculadora potente:

- `+` (Adição)
- `-` (Subtração)
- `*` (Multiplicação)
- `/` (Divisão)
- `//` (Divisão Inteira - ignora o resto)
- `%` (Módulo - pega apenas o resto)
- `**` (Exponenciação)

## 4. Manipulando Textos com F-strings

Para exibir variáveis dentro de um texto de forma elegante, usamos as **f-strings**:

```python
nome = "Lucinei"
objetivo = "Especialista em IA"
print(f"Olá {nome}, seu objetivo é se tornar um {objetivo}!")
```

## Operadores de Comparação

Usados para tomar decisões (retornam sempre um Booleano):

- `==` (Igual a)
- `!=` (Diferente de)
- `>` (Maior que)
- `<` (Menor que)
- `>=` (Maior ou igual)
- `<=` (Menor ou igual)

## Exercício Prático no Google Colab

1. Crie uma variável chamada `token_custo` com o valor `0.00002`.
2. Crie uma variável `quantidade_tokens` com o valor `1500`.
3. Calcule o custo total da requisição e exiba o resultado usando uma f-string formatada: `f"O custo total é: R${custo}"`.

---

### Resumo do Aprendizado

- Variáveis guardam dados e têm nomes amigáveis.
- Python é dinâmico: ele entende o tipo do dado automaticamente.
- Operadores permitem cálculos e comparações fundamentais.
- F-strings facilitam a exibição de resultados dinâmicos.
