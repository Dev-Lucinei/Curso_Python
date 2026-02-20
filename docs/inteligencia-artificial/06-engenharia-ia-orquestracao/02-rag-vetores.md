---
id: ia-rag-vector
course_id: especialista-ia
title: 'RAG e Bancos de Dados Vetoriais'
order: 2
description: 'Dê "memória externa" para sua IA e reduza alucinações usando a técnica de RAG.'
learning_objectives:
    - 'Explicar o conceito de RAG (Retrieval Augmented Generation).'
    - 'Compreender o que são Embeddings e como funcionam.'
    - 'Identificar bancos vetoriais populares (ChromaDB, Pinecone).'
    - 'Construir um fluxo simples de busca semântica.'
key_concepts:
    - 'RAG'
    - 'Embeddings'
    - 'Vector Database'
    - 'Busca Semântica'
estimated_time_minutes: 45
---

# RAG: O Poder da Informação Atualizada

LLMs são inteligentes, mas têm um problema: o conhecimento deles é limitado à data em que foram treinados. O **RAG (Retrieval Augmented Generation)** resolve isso permitindo que a IA consulte seus documentos privados (PDFs, Notícias, Wikis) antes de responder.

## 1. O que é RAG?

RAG é a arquitetura de "Busca antes da Geração".

1. **User Query:** O usuário faz uma pergunta.
2. **Retrieval (Busca):** O sistema busca trechos relevantes em uma base de dados externa.
3. **Augment (Aumentar):** O sistema coloca esses trechos dentro do prompt da IA.
4. **Generation (Gerar):** A IA gera a resposta baseada nos fatos encontrados.

## 2. O Segredo: Embeddings

Como o computador sabe o que é "relevante"? Ele usa **Embeddings**.

- Um Embedding transforma uma frase em uma lista de números (Vetores).
- Frases com significados parecidos ficam "perto" uma da outra matematicamente.
- **Exemplo:** "O gato subiu no telhado" fica perto de "Um felino escalou a casa", mas longe de "O pneu do carro furou".

## 3. Bancos de Dados Vetoriais

Bancos de dados tradicionais (SQL) buscam por palavras exatas. Bancos Vetoriais buscam por **significado**.

- **ChromaDB:** Leve, excelente para rodar localmente ou no Colab.
- **Pinecone:** Escalável e gerenciado na nuvem.
- **FAISS:** Criado pelo Meta (Facebook), focado em altíssima velocidade.

## 4. O Workflow RAG no LangChain

```python
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.runnables import RunnablePassthrough

# 1. Carregar/Dividir documentos (Chuncking)
# 2. Criar Embeddings e salvar no Chroma
vectorstore = Chroma.from_documents(documents=chunks, embedding=OpenAIEmbeddings())

# 3. Criar o Retriever (Buscador)
retriever = vectorstore.as_retriever()

# 4. Criar a Chain RAG
# (Contexto + Pergunta) -> Prompt -> Modelo -> Resposta
chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | model
)
```

## Exercício de Reflexão

1. Por que o RAG é mais seguro para uma empresa do que fazer Fine-tuning com documentos confidenciais?
2. Se você buscar por "Receita de bolo" e o seu banco vetorial retornar "Como fazer pão", o que isso diz sobre o seu modelo de Embeddings?

---

### Resumo do Aprendizado

- RAG conecta a IA a fontes de dados externas e confiáveis.
- Embeddings traduzem semântica humana para matemática de vetores.
- Bancos Vetoriais permitem buscas rápidas por significado, não por palavras-chave.
- RAG é a melhor estratégia para reduzir alucinações em sistemas de produção.
