---
id: ia-lab-prompts
course_id: especialista-ia
title: 'LAB 2: Extração de Dados com Prompts Refinados'
order: 5
description: 'Coloque em prática as técnicas de Few-shot e CoT para transformar um texto desorganizado em uma estrutura de dados profissional.'
learning_objectives:
    - 'Aplicar a técnica de Few-shot para guiar o formato da resposta.'
    - 'Utilizar Chain-of-Thought para lidar com ambiguidade textual.'
    - 'Validar a extração de dados em formato JSON.'
key_concepts:
    - 'Extração de Entidades'
    - 'JSON (JavaScript Object Notation)'
    - 'Análise de Casos de Borda'
estimated_time_minutes: 50
---

# LAB 2: O Desafio da Extração de Dados

Neste laboratório, você vai assumir o papel de um Engenheiro de Dados de IA. Seu objetivo é extrair informações de um e-mail de reserva de hotel "bagunçado" e transformá-lo em um arquivo JSON que um sistema de software possa processar.

## O Texto Base

Copie o texto abaixo:

> "Olá! Queria reservar um quarto para mim, Carlos Silva, e meus dois filhos. Chegamos no dia 15 de março e saímos no dia 20. Ah, o Carlos tem 10 anos e a Maria tem 7. Queremos vista para o mar e se tiver café da manhã incluso melhor ainda. Meu e-mail é carlos@email.com. Valeu!"

---

## Passo 1: O Prompt Zero-shot (O Erro Comum)

Tente extrair os dados pedindo de forma genérica no ChatGPT/Gemini:

> **Prompt:** "Extraia os nomes, datas e preferências deste texto: [Cole o texto aqui]"

_Observe: A IA provavelmente vai responder com um texto corrido ou uma lista simples. Isso é difícil de usar em um programa real._

## Passo 2: O Prompt Few-shot (Dando a Direção)

Agora, vamos ensinar o formato desejado (JSON) usando exemplos.

> **Prompt:** "Aja como um extrator de dados de alta precisão. Sua tarefa é extrair as informações de reserva e retornar APENAS um JSON.
>
> Exemplo 1: 'João viaja dia 10 e volta dia 12.' -> {"hospede": "João", "entrada": "10", "saida": "12"}
>
> Use este formato para o texto abaixo: [Cole o texto aqui]"

## Passo 3: Adicionando Chain-of-Thought (Lógica Complexa)

No texto base, temos datas incompletas (não diz o ano) e idades de crianças. Vamos forçar a IA a pensar sobre isso.

> **Prompt:** "Analise o e-mail de reserva abaixo passo a passo (Chain-of-Thought):
>
> 1. Identifique o hóspede principal.
> 2. Calcule o número total de pessoas (adultos e crianças).
> 3. Identifique as datas. Assuma o ano corrente se não houver.
> 4. Liste as preferências.
>
> Retorne o resultado final em um objeto JSON estruturado.
>
> [Cole o texto aqui]"

---

## Entrega do Lab

Para concluir este lab, envie o JSON final gerado no Passo 3 e responda:

1.  Como a IA lidou com a "Maria" (ela não foi mencionada no início como hóspede, apenas no final)?
2.  O JSON gerado foi válido? (Dica: Use um [JSON Validator](https://jsonlint.com/) online para testar).

---

### Dica de Especialista

Em aplicações reais, pedimos para a IA responder apenas o JSON, sem o "Pensamento Alto". Para isso, pedimos o CoT primeiro e, no final, dizemos: "Envie apenas o JSON final no bloco de código".
