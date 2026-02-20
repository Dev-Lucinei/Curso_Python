---
id: ia-python-excecoes
course_id: especialista-ia
title: 'Tratamento de Erros e Exceções'
order: 4
description: 'Não deixe seu código quebrar! Aprenda a prever falhas e a criar programas robustos usando try/except.'
learning_objectives:
    - 'Diferenciar Erros de Sintaxe de Exceções.'
    - 'Identificar exceções comuns: ValueError, TypeError, ZeroDivisionError.'
    - 'Implementar blocos try, except e finally.'
    - 'Criar mensagens de erro amigáveis para o usuário.'
key_concepts:
    - 'Exceção'
    - 'Try/Except'
    - 'Finally'
    - 'Raise'
estimated_time_minutes: 30
---

# Tratamento de Erros e Exceções

Na Módulo 1, vimos que existem erros de sintaxe, lógica e runtime. Agora, vamos aprender a ferramenta técnica do Python para lidar com os erros de **Runtime** (Tempo de Execução).

## 1. O que é uma Exceção?

Uma exceção é uma "falha controlada". O programa para porque encontrou algo que não sabe resolver, como tentar abrir um arquivo que não existe ou dividir um número por zero.

### Exceções Comuns no Python:

- `ValueError`: Valor incompatível (ex: tentar converter "IA" para número).
- `TypeError`: Tipo incompatível (ex: somar um número com um texto).
- `KeyError`: Chave não encontrada em um dicionário.
- `IndexError`: Índice inexistente em uma lista.

## 2. O Bloco `try...except`

Em vez do programa travar e exibir um erro técnico feio para o usuário, nós "tentamos" (`try`) executar o código e "capturamos" (`except`) o erro se ele ocorrer.

```python
try:
    num = int(input("Digite um divisor: "))
    print(10 / num)
except ZeroDivisionError:
    print("Erro: Não existe divisão por zero!")
except ValueError:
    print("Erro: Você deve digitar um número inteiro!")
except Exception as e:
    print(f"Ocorreu um erro inesperado: {e}")
```

## 3. Os blocos `else` e `finally`

- **`else`:** Executado apenas se **não** houver erro no `try`.
- **`finally`:** Executado **sempre**, havendo erro ou não. Usado para "limpar" a bagunça (fechar conexões, deletar arquivos temporários).

```python
try:
    arquivo = open("dados.txt", "r")
    # faz algo
except FileNotFoundError:
    print("Arquivo não encontrado.")
finally:
    print("Encerrando operação de arquivo.")
    # arquivo.close()
```

## 4. Disparando Erros (`raise`)

Você também pode forçar um erro se uma condição de negócio não for atendida:

```python
idade = -5
if idade < 0:
    raise ValueError("A idade não pode ser negativa!")
```

## Exercício Prático

1. Crie um dicionário chamado `estoque = {"ia": 10, "python": 5}`.
2. Peça ao usuário para digitar o nome de um produto.
3. Use `try...except` para tratar o erro caso o produto não exista no dicionário (`KeyError`).
4. Peça ao usuário sua idade e trate o erro caso ele digite letras em vez de números (`ValueError`).

---

### Resumo do Aprendizado

- Exceções são eventos que interrompem o fluxo do código.
- `try` envolve o código perigoso; `except` trata a falha.
- `finally` é o bloco de "limpeza" obrigatório.
- `raise` permite que você crie suas próprias regras de erro.
