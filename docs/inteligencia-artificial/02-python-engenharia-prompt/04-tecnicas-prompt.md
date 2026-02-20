---
id: ia-prompt-techniques
course_id: especialista-ia
title: 'Técnicas de Prompt: O Guia do Engenheiro'
order: 4
description: 'Domine as técnicas avançadas de prompt: Zero-shot, Few-shot, Chain-of-Thought e muito mais.'
learning_objectives:
    - 'Identificar as limitações do Zero-shot prompting.'
    - 'Aplicar o Few-shot prompting para ensinar novos padrões à IA.'
    - 'Utilizar Chain-of-Thought (CoT) para melhorar o raciocínio lógico.'
    - 'Compreender as técnicas Least-to-Most e Self-Consistency.'
key_concepts:
    - 'Zero-shot'
    - 'Few-shot'
    - 'Chain-of-Thought'
    - 'Prompt Engineering'
estimated_time_minutes: 40
---

# Técnicas de Prompt: O Guia do Engenheiro

Engenharia de Prompt não é sobre "pedir por favor" para a IA, mas sobre estruturar a informação de forma que reduza as dúvidas do modelo e maximize a precisão do resultado.

## 1. Zero-shot Prompting

É quando você faz uma pergunta direta sem dar exemplos.

- **Exemplo:** "Classifique este e-mail como 'SPAM' ou 'IMPORTANTE': [texto do e-mail]".
- **Uso:** Tarefas simples e comuns onde o modelo já tem muito conhecimento prévio.

## 2. Few-shot Prompting

Você fornece **exemplos** (shots) para que a IA aprenda o padrão de resposta desejado.

- **Exemplo:**
    > **Prompt:** "Determine o sentimento destas avaliações:
    >
    > 1. Adorei o curso! -> Positivo
    > 2. Achei a voz do instrutor irritante. -> Negativo
    > 3. O conteúdo é ok, mas o áudio é ruim. -> Neutro
    > 4. É o melhor investimento que já fiz! ->"
- **Uso:** Ótimo para tarefas específicas, formatos de saída complexos (ex: JSON) ou quando a IA não entende bem o seu nicho.

## 3. Chain-of-Thought (Cadeia de Pensamento - CoT)

Focalizada em forçar a IA a "pensar alto" antes de dar a resposta final. Isso melhora drasticamente o desempenho em lógica e matemática.

- **Exemplo:** "O instrutor tem 5 cursos. Ele criou mais 2 hoje. Durante a tarde, ele deletou 1. Quantos cursos ele tem agora? **Pense passo a passo antes da resposta final.**"

## 4. Técnicas Avançadas: Least-to-Most

Consiste em pedir que a IA decomponha um problema grande em subproblemas (Pensamento Computacional!) e resolva um por um.

**Exemplo:**

1. "Decomponha a tarefa de criar uma estratégia de marketing em subtarefas."
2. "Agora, resolva a subtarefa 1..."

## 5. Chain-of-Verification (Cadeia de Verificação)

A IA gera uma resposta inicial, gera perguntas para verificar se os fatos na resposta estão corretos, responde essas perguntas e refina a resposta final. Isso reduz as **Alucinações**.

## Exercício Prático: O Mestre dos Prompts

1. Vá ao ChatGPT e peça para ele classificar o humor de um texto usando **Zero-shot**.
2. Agora, crie um prompt de **Few-shot** com 3 exemplos de humor "Sarcástico", "Triste" e "Eufórico" e peça para ele classificar o mesmo texto inicial. Observe a diferença na precisão!

---

### Resumo do Aprendizado

- Zero-shot é para o óbvio.
- Few-shot é para o padrão específico e customizado.
- CoT (Pense passo a passo) é o "segredo" para evitar erros bobos de lógica.
- Técnicas avançadas focam em reduzir erros e aumentar a robustez das respostas.
