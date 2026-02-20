---
id: ia-langgraph-agentes
course_id: especialista-ia
title: 'Orquestração de Agentes com LangGraph'
order: 3
description: 'Vá além das chains lineares! Crie agentes que podem decidir, agir e aprender com seus próprios erros.'
learning_objectives:
    - 'Diferenciar Chains (lineares) de Agentes (cíclicos).'
    - 'Identificar os componentes do LangGraph: Nodes, Edges e State.'
    - 'Compreender o conceito de State management (Gestão de Estado).'
    - 'Desenhar um fluxo de agente com tomada de decisão automática.'
key_concepts:
    - 'Agentes de IA'
    - 'LangGraph'
    - 'Cycles & Loops'
    - 'State'
estimated_time_minutes: 50
---

# Orquestração de Agentes com LangGraph

Até agora, nossas Chains seguiam um caminho único: Entrada -> IA -> Saída. Mas o mundo real é confuso. Um **Agente** é uma IA que tem "agência": ela decide qual ferramenta usar, se precisa pesquisar mais ou se já terminou a tarefa.

## 1. O que é um Agente?

Um Agente usa um LLM como motor de raciocínio para:

- **Observar:** Entender a tarefa e o contexto.
- **Decidir:** Escolher uma Ferramenta (Tool).
- **Agir:** Executar a ferramenta (ex: pesquisar na Web).
- **Refletir:** Avaliar o resultado e decidir o próximo passo.

## 2. Introdução ao LangGraph

Enquanto o LangChain é ótimo para sequências simples, o **LangGraph** é feito para criar fluxos **cíclicos** e complexos. Ele trata o seu workflow como um **Grafo**.

### Componentes do Grafo:

- **Nodes (Nós):** Funções Python que fazem uma tarefa (ex: "Buscar no Google", "Gerar Resposta").
- **Edges (Arestas):** As linhas que conectam os nós e dizem "quem é o próximo".
- **State (Estado):** O objeto que guarda toda a informação compartilhada entre os nós (a memória do agente).

## 3. O Ciclo do Agente (ReAct)

O padrão mais comum no LangGraph é o **ReAct** (Reason + Act):

1. O Agente recebe a pergunta do usuário (**State Inicial**).
2. O Nó da IA decide se precisa de uma ferramenta.
3. Se Sim: O fluxo vai para o **Nó de Ferramenta**, executa e volta para a IA com a nova informação.
4. Se Não: O fluxo vai para o **Nó Final** e entrega a resposta.

## 4. Gerenciando o Estado (State)

Diferente de uma função simples, o LangGraph mantém o histórico. No final de cada nó, ele pode atualizar o estado com novos dados:

```python
from typing import TypedDict, List

class AgentState(TypedDict):
    input: str
    chat_history: List[str]
    steps: List[str] # O que o agente já fez
```

## 5. Por que LangGraph e não apenas Python puro?

- **Persistência:** Você pode "pausar" a execução de um agente e retomar dias depois.
- **Human-in-the-loop:** Você pode configurar o agente para pedir sua aprovação antes de executar uma ação crítica.
- **Visibilidade:** É muito fácil visualizar o fluxo e entender onde o agente se perdeu.

## Exercício de Reflexão

1. Em um assistente de suporte especializado, por que permitir que a IA "decida" quando usar o buscador seria melhor do que forçar uma busca em todas as perguntas?
2. Em qual situação um agente poderia entrar em um "loop infinito"? Como podemos evitar isso no LangGraph?

---

### Resumo do Aprendizado

- Agentes têm autonomia para escolher ferramentas e caminhos.
- LangGraph habilita fluxos cíclicos, permitindo reflexão e correção de erros.
- Nodes, Edges e State são as peças fundamentais de um orquestrador moderno.
- O controle de estado permite criar IAs resilientes e passíveis de supervisão humana.
