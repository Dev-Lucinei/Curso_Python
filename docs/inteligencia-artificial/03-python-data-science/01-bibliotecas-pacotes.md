---
id: ia-python-bibliotecas
course_id: especialista-ia
title: 'Bibliotecas, Pacotes e Built-ins'
order: 1
description: 'Aprenda a utilizar o vasto ecossistema do Python através de bibliotecas e funções integradas.'
learning_objectives:
    - 'Identificar e utilizar as principais Built-in Functions do Python.'
    - 'Compreender a diferença entre bibliotecas e pacotes.'
    - 'Importar e utilizar módulos externos usando import e as.'
    - 'Explorar o gerenciador de pacotes pip.'
key_concepts:
    - 'Built-in Functions'
    - 'Standard Library'
    - 'PIP'
    - 'Importação de Módulos'
estimated_time_minutes: 25
---

# Bibliotecas, Pacotes e Built-ins: O Ecossistema Python

Uma das maiores forças do Python é sua enorme comunidade e as milhares de ferramentas prontas para uso. Você não precisa "reinventar a roda" para cada projeto de IA.

## 1. Built-in Functions (Funções Integradas)

São funções que já vêm "dentro" do Python e estão sempre disponíveis.

- `print()`: Exibe dados no console.
- `len()`: Conta o número de itens (em textos ou listas).
- `type()`: Revela o tipo de uma variável.
- `int()`, `float()`, `str()`: Convertem tipos de dados.
- `input()`: Recebe dados do usuário.

## 2. Bibliotecas e Pacotes

- **Módulo:** Um arquivo `.py` com códigos que você pode reutilizar.
- **Biblioteca/Pacote:** Uma coleção de módulos organizados para resolver um problema (ex: `math` para matemática, `random` para aleatoriedade).

### Como importar ferramentas:

```python
# Importando a biblioteca inteira
import math
print(math.sqrt(25)) # Saída: 5.0

# Importando apenas o necessário (economiza memória)
from random import randint
print(randint(1, 10)) # Gera um número entre 1 e 10

# Usando um apelido (alias) - Padrão em Data Science
import pandas as pd
import numpy as np
```

## 3. PIP: O Instalador de Pacotes

Para usar bibliotecas famosas como o `pandas` ou a biblioteca da `openai`, você usa o terminal.

```bash
# No terminal
pip install pandas
pip install openai
```

## 4. Bibliotecas Essenciais para IA (Standard Library)

- `os`: Para interagir com o sistema operacional (pastas, arquivos).
- `datetime`: Para lidar com datas e horários.
- `json`: Para ler e escrever dados estruturados.
- `random`: Essencial para algoritmos de busca e jogos.

## Exercício Prático no Google Colab

1. Importe a biblioteca `datetime`.
2. Use `datetime.datetime.now()` para exibir a data e hora exata do seu computador.
3. Importe a biblioteca `math` e calcule a raiz quadrada de 144.

---

### Resumo do Aprendizado

- Built-ins são ferramentas nativas e imediatas.
- Bibliotecas permitem expandir as capacidades do Python sem escrever tudo do zero.
- `import` é a porta de entrada para o ecossistema.
- O `pip` é o seu melhor amigo para baixar novas ferramentas na internet.
