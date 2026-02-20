---
id: ia-lab-ml-classificacao
course_id: especialista-ia
title: 'LAB 4: Treinando seu Primeiro Modelo de ML'
order: 5
description: 'Saia da teoria e coloque a mão na massa! Use o Scikit-Learn para treinar uma IA que classifica flores automaticamente.'
learning_objectives:
    - 'Carregar um dataset clássico (Iris Dataset).'
    - 'Dividir dados em conjuntos de Treino e Teste.'
    - 'Treinar um modelo de Árvore de Decisão.'
    - 'Avaliar a precisão da IA.'
key_concepts:
    - 'Scikit-Learn'
    - 'Decision Tree'
    - 'Train-Test Split'
    - 'Accuracy Score'
estimated_time_minutes: 50
---

# LAB 4: Treinando seu Primeiro Modelo de ML

Escrever regras manuais para identificar uma flor é difícil. Hoje, vamos deixar que a máquina aprenda essas regras sozinha usando o **Scikit-Learn**, a biblioteca mais famosa de ML do mundo.

## Passo 1: Preparando as Ferramentas

No Google Colab, vamos importar o que precisamos. O Scikit-Learn já vem instalado no Colab por padrão!

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score
```

## Passo 2: Carregando os Dados (IRIS Dataset)

O dataset Iris contém medidas de 150 flores de 3 espécies diferentes.

```python
# Carregando os dados
iris = load_iris()
X = iris.data  # Características (comprimento/largura da pétala)
y = iris.target # Rótulo (A espécie da flor)

print(f"Características: {iris.feature_names}")
print(f"Espécies: {iris.target_names}")
```

## Passo 3: Dividindo Treino e Teste

Não podemos testar a IA com os mesmos dados que ela usou para estudar.

```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Treinaremos com {len(X_train)} flores e testaremos com {len(X_test)}.")
```

## Passo 4: Treinando a IA

Vamos usar um algoritmo chamado **Árvore de Decisão** (Decision Tree).

```python
# 1. Criar o modelo
modelo = DecisionTreeClassifier()

# 2. Treinar (Ajustar os pesos/regras)
modelo.fit(X_train, y_train)

# 3. Fazer previsões com os dados de teste
previsoes = modelo.predict(X_test)
```

## Passo 5: Avaliando o Resultado

```python
precisao = accuracy_score(y_test, previsoes)
print(f"A precisão da nossa IA foi de: {precisao * 100:.2f}%")
```

---

## O Desafio do Especialista

1. **Novos Dados:** Invente as medidas de uma flor (ex: `[[5.1, 3.5, 1.4, 0.2]]`) e use `modelo.predict(nova_flor)` para ver qual espécie a IA acha que ela é.
2. **Troque o Modelo:** Tente trocar o `DecisionTreeClassifier` por um `RandomForestClassifier` (importando de `sklearn.ensemble`). A precisão melhorou?

---

## Entrega do Lab

Envie o código completo do Passo 4 e 5 e responda:

1. Qual foi a precisão final do seu modelo?
2. Por que dividimos os dados em treino e teste em vez de usar tudo para treinar?

---

### Dica de Ouro

A Árvore de Decisão é muito parecida com um fluxograma que a IA cria sozinha. No próximo módulo, veremos como esses modelos podem ser automatizados via N8N!
