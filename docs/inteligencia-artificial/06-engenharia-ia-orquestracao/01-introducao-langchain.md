---
id: ia-langchain-intro
course_id: especialista-ia
title: 'Introdução ao LangChain: Chains e Loaders'
order: 1
description: 'Aprenda a orquestrar LLMs de forma profissional usando o framework mais popular do mercado: LangChain.'
learning_objectives:
    - 'Identificar os componentes principais do LangChain.'
    - 'Criar sequências de execução (Chains) simples.'
    - 'Carregar dados externos usando Document Loaders.'
    - 'Utilizar Prompt Templates para padronizar interações.'
key_concepts:
    - 'LangChain Expression Language (LCEL)'
    - 'Document Loaders'
    - 'Chains'
    - 'Prompt Templates'
estimated_time_minutes: 40
---

# Introdução ao LangChain: O Sistema Operacional da IA

Se você quer construir algo mais complexo que um simples chat, você precisa de um framework de orquestração. O **LangChain** é o padrão da indústria para conectar o cérebro das IAs (LLMs) aos seus dados e ferramentas.

## 1. Por que usar LangChain?

Em vez de escrever código "na mão" para cada chamada de API, o LangChain oferece componentes modulares:

- **Modularidade:** Troque de modelo (OpenAI para Gemini ou Llama) mudando apenas uma linha.
- **Memória:** Gerencie o histórico da conversa automaticamente.
- **Conectividade:** Centenas de conectores para PDFs, sites, bancos de dados, etc.

## 2. Componentes Essenciais

### Prompt Templates

Em vez de strings fixas, usamos templates que aceitam variáveis dinâmicas.

```python
from langchain_core.prompts import ChatPromptTemplate

template = ChatPromptTemplate.from_template("Resuma este assunto de forma técnica: {assunto}")
prompt = template.format(assunto="Computação Quântica")
```

### LLMs e Modelos de Chat

O LangChain unifica a interface de diferentes provedores.

```python
from langchain_openai import ChatOpenAI

modelo = ChatOpenAI(model="gpt-4o-mini")
```

### LCEL (LangChain Expression Language)

É a linguagem de "pipes" (`|`) que usamos para encadear tarefas (Chains).

```python
chain = template | modelo
resposta = chain.invoke({"assunto": "Redes Neurais"})
```

## 3. Document Loaders (Carregadores)

O LangChain permite "ler" o mundo real. Existem loaders para quase tudo:

- `PyPDFLoader`: Para ler arquivos PDF.
- `WebBaseLoader`: Para ler o conteúdo de uma URL/site.
- `JSONLoader`: Para processar dados estruturados.

```python
from langchain_community.document_loaders import WebBaseLoader

loader = WebBaseLoader("https://exemplo.com/artigo")
documentos = loader.load()
```

## 4. O fluxo básico da Engenharia de IA

1. **Load:** Carregar os dados (PDF, Web, etc).
2. **Transform:** Quebrar o texto em pedaços menores (Chunking).
3. **Embed:** Transformar o texto em números (Vectores).
4. **Store:** Salvar em um Banco Vetorial (veremos na próxima aula).

## Exercício Prático no Google Colab

1. Instale o langchain: `!pip install langchain langchain-openai`.
2. Crie um `PromptTemplate` que receba o nome de uma cidade e retorne uma curiosidade histórica sobre ela.
3. Use o `WebBaseLoader` para carregar o conteúdo da página principal do Python.org.

---

### Resumo do Aprendizado

- LangChain facilita a criação de aplicações de IA complexas e modulares.
- Prompt Templates tornam as interações dinâmicas e reutilizáveis.
- LCEL permite criar sequências (Chains) de forma elegante com o operador `|`.
- Document Loaders são a ponte para trazer dados externos para dentro da IA.
