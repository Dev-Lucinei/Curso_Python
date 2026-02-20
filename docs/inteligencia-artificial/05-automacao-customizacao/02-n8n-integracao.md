---
id: ia-n8n-integracao
course_id: especialista-ia
title: 'Integração de LLMs no N8N'
order: 2
description: 'Aprenda a conectar o cérebro da IA aos seus dados do dia a dia: Planilhas e E-mails.'
learning_objectives:
    - 'Configurar credenciais da OpenAI no N8N.'
    - 'Utilizar o Nó da OpenAI para processar textos dinâmicos.'
    - 'Conectar gatilhos do Google Sheets e Gmail.'
    - 'Manipular dados entre diferentes serviços no workflow.'
key_concepts:
    - 'API Credentials'
    - 'OpenAI Node'
    - 'Google Sheets Trigger'
    - 'Data Mapping'
estimated_time_minutes: 40
---

# Integração de LLMs no N8N: Conectando o Cérebro

A verdadeira mágica acontece quando a IA sai do "chat" e começa a ler seus e-mails e atualizar suas planilhas automaticamente.

## 1. Configurando Credenciais

Antes de começar, o N8N precisa de permissão para falar com a OpenAI e com o Google.

- No N8N, vá em **Credentials** > **Add Credential**.
- Cole sua `API Key` da OpenAI.
- Para o Google, você precisará configurar uma aplicação no Google Cloud (OAuth), o que garante máxima segurança.

## 2. O Nó da OpenAI (Chat Model)

O nó da OpenAI no N8N é muito versátil. Você pode:

- **Model:** Escolher entre `gpt-3.5-turbo`, `gpt-4o`, etc.
- **Prompt:** Usar variáveis de nós anteriores. Ex: `Resuma este e-mail: {{ $json.body }}`.
- **Output:** O N8N recebe a resposta e a coloca em um formato pronto para ser usado no próximo passo.

## 3. Workflow Exemplar: Analista de Planilha

Imagine que você recebe centenas de feedbacks de clientes em uma planilha.

1. **Trigger:** Google Sheets (On Row Added).
2. **Ação 1:** OpenAI Node (Prompt: "Classifique o sentimento deste feedback como Positivo ou Negativo").
3. **Ação 2:** Google Sheets (Update Row). A IA escreve a classificação na coluna C da mesma planilha.

## 4. Workflow Exemplar: Triagem de E-mail

1. **Trigger:** Gmail (On Message Received).
2. **Ação 1:** OpenAI Node (Prompt: "Este e-mail é um pedido de orçamento? Responda Sim ou Não").
3. **Ação 2:** Nó de Condição (IF). Se "Sim", envie um alerta para o Slack. Se "Não", ignore.

## 5. Mapeamento de Dados (Expressões)

No N8N, usamos **Expressões** para passar dados de uma caixinha para outra. É como clicar e arrastar o dado que você quer usar.

- `{{ $json.from }}`: Pega o remetente do e-mail.
- `{{ $node["AI"].json.content }}`: Pega a resposta gerada pela IA.

## Exercício de Reflexão

1. Se você quisesse criar um bot que responde e-mails automaticamente, quais seriam os riscos de segurança? Como o N8N ajuda a mitigar isso?
2. Em qual dos workflows acima você usaria uma temperatura maior (criativa) ou menor (fiel aos fatos)?

---

### Resumo do Aprendizado

- Credenciais seguras são a base de qualquer integração.
- O Nó da OpenAI transforma o N8N em uma ferramenta "inteligente".
- Gatilhos de apps de produtividade (Sheets, Gmail) permitem automatizar processos de negócio reais.
- Expressões permitem que os dados fluam livremente entre os serviços conectados.
