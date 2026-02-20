---
id: ia-lab-rag-avancado
course_id: especialista-ia
title: 'LAB 6: Construindo um Assistente de Pesquisa Híbrido'
order: 5
description: 'Combine o poder do RAG com a busca em tempo real da Web usando LangChain.'
learning_objectives:
    - 'Configurar um ambiente LangChain completo.'
    - 'Integrar uma ferramenta de busca externa (Tavily).'
    - 'Construir um banco vetorial temporário (ChromaDB).'
    - 'Criar um agente de pesquisa que cita suas fontes.'
key_concepts:
    - 'LangChain Agents'
    - 'RAG Pipeline'
    - 'Web Search Integration'
    - 'Source Attribution'
estimated_time_minutes: 70
---

# LAB 6: Construindo um Assistente de Pesquisa Híbrido

O desafio final do Módulo 6 é criar um assistente que não apenas responde perguntas, mas pesquisa na internet se não souber a resposta e ainda cita de onde tirou cada informação.

## Arquitetura do Lab

Nosso assistente seguirá esta lógica:

1. Ele recebe uma pergunta.
2. Primeiro, ele busca no nosso "Manual da Empresa" (PDF/ChromaDB).
3. Se não encontrar lá, ele usa uma ferramenta de busca (Tavily) para olhar na Web aberta.
4. Ele compila a resposta citando as URLs.

## Passo 1: Dependências e Chaves

No Colab, instale:

```bash
!pip install langchain-openai chromadb tavily-python
```

## Passo 2: O Banco Vetorial (Conhecimento Interno)

Vamos simular um documento interno sobre "Políticas de IA da Empresa".

```python
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

docs = [
    Document(page_content="A nossa empresa só permite o uso de modelos via API da OpenAI.", metadata={"source": "Manual Interno"}),
    Document(page_content="O limite de gastos diários por funcionário é de 5 dólares.", metadata={"source": "Financeiro"})
]

vectorstore = Chroma.from_documents(docs, OpenAIEmbeddings())
retriever = vectorstore.as_retriever()
```

## Passo 3: O Buscador Web (Tavily)

Configuramos o Tavily como uma `Tool` do LangChain.

```python
from langchain_community.tools.tavily_search import TavilySearchResults

search = TavilySearchResults(max_results=3)
```

## Passo 4: O Agente Orquestrador

Vamos usar uma Chain pré-configurada para agir como um assistente de pesquisa.

```python
from langchain.agents import initialize_agent, AgentType
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o", temperature=0)

tools = [search] # Adicione o retriever aqui se quiser transformá-lo em Tool

agente = initialize_agent(
    tools,
    llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)
```

## Passo 5: Executando Desafios

Tente perguntar algo que está no manual:

> "Qual o meu limite de gastos com IA hoje?"

Tente perguntar algo que NÃO está no manual:

> "Qual o preço atual da ação da NVIDIA?"

---

## Entrega do Lab

Envie o link do seu notebook e responda:

1. O agente conseguiu identificar corretamente quando buscar no manual e quando ir para a Web?
2. Como a IA se comportou quando você perguntou sobre um assunto polêmico? Ela citou fontes confiáveis?
3. O que aconteceria se o Tavily (buscador) estivesse offline? Como poderíamos tornar esse agente mais resiliente?

---

### Dica de Engenheiro

Para produção, em vez de `ZERO_SHOT_REACT`, você usaria o **LangGraph** para ter controle total sobre cada passo do agente!
