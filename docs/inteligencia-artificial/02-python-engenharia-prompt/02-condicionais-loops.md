---
id: ia-python-fluxo
course_id: especialista-ia
title: 'Controle de Fluxo: Decisões e Repetições'
order: 2
description: 'Aprenda como o Python toma decisões com if/else e como automatiza tarefas repetitivas com loops for e while.'
learning_objectives:
    - 'Construir estruturas condicionais if, elif e else.'
    - 'Utilizar operadores lógicos and, or e not.'
    - 'Executar repetições com loops for e while.'
    - 'Utilizar as instruções break e continue para controle refinado.'
key_concepts:
    - 'Condicionais'
    - 'Operadores Lógicos'
    - 'Loops (for/while)'
    - 'Indentação'
estimated_time_minutes: 35
---

# Controle de Fluxo: O Cérebro do Script

Até agora, nossos scripts rodavam de cima para baixo. Mas para criar uma IA, o programa precisa tomar caminhos diferentes baseados nos dados.

## 1. Condicionais: Tomando Decisões

No Python, o `if` (se) avalia se uma condição é verdadeira.

```python
score_humor = 0.8  # Vem de uma IA de análise de sentimentos

if score_humor > 0.7:
    print("O cliente está feliz! Enviar mensagem de agradecimento.")
elif score_humor > 0.4:
    print("O humor é neutro. Monitorar próxima interação.")
else:
    print("Alerta: Cliente insatisfeito! Notificar suporte.")
```

> **⚠️ Atenção:** A **indentação** (esse espaço no início da linha) é obrigatória no Python. Ela define o que está dentro do `if`.

### Operadores Lógicos

Podemos combinar condições:

- `and`: As duas condições devem ser verdadeiras.
- `or`: Pelo menos uma condição deve ser verdadeira.
- `not`: Inverte o valor lógico.

## 2. Estruturas de Repetição (Loops)

Loops permitem que o computador faça a mesma tarefa milhares de vezes em milissegundos.

### O Loop `for`

Ideal para percorrer listas ou sequências conhecidas.

```python
modelos_ia = ["GPT-4o", "Gemini 1.5", "Llama 3", "Claude 3.5"]

for modelo in modelos_ia:
    print(f"Testando o modelo: {modelo}")
```

### O Loop `while`

Executa "enquanto" uma condição for verdadeira. Cuidado para não criar um loop infinito!

```python
chat_ativo = True
tentativas = 0

while chat_ativo and tentativas < 3:
    print("Processando resposta da IA...")
    tentativas += 1
    if tentativas == 3:
        chat_ativo = False
```

## 3. Break e Continue

- `break`: Sai do loop imediatamente.
- `continue`: Pula para a próxima rodada do loop sem terminar a atual.

## Exercício Prático: Validador de Prompt

1. Crie uma variável `prompt = input("Digite seu prompt: ")`.
2. Se o prompt tiver menos de 10 caracteres, exiba: "Erro: Prompt muito curto!".
3. Se o prompt contiver a palavra "segredo", exiba: "Alerta: Conteúdo restrito!".
4. Caso contrário, exiba: "Processando prompt: [texto do prompt]".

---

### Resumo do Aprendizado

- `if/elif/else` direcionam o comportamento do programa.
- A indentação é a alma da estrutura do código Python.
- `for` é para listas e sequências; `while` é para condições dinâmicas.
- Use operadores lógicos (`and`, `or`) para criar regras complexas.
