---
id: ia-python-estruturas-compostas
course_id: especialista-ia
title: 'Estruturas de Dados e Comprehensions'
order: 3
description: 'Vá além das variáveis simples! Domine Listas, Dicionários e aprenda a criar coleções de forma ultra-eficiente.'
learning_objectives:
    - 'Manipular Listas (Lists) e Dicionários (Dicts) complexos.'
    - 'Compreender a imutabilidade das Tuplas.'
    - 'Utilizar Conjuntos (Sets) para remover duplicatas.'
    - 'Escrever List e Dict Comprehensions seguindo o padrão Pythonic.'
key_concepts:
    - 'Métodos de Lista'
    - 'Chave-Valor'
    - 'List Comprehension'
    - 'Dict Comprehension'
estimated_time_minutes: 40
---

# Estruturas de Dados e Comprehensions

Na Inteligência Artificial, raramente trabalhamos com um dado isolado. Trabalhamos com **Coleções** de dados: listas de usuários, dicionários de configurações ou conjuntos de palavras únicas.

## 1. Listas e Tuplas (Sequências)

- **Listas `[]`:** São mutáveis (você pode alterar, adicionar e remover itens).
- **Tuplas `()`:** São imutáveis (uma vez criadas, nunca mudam). São ótimas para dados que devem ser protegidos, como coordenadas GPS ou constantes.

```python
# Lista de Notas
notas = [10, 8.5, 9, 7.5]
notas.append(9.5) # Adiciona
notas.remove(7.5) # Remove

# Tupla de Coordenadas
local = (-23.55, -46.63)
```

## 2. Dicionários `{}` (Mapeamentos)

Dicionários guardam informações no formato **Chave: Valor**. É o formato base para quase todas as APIs de IA (conhecido como JSON).

```python
usuario_ia = {
    "nome": "Carlos",
    "nivel": "Especialista",
    "tokens_usados": 4500
}

print(usuario_ia["nome"])
```

## 3. Conjuntos (Sets)

Conjuntos não admitem itens repetidos. Úteis para limpar dados.

```python
palavras = ["ia", "ia", "python", "dados"]
palavras_unicas = set(palavras) # Resutado: {"ia", "python", "dados"}
```

## 4. Comprehensions: O Jeito Pythonico

Comprehensions são formas curtas e poderosas de criar e filtrar coleções em uma única linha.

### List Comprehension

```python
# Tradicional (4 linhas)
quadrados = []
for x in range(1, 6):
    quadrados.append(x**2)

# Comprehension (1 linha!)
quadrados = [x**2 for x in range(1, 6)]
```

### Dict Comprehension

```python
nomes = ["ia", "python", "data"]
tamanho_nomes = {nome: len(nome) for nome in nomes}
# Resultado: {"ia": 2, "python": 6, "data": 4}
```

## Exercício Prático

1. Dada a lista `precos = [100, 250, 400, 50, 10]`, crie uma nova lista chamada `promocao` que contenha apenas os preços maiores que 100, aplicando um desconto de 10% em cada um (Dica: Use List Comprehension).
2. Crie um dicionário com os nomes de 3 linguagens de programação e seus criadores.
3. Use um `set` para descobrir quantas palavras únicas existem na frase: "ia é legal e ia é o futuro".

---

### Resumo do Aprendizado

- Listas são dinâmicas; Tuplas são fixas (segurança).
- Dicionários são fundamentais para lidar com dados de APIs e configurações.
- Sets removem ruído (duplicatas) instantaneamente.
- Comprehensions tornam seu código mais limpo, rápido e "Pythonico".
