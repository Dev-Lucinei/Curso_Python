---
id: ia-lab-n8n-automacao
course_id: especialista-ia
title: 'LAB 5: Automação de Análise de Sentimentos'
order: 6
description: 'Crie seu primeiro workflow de produção! Use o N8N para monitorar e-mails e classificar o humor dos clientes automaticamente.'
learning_objectives:
    - 'Construir um workflow do zero no N8N.'
    - 'Integrar o Gmail como Gatilho (Trigger).'
    - 'Utilizar o nó da OpenAI para análise de texto.'
    - 'Condicionar o fluxo baseando-se no resultado da IA.'
key_concepts:
    - 'n8n Automation'
    - 'Sentiment Analysis'
    - 'Conditional Logic (IF Node)'
    - 'Workflow Production'
estimated_time_minutes: 60
---

# LAB 5: Automação de Análise de Sentimentos no N8N

Neste laboratório, você vai deixar de ser um programador de scripts isolados para se tornar um arquiteto de automações. Vamos criar um sistema que "lê" seus e-mails e decide quais precisam de atenção urgente com base no humor do remetente.

## O Desafio

Imagine que você é o dono de uma agência. Você recebe dezenas de e-mails por dia. Queremos que a IA classifique cada novo e-mail como **"FELIZ"**, **"NEUTRO"** ou **"RECLAMAÇÃO"**. Se for uma reclamação, o sistema deve te enviar um alerta imediato.

## Passo 1: O Gatilho (Gmail)

1. No N8N, crie um novo workflow.
2. Adicione o nó **Gmail**.
3. Escolha o evento: **On Message Received**.
4. Conecte sua conta do Google (OAuth ou Service Account).

## Passo 2: O Cérebro (OpenAI)

1. Conecte um nó da **OpenAI** após o Gmail.
2. Selecione a ação **Chat**.
3. No prompt, use o conteúdo do e-mail:
    > "Aja como um analista de suporte. Classifique o sentimento deste e-mail em uma única palavra (FELIZ, NEUTRO ou RECLAMAÇÃO). Texto do e-mail: {{ $json.body }}"

## Passo 3: O Filtro (Nó IF)

1. Adicione um nó **IF** (Condição).
2. Configure a regra: SE a resposta da IA é igual a "RECLAMAÇÃO".

## Passo 4: A Reação (Notificação)

1. No caminho **TRUE** (Verdadeiro/Reclamação), adicione um nó de **E-mail** ou **Slack**.
2. Configure a mensagem: "ALERTA URGENTE: Temos uma nova reclamação do cliente {{ $json.from }}!".

## Testando sua Automação

1. Coloque o workflow em modo **Execute Workflow**.
2. Envie um e-mail para você mesmo com um texto bem irritado (ex: "O serviço de vocês é péssimo e estou muito bravo!").
3. Verifique se o N8N detectou o e-mail, se a IA classificou como RECLAMAÇÃO e se você recebeu o alerta.

---

## Entrega do Lab

Envie uma captura de tela do seu canvas (o desenho do workflow) no N8N e responda:

1.  Como a IA classificou um e-mail com ironia (ex: "Nossa, parabéns pela demora, nota 10")?
2.  Como você poderia melhorar o prompt para evitar falsos positivos? (Dica: Use Few-shot!).

---

### Dica para o Futuro

Você pode salvar esse resultado em um Google Sheets para ter um relatório semanal do humor dos seus clientes!
