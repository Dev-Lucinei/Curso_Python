---
id: ia-python-funcoes-custom
course_id: especialista-ia
title: 'Funções Personalizadas e Escopo'
order: 2
description: 'Aprenda a criar suas próprias ferramentas e a organizar a lógica do seu código de forma modular e eficiente.'
learning_objectives:
    - 'Definir funções usando o comando def.'
    - 'Diferenciar entre parâmetros e argumentos.'
    - 'Compreender o escopo de variáveis: Local vs. Global.'
    - 'Identificar casos de uso para funções anônimas (Lambdas).'
key_concepts:
    - 'def'
    - 'return'
    - 'Escopo'
    - 'Lambda'
estimated_time_minutes: 35
---

# Funções Personalizadas: Criando suas Ferramentas

Se as built-ins são as ferramentas de uma caixa, as funções personalizadas são os robôs que você constrói para automatizar um trabalho específico.

## 1. Definindo uma Função (`def`)

Usamos a palavra-chave `def` (do inglês _define_) para criar um bloco de código que só é executado quando chamado.

```python
# Definindo a função
def calcular_area_circulo(raio):
    pi = 3.14159
    area = pi * (raio ** 2)
    return area

# Chamando a função
resultado = calcular_area_circulo(5)
print(f"A área é: {resultado:.2f}")
```

### Componentes:

- **Parâmetros:** São os nomes colocados entre parênteses (`raio`).
- **Corpo:** O código indentado que faz o trabalho.
- **Return:** A saída da função. Sem ele, a função retorna `None`.

## 2. Escopo de Variáveis (A Lei da Vizinhança)

- **Escopo Local:** Variáveis criadas dentro de uma função só existem lá dentro.
- **Escopo Global:** Variáveis criadas fora das funções podem ser lidas por qualquer pessoa, mas alterá-las dentro de uma função requer cuidado.

```python
ia_nome = "Gemini" # Global

def mostrar_ia():
    versao = "1.5" # Local
    print(f"IA: {ia_nome}, Versão: {versao}")

mostrar_ia()
# print(versao) # Erro! versao não existe fora da função.
```

## 3. Funções Anônimas (Lambdas)

São funções de uma linha só, usadas para tarefas rápidas e passageiras.

```python
# Sintaxe: lambda argumentos: expressao
dobro = lambda x: x * 2

print(dobro(10)) # Saída: 20
```

> **💡 IA e Lambdas:** Usamos muito lambdas em bibliotecas como o `Pandas` para aplicar limpezas de dados rápidas em milhares de linhas de uma vez.

## Exercício Prático

1. Crie uma função chamada `converter_celsius` que receba uma temperatura em Fahrenheit e retorne o valor em Celsius. (Fórmula: `C = (F - 32) * 5/9`).
2. Crie uma função que receba uma frase e retorne o número de palavras nela (use o método `.split()`).
3. Tente criar um lambda que retorne o quadrado de um número.

---

### Resumo do Aprendizado

- `def` cria blocos de código reutilizáveis.
- `return` envia o resultado de volta para quem chamou.
- Variáveis locais "morrem" quando a função termina.
- Lambdas são atalhos para funções simples e diretas.
