---
id: ia-gestao-api
course_id: especialista-ia
title: 'Gestão de Custos e Segurança de APIs'
order: 4
description: 'Aprenda a proteger suas chaves e a não ter surpresas na fatura no final do mês.'
learning_objectives:
    - 'Compreender o modelo de cobrança por tokens (Pay-as-you-go).'
    - 'Utilizar variáveis de ambiente (.env) para proteger segredos.'
    - 'Configurar limites de gastos e alertas nas plataformas de IA.'
    - 'Identificar boas práticas de segurança em repositórios Git.'
key_concepts:
    - 'Tokens Billing'
    - 'Environment Variables'
    - 'API Key Rotation'
    - 'Usage Limits'
estimated_time_minutes: 30
---

# Gestão de Custos e Segurança de APIs

Um Especialista em IA não é apenas quem cria modelos, mas quem sabe gerenciar a operação. Ignorar a segurança ou os custos pode custar caro para você ou para sua empresa.

## 1. Como a IA é cobrada?

Diferente de um Netflix (assinatura mensal fixa), a maioria das APIs de IA (OpenAI, Anthropic, Gemini) cobra por **Uso**.

- **Tokens de Entrada (Prompt):** O que você envia custa X.
- **Tokens de Saída (Completion):** O que a IA responde custa Y (geralmente mais caro que a entrada).
- **Unidade:** Geralmente cobrado por 1 milhão de tokens.

### Dicas de Economia:

1. **Modelos Menores:** Use o GPT-4o para tarefas complexas e o GPT-4o-mini para tarefas simples (é 10x mais barato!).
2. **Prompts Curtos:** Evite enviar informações desnecessárias.
3. **Cashing de Contexto:** Algumas ferramentas permitem "reutilizar" o contexto anterior sem pagar de novo.

## 2. Segurança de Chaves de API

Sua chave de API é como sua senha do banco. Se alguém a roubar, poderá gastar milhares de dólares em seu nome.

### O erro mais comum:

Colocar a chave direto no código e subir para o GitHub. Robôs escaneiam o GitHub 24h por dia em busca de chaves!

### A Solução: Variáveis de Ambiente (`.env`)

Nunca escreva a chave no script. Crie um arquivo chamado `.env` e use uma biblioteca como `python-dotenv`.

```python
# Arquivo .env
OPENAI_API_KEY=sk-xxxx...

# Código Python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
```

## 3. Configurando Limites de Gastos

Vá nas configurações da sua conta original (ex: OpenAI Dashboard):

- **Soft Limit:** Receba um e-mail quando gastar, por exemplo, $10.00.
- **Hard Limit:** A API para de funcionar automaticamente quando atingir o limite (ex: $50.00). **Sempre configure isso!**

## 4. Rotação de Chaves

Se você suspeitar que uma chave vazou:

1. **Delete** a chave antiga imediatamente.
2. **Gere** uma nova chave.
3. **Atualize** seus sistemas.

## Exercício Prático

1. Acesse o painel de uso da sua conta de IA preferida e identifique quanto você gastou nos últimos 7 dias.
2. Crie um arquivo `.env` de exemplo (sem uma chave real) e um script Python que leia esse segredo.

---

### Resumo do Aprendizado

- API de IA é "Pay-as-you-go": você paga o que usa em tokens.
- O GPT-mini é seu melhor amigo para economizar em escala.
- Variáveis de ambiente são obrigatórias para segurança.
- Limites de gastos (Hard Limits) evitam dívidas inesperadas.
