---
id: ia-lab-chatbot
course_id: especialista-ia
title: 'LAB 3: Construindo seu Primeiro Chatbot'
order: 5
description: 'Integre tudo o que aprendeu em Python para criar um chatbot funcional que conversa com a API da OpenAI.'
learning_objectives:
    - 'Integrar bibliotecas externas (openai).'
    - 'Organizar a lógica do chatbot em funções personalizadas.'
    - 'Implementar um loop de conversa interativo.'
    - 'Tratar erros de conexão e API de forma robusta.'
key_concepts:
    - 'API'
    - 'ChatCompletion'
    - 'JSON'
    - 'Tratamento de Exceções'
estimated_time_minutes: 60
---

# LAB 3: Criando seu Primeiro Chatbot com Python

Até agora, você usou a IA pelo navegador. Hoje, você vai construir sua própria interface de chat usando Python. Este é o primeiro passo para criar aplicações de IA profissionais.

## Passo 1: Preparando o Ambiente

No Google Colab, precisamos instalar a biblioteca oficial da OpenAI.

```python
!pip install openai
```

## Passo 2: O Código Base

Vamos criar uma função que "embrulha" o envio da pergunta para a IA. Isso torna o código modular e fácil de manter.

```python
from openai import OpenAI
import os

# CONFIGURAÇÃO (Substitua pela sua chave REAL ou use variáveis de ambiente)
client = OpenAI(api_key="SUA_CHAVE_AQUI")

def obter_resposta_ia(mensagem_usuario):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Você é um assistente prestativo e especialista em Python."},
                {"role": "user", "content": mensagem_usuario}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Erro ao conectar com a IA: {e}"
```

## Passo 3: Criando o Loop Infinito de Chat

Agora, vamos usar um loop `while` para manter a conversa ativa até que o usuário digite "sair".

```python
print("--- Bem-vindo ao Chatbot Especialista ---")
print("(Digite 'sair' para encerrar)")

while True:
    pergunta = input("\nVocê: ")

    if pergunta.lower() == "sair":
        print("Até logo!")
        break

    print("IA pensando...")
    resposta = obter_resposta_ia(pergunta)
    print(f"IA: {resposta}")
```

## Passo 4: O Desafio do Especialista (Upgrade)

Agora é com você! Modifique o código acima para:

1.  **Adicionar Memória:** Tente fazer o chatbot "lembrar" das perguntas anteriores (Dica: Use uma **Lista** para guardar o histórico de mensagens).
2.  **Tratar Erro de Chave:** Adicione um tratamento específico para quando a chave da API estiver errada (`AuthenticationError`).
3.  **Contar Tokens:** Tente exibir quantos tokens a resposta consumiu (Dica: Explore o objeto `response` que a API retorna).

---

## Entrega do Lab

Para concluir este lab, envie um print do seu chatbot funcionando no Colab e responda:

1.  Qual a principal dificuldade que você encontrou ao configurar a API?
2.  Como você resolveu o desafio de adicionar "memória" ao chat?

---

### Cuidado com a Segurança!

**Nunca** compartilhe sua chave de API publicamente (como no GitHub). No Colab, use o recurso "Secrets" (o ícone de chave na lateral esquerda) para guardar sua chave de forma protegida.
