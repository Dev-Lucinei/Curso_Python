---
id: ia-openai-api
course_id: especialista-ia
title: 'GPT e Python: Criando Ferramentas com a API'
order: 4
description: 'Domine a API da OpenAI para criar aplicações inteligentes com controle total sobre parâmetros, custos e comportamento.'
learning_objectives:
    - 'Configurar e autenticar com a API da OpenAI'
    - 'Manipular parâmetros como temperature, max_tokens e top_p'
    - 'Implementar Assistants e Threads para conversas contextuais'
    - 'Calcular e otimizar custos de uso da API'
    - 'Processar informações em lote (batch processing)'
key_concepts:
    - 'API Keys e Autenticação'
    - 'Parâmetros de Geração'
    - 'Assistants API'
    - 'Threads e Mensagens'
    - 'Batch Processing'
    - 'Gestão de Custos'
estimated_time_minutes: 120
---

# GPT e Python: Criando Ferramentas com a API

Usar o ChatGPT pela interface web é apenas o começo. O verdadeiro poder está em integrar a inteligência da OpenAI diretamente em suas aplicações Python.

## 1. Fundamentos da API

### 1.1. Configuração Inicial

#### Instalação da Biblioteca

```bash
pip install openai
```

A biblioteca oficial da OpenAI para Python fornece uma interface limpa e pythônica para interagir com todos os endpoints da API.

#### Autenticação com API Key

```python
from openai import OpenAI
import os

# Método 1: Variável de ambiente (recomendado)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Método 2: Hardcoded (NÃO recomendado para produção)
client = OpenAI(api_key="sk-...")
```

**⚠️ Segurança:** Nunca commite API keys no Git. Use `.env` files ou gerenciadores de secrets.

#### Configuração com .env

```python
# .env file
OPENAI_API_KEY=sk-proj-...
OPENAI_ORG_ID=org-...  # Opcional

# Python code
from dotenv import load_dotenv
import os

load_dotenv()  # Carrega variáveis do .env
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

### 1.2. Anatomia de uma Requisição HTTP

Toda chamada à API OpenAI é uma requisição HTTP POST. Entender sua estrutura é essencial para debugging e otimização.

#### Estrutura Completa de uma Requisição

```http
POST https://api.openai.com/v1/chat/completions
Headers:
  Authorization: Bearer sk-proj-...
  Content-Type: application/json
  OpenAI-Organization: org-...  # Opcional

Body (JSON):
{
  "model": "gpt-4",
  "messages": [
    {"role": "system", "content": "Você é um assistente técnico."},
    {"role": "user", "content": "Como criar uma lista em Python?"}
  ],
  "temperature": 0.7,
  "max_tokens": 500
}
```

#### Headers Importantes

| Header                | Obrigatório | Descrição                                       |
| --------------------- | ----------- | ----------------------------------------------- |
| `Authorization`       | ✅ Sim      | Bearer token com sua API key                    |
| `Content-Type`        | ✅ Sim      | Sempre `application/json`                       |
| `OpenAI-Organization` | ❌ Não      | Para contas com múltiplas organizações          |
| `OpenAI-Beta`         | ❌ Não      | Para acessar features beta (ex: Assistants API) |

#### Estrutura da Resposta

```python
{
    "id": "chatcmpl-8x7K2...",
    "object": "chat.completion",
    "created": 1708543210,
    "model": "gpt-4-0613",
    "choices": [{
        "index": 0,
        "message": {
            "role": "assistant",
            "content": "Para criar uma lista em Python, use colchetes..."
        },
        "finish_reason": "stop"
    }],
    "usage": {
        "prompt_tokens": 25,
        "completion_tokens": 50,
        "total_tokens": 75
    }
}
```

**Campos importantes**:

- `choices[0].message.content`: O texto gerado pela IA
- `usage`: Contagem de tokens (essencial para cálculo de custos)
- `finish_reason`: Por que a geração parou (`stop`, `length`, `content_filter`)

### 1.3. Rate Limiting e Quotas

A OpenAI impõe limites para garantir uso justo e estabilidade do serviço.

#### Tipos de Limites

| Limite  | Descrição           | Exemplo               |
| ------- | ------------------- | --------------------- |
| **RPM** | Requests Per Minute | 3,500 req/min         |
| **TPM** | Tokens Per Minute   | 90,000 tokens/min     |
| **TPD** | Tokens Per Day      | 10,000,000 tokens/dia |

Os limites variam por modelo e tier da sua conta (free, pay-as-you-go, enterprise).

#### Headers de Rate Limit na Resposta

```python
response.headers:
{
    "x-ratelimit-limit-requests": "3500",
    "x-ratelimit-remaining-requests": "3499",
    "x-ratelimit-reset-requests": "17ms",
    "x-ratelimit-limit-tokens": "90000",
    "x-ratelimit-remaining-tokens": "89950",
    "x-ratelimit-reset-tokens": "2s"
}
```

#### Implementando Retry com Backoff Exponencial

```python
from tenacity import retry, stop_after_attempt, wait_exponential
from openai import RateLimitError

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=lambda e: isinstance(e, RateLimitError)
)
def call_openai_with_retry(client, **kwargs):
    """
    Chama a API com retry automático em caso de rate limit.

    Estratégia: Espera 2s, depois 4s, depois 8s (máximo 10s)
    """
    return client.chat.completions.create(**kwargs)

# Uso
try:
    response = call_openai_with_retry(
        client,
        model="gpt-4",
        messages=[{"role": "user", "content": "Olá"}]
    )
except RateLimitError:
    print("Rate limit atingido após 3 tentativas")
```

### 1.4. API Síncrona vs. Assíncrona (Streaming)

A API oferece dois modos de operação com trade-offs diferentes.

#### Modo Síncrono (Padrão)

Bloqueia até receber a resposta completa:

```python
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Explique Python em 100 palavras"}]
)

print(response.choices[0].message.content)
```

**Quando usar**:

- Scripts e automações
- Processamento batch
- Quando a latência não é crítica

#### Modo Assíncrono (Streaming)

Recebe a resposta em chunks conforme é gerada:

```python
stream = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Conte uma história sobre IA"}],
    stream=True
)

print("IA: ", end="", flush=True)
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()  # Nova linha ao final
```

**Quando usar**:

- Chatbots e interfaces interativas
- Respostas longas (melhor UX)
- Quando feedback imediato é importante

#### Comparação de Performance

| Aspecto            | Síncrona               | Assíncrona (Streaming)    |
| ------------------ | ---------------------- | ------------------------- |
| Latência percebida | Alta (espera completa) | Baixa (feedback imediato) |
| Complexidade       | Simples                | Moderada                  |
| UX                 | Espera → Resposta      | Resposta progressiva      |
| Uso de memória     | Baixo                  | Moderado                  |
| Cancelamento       | Difícil                | Fácil (stop stream)       |

### 1.5. Versionamento da API

A OpenAI usa versionamento semântico para gerenciar mudanças.

#### URL Base e Versões

```
https://api.openai.com/v1/chat/completions
                        ^^
                        Versão atual
```

**Importante**:

- `/v1/` é a versão estável atual
- Breaking changes são comunicadas com **mínimo 6 meses** de antecedência
- Modelos específicos têm suas próprias versões (ex: `gpt-4-0613`)

#### Acompanhando Mudanças

1. **Changelog oficial**: https://platform.openai.com/docs/changelog
2. **Deprecation notices**: Avisos na documentação e por email
3. **Model versioning**: Use versões específicas em produção

```python
# ❌ Evite em produção (pode mudar sem aviso)
model="gpt-4"

# ✅ Recomendado (versão fixa)
model="gpt-4-0613"
```

#### Exemplo: Verificando Versão da Biblioteca

```python
import openai

print(f"Versão da biblioteca: {openai.__version__}")
print(f"URL base: {client.base_url}")
```

## 2. Primeira Interação com a API

### 2.1. Exemplo Básico

```python
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": "Você é um assistente técnico especializado em Python."},
        {"role": "user", "content": "Como criar uma lista de números pares de 0 a 20?"}
    ]
)

print(response.choices[0].message.content)
```

### 2.2. Anatomia das Mensagens

O formato de mensagens segue o padrão de conversação com roles específicos:

```python
messages = [
    {
        "role": "system",
        "content": "Define o comportamento do assistente"
    },
    {
        "role": "user",
        "content": "Mensagem do usuário"
    },
    {
        "role": "assistant",
        "content": "Resposta anterior da IA (para contexto)"
    }
]
```

#### Roles Disponíveis

| Role        | Propósito                            | Exemplo                           |
| ----------- | ------------------------------------ | --------------------------------- |
| `system`    | Define comportamento e personalidade | "Você é um tutor paciente"        |
| `user`      | Mensagens do usuário                 | "Como funciona recursão?"         |
| `assistant` | Respostas da IA (histórico)          | "Recursão é quando uma função..." |

**Dica**: O `system` message é processado primeiro e influencia todas as respostas.

### 2.3. Estrutura Completa da Resposta

```python
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Olá!"}]
)

# Acessando diferentes partes da resposta
print(f"ID: {response.id}")
print(f"Modelo usado: {response.model}")
print(f"Timestamp: {response.created}")
print(f"Conteúdo: {response.choices[0].message.content}")
print(f"Motivo de parada: {response.choices[0].finish_reason}")
print(f"Tokens usados: {response.usage.total_tokens}")
```

**Estrutura JSON completa**:

```json
{
    "id": "chatcmpl-8x7K2...",
    "object": "chat.completion",
    "created": 1708543210,
    "model": "gpt-4-0613",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "Olá! Como posso ajudar você hoje?"
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 10,
        "completion_tokens": 12,
        "total_tokens": 22
    },
    "system_fingerprint": "fp_..."
}
```

#### Finish Reasons

| Valor            | Significado                          |
| ---------------- | ------------------------------------ |
| `stop`           | Geração completada naturalmente      |
| `length`         | Atingiu `max_tokens`                 |
| `content_filter` | Bloqueado por filtro de conteúdo     |
| `function_call`  | Chamou uma função (function calling) |

### 2.4. Exemplo com Contexto (Múltiplas Mensagens)

```python
# Simulando uma conversa com histórico
messages = [
    {"role": "system", "content": "Você é um assistente de programação."},
    {"role": "user", "content": "O que é uma lista em Python?"},
    {"role": "assistant", "content": "Uma lista é uma coleção ordenada e mutável..."},
    {"role": "user", "content": "E como adiciono elementos nela?"}
]

response = client.chat.completions.create(
    model="gpt-4",
    messages=messages
)

# A IA entende o contexto da conversa anterior
print(response.choices[0].message.content)
# Resposta: "Você pode adicionar elementos usando o método .append()..."
```

**Importante**: Cada mensagem no histórico consome tokens. Gerencie o contexto para controlar custos.

## 3. Parâmetros Avançados

A API da OpenAI oferece diversos parâmetros para controlar o comportamento da geração de texto. Dominar esses parâmetros é essencial para criar aplicações profissionais.

### 3.1. Temperature: Controlando Criatividade

O parâmetro `temperature` controla a aleatoriedade das respostas (range: 0.0 - 2.0).

#### Como Funciona

- **Temperature = 0.0**: Determinística, sempre escolhe o token mais provável
- **Temperature = 0.7-1.0**: Balanceada, boa para conversação natural
- **Temperature = 1.5-2.0**: Criativa, respostas mais variadas e inesperadas

#### Exemplos Práticos

```python
# Temperature 0.0 - Respostas determinísticas
response_factual = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Qual a capital do Brasil?"}],
    temperature=0.0
)
# Sempre retorna: "Brasília"

# Temperature 0.7 - Conversação natural
response_balanced = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Explique Python em uma frase"}],
    temperature=0.7
)
# Retorna explicações variadas mas consistentes

# Temperature 1.5 - Criatividade alta
response_creative = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Crie um slogan para uma cafeteria"}],
    temperature=1.5
)
# Retorna slogans muito criativos e variados
```

#### Casos de Uso por Temperature

| Temperature | Casos de Uso                              | Exemplos                          |
| ----------- | ----------------------------------------- | --------------------------------- |
| 0.0 - 0.3   | Respostas factuais, código, classificação | Extração de dados, geração de SQL |
| 0.4 - 0.7   | Conversação, Q&A, resumos                 | Chatbots, assistentes virtuais    |
| 0.8 - 1.2   | Escrita criativa, brainstorming           | Marketing copy, ideias            |
| 1.3 - 2.0   | Máxima criatividade (pode ser incoerente) | Poesia, ficção experimental       |

### 3.2. Top P (Nucleus Sampling)

Alternativa à temperature que controla diversidade de forma diferente.

#### Como Funciona

`top_p` (range: 0.0 - 1.0) considera apenas os tokens cuja probabilidade acumulada atinge o valor especificado.

```python
# Top P = 0.1 - Muito conservador
response_conservative = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Sugira um nome para um app"}],
    top_p=0.1  # Considera apenas os 10% tokens mais prováveis
)

# Top P = 0.9 - Balanceado (padrão recomendado)
response_balanced = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Sugira um nome para um app"}],
    top_p=0.9  # Considera os 90% tokens mais prováveis
)
```

#### Temperature vs. Top P

**Recomendação da OpenAI**: Altere apenas um dos dois, não ambos simultaneamente.

| Parâmetro   | Quando Usar                                   |
| ----------- | --------------------------------------------- |
| Temperature | Controle intuitivo de criatividade            |
| Top P       | Controle mais preciso sobre distribuição      |
| Ambos       | ❌ Evite - pode causar comportamento errático |

### 3.3. Max Tokens: Controlando Tamanho da Resposta

Limita o número de tokens na resposta gerada.

```python
# Resposta curta (100 tokens ≈ 75 palavras)
response_short = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Explique machine learning"}],
    max_tokens=100
)

# Resposta média (500 tokens ≈ 375 palavras)
response_medium = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Explique machine learning"}],
    max_tokens=500
)

# Sem limite (usa máximo do modelo)
response_unlimited = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Explique machine learning"}]
    # max_tokens não especificado
)
```

#### Estimativa de Tokens

**Regra prática**: 1 token ≈ 0.75 palavras (inglês) ou ≈ 0.5 palavras (português)

```python
def estimate_tokens(text: str, language: str = "pt") -> int:
    """
    Estima quantidade de tokens em um texto.

    Args:
        text: Texto a estimar
        language: 'pt' para português, 'en' para inglês

    Returns:
        Estimativa de tokens
    """
    words = len(text.split())
    multiplier = 2.0 if language == "pt" else 1.33
    return int(words * multiplier)

# Exemplo
prompt = "Explique o conceito de machine learning em detalhes"
estimated = estimate_tokens(prompt, "pt")
print(f"Tokens estimados: {estimated}")  # ~16 tokens
```

### 3.4. Frequency Penalty e Presence Penalty

Controlam repetições e diversidade de tópicos.

#### Frequency Penalty (-2.0 a 2.0)

Penaliza tokens baseado em quantas vezes já apareceram.

```python
# Sem penalty - pode repetir
response_repetitive = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Liste 10 benefícios de Python"}],
    frequency_penalty=0.0
)

# Com penalty - evita repetições
response_diverse = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Liste 10 benefícios de Python"}],
    frequency_penalty=0.7  # Penaliza palavras repetidas
)
```

#### Presence Penalty (-2.0 a 2.0)

Incentiva a introdução de novos tópicos.

```python
# Sem penalty - pode ficar no mesmo tópico
response_focused = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Fale sobre Python"}],
    presence_penalty=0.0
)

# Com penalty - explora novos tópicos
response_exploratory = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Fale sobre Python"}],
    presence_penalty=0.6  # Incentiva novos tópicos
)
```

#### Comparação

| Parâmetro         | Efeito                      | Quando Usar                      |
| ----------------- | --------------------------- | -------------------------------- |
| Frequency Penalty | Reduz repetição de palavras | Listas, textos longos            |
| Presence Penalty  | Incentiva novos tópicos     | Brainstorming, exploração        |
| Ambos combinados  | Máxima diversidade          | Escrita criativa, geração ideias |

### 3.5. Tabela de Referência Rápida - Todos os Parâmetros

| Parâmetro           | Tipo  | Range    | Padrão | Uso Principal              |
| ------------------- | ----- | -------- | ------ | -------------------------- |
| `temperature`       | float | 0.0-2.0  | 1.0    | Controle de aleatoriedade  |
| `top_p`             | float | 0.0-1.0  | 1.0    | Nucleus sampling           |
| `max_tokens`        | int   | 1-∞      | ∞      | Limite de resposta         |
| `frequency_penalty` | float | -2.0-2.0 | 0.0    | Reduz repetições           |
| `presence_penalty`  | float | -2.0-2.0 | 0.0    | Incentiva novos tópicos    |
| `n`                 | int   | 1-∞      | 1      | Múltiplas respostas        |
| `stop`              | str[] | -        | null   | Sequências de parada       |
| `logit_bias`        | dict  | -100-100 | {}     | Bias de tokens específicos |

### 3.6. Experimentação Científica com Parâmetros

Para encontrar os melhores parâmetros para seu caso de uso, use experimentação sistemática:

```python
import itertools
from typing import List, Dict, Any

def test_parameters(
    prompt: str,
    temperatures: List[float],
    top_ps: List[float],
    n_samples: int = 3
) -> List[Dict[str, Any]]:
    """
    Testa combinações de parâmetros e retorna resultados.

    Args:
        prompt: Prompt a testar
        temperatures: Lista de temperatures a testar
        top_ps: Lista de top_p a testar
        n_samples: Número de amostras por combinação

    Returns:
        Lista de resultados com métricas
    """
    results = []

    for temp, top_p in itertools.product(temperatures, top_ps):
        for i in range(n_samples):
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=temp,
                top_p=top_p,
                max_tokens=100
            )

            results.append({
                "temperature": temp,
                "top_p": top_p,
                "sample": i + 1,
                "response": response.choices[0].message.content,
                "tokens": response.usage.total_tokens,
                "finish_reason": response.choices[0].finish_reason
            })

    return results

# Exemplo de uso
results = test_parameters(
    prompt="Sugira um nome criativo para uma cafeteria",
    temperatures=[0.0, 0.7, 1.5],
    top_ps=[0.5, 0.9, 1.0],
    n_samples=3
)

# Análise dos resultados
for r in results:
    print(f"\nTemp: {r['temperature']}, Top_p: {r['top_p']}, Sample: {r['sample']}")
    print(f"  → {r['response']}")
    print(f"  Tokens: {r['tokens']}, Finish: {r['finish_reason']}")
```

#### Métricas de Avaliação

Para avaliar qual combinação funciona melhor:

1. **Diversidade**: Quantas respostas únicas foram geradas?
2. **Relevância**: Respostas atendem ao prompt?
3. **Consistência**: Qualidade varia muito entre amostras?
4. **Custo**: Tokens usados por resposta

```python
def analyze_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analisa resultados de experimentação."""
    unique_responses = len(set(r["response"] for r in results))
    avg_tokens = sum(r["tokens"] for r in results) / len(results)

    return {
        "total_samples": len(results),
        "unique_responses": unique_responses,
        "diversity_ratio": unique_responses / len(results),
        "avg_tokens": avg_tokens,
        "total_cost_estimate": (avg_tokens / 1000) * 0.002  # gpt-3.5-turbo
    }

analysis = analyze_results(results)
print(f"\n📊 Análise:")
print(f"  Diversidade: {analysis['diversity_ratio']:.1%}")
print(f"  Tokens médios: {analysis['avg_tokens']:.0f}")
print(f"  Custo estimado: ${analysis['total_cost_estimate']:.4f}")
```

## 4. Assistants API: Arquitetura Completa

A Assistants API permite criar assistentes com memória persistente, ferramentas e instruções customizadas. É ideal para chatbots, tutores virtuais e agentes inteligentes.

### 4.1. Ciclo de Vida de um Assistant

#### Arquitetura de Componentes

```
┌─────────────────────────────────────────────────────────┐
│ Assistant                                                │
│ - Instruções (system prompt)                            │
│ - Modelo (gpt-4, gpt-3.5-turbo)                        │
│ - Tools (code_interpreter, retrieval, functions)        │
│ - Files (documentos anexados)                           │
└─────────────────────────────────────────────────────────┘
                        │
                        │ cria
                        ▼
┌─────────────────────────────────────────────────────────┐
│ Thread                                                   │
│ - Conversa persistente                                  │
│ - Histórico de mensagens                                │
│ - Metadados customizados                                │
└─────────────────────────────────────────────────────────┘
                        │
                        │ adiciona
                        ▼
┌─────────────────────────────────────────────────────────┐
│ Messages                                                 │
│ - role: user | assistant                                │
│ - content: texto da mensagem                            │
│ - file_ids: arquivos anexados                           │
└─────────────────────────────────────────────────────────┘
                        │
                        │ executa
                        ▼
┌─────────────────────────────────────────────────────────┐
│ Run                                                      │
│ - Status: queued → in_progress → completed              │
│ - Steps: ações executadas                               │
│ - Tokens usados                                         │
└─────────────────────────────────────────────────────────┘
```

#### Implementação Completa

```python
from openai import OpenAI
import time

client = OpenAI()

# 1. Criar Assistant
assistant = client.beta.assistants.create(
    name="Analista de Dados Python",
    instructions="""Você é um analista de dados especializado em Python.
    Ajude o usuário a analisar dados, criar visualizações e interpretar resultados.
    Use code_interpreter quando necessário.""",
    model="gpt-4-turbo",
    tools=[{"type": "code_interpreter"}]
)

print(f"✅ Assistant criado: {assistant.id}")

# 2. Criar Thread
thread = client.beta.threads.create(
    metadata={"user_id": "user_123", "session": "data_analysis"}
)

print(f"✅ Thread criada: {thread.id}")

# 3. Adicionar Mensagem
message = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="Analise este dataset: [1, 5, 3, 8, 2, 9, 4, 7, 6]"
)

# 4. Executar Assistant
run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)

print(f"🔄 Run iniciado: {run.id}")

# 5. Aguardar Conclusão
while run.status in ["queued", "in_progress"]:
    run = client.beta.threads.runs.retrieve(
        thread_id=thread.id,
        run_id=run.id
    )
    print(f"   Status: {run.status}")
    time.sleep(1)

# 6. Verificar Status Final
if run.status == "completed":
    print("✅ Run completado!")

    # 7. Recuperar Mensagens
    messages = client.beta.threads.messages.list(
        thread_id=thread.id,
        order="asc"
    )

    for msg in messages.data:
        role = "Você" if msg.role == "user" else "Assistant"
        content = msg.content[0].text.value
        print(f"\n{role}: {content}")

elif run.status == "failed":
    print(f"❌ Run falhou: {run.last_error}")

elif run.status == "requires_action":
    print("⚠️ Run requer ação (function calling)")
```

#### Estados de um Run

| Status            | Descrição                | Ação                 |
| ----------------- | ------------------------ | -------------------- |
| `queued`          | Na fila                  | Aguardar             |
| `in_progress`     | Processando              | Aguardar             |
| `completed`       | Concluído                | Ler mensagens        |
| `requires_action` | Aguardando function call | Executar função      |
| `expired`         | Timeout (10min)          | Criar novo run       |
| `cancelling`      | Cancelando               | Aguardar             |
| `cancelled`       | Cancelado                | Criar novo run       |
| `failed`          | Erro                     | Verificar last_error |

### 4.2. Tools: Code Interpreter, Retrieval e Functions

A Assistants API oferece três tipos de ferramentas integradas.

#### Code Interpreter

Permite ao assistant executar código Python e trabalhar com arquivos.

```python
# Criar assistant com code interpreter
assistant = client.beta.assistants.create(
    name="Analista de Dados",
    instructions="Analise dados e crie visualizações usando Python.",
    model="gpt-4-turbo",
    tools=[{"type": "code_interpreter"}]
)

# Enviar dados para análise
thread = client.beta.threads.create()

message = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="""Analise estes dados de vendas:
    Janeiro: 1000, Fevereiro: 1500, Março: 1200, Abril: 1800

    Calcule a média e crie um gráfico."""
)

run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)

# O assistant pode executar código Python automaticamente
# e retornar resultados, gráficos, etc.
```

**Capacidades do Code Interpreter**:

- Executar código Python arbitrário
- Processar arquivos (CSV, JSON, Excel)
- Criar visualizações (matplotlib, seaborn)
- Realizar cálculos complexos
- Gerar arquivos de saída

#### Retrieval (Knowledge Base)

Permite ao assistant buscar informações em documentos anexados.

```python
# Upload de arquivo
file = client.files.create(
    file=open("manual_produto.pdf", "rb"),
    purpose="assistants"
)

# Criar assistant com retrieval
assistant = client.beta.assistants.create(
    name="Assistente de Suporte",
    instructions="Responda perguntas baseado no manual do produto.",
    model="gpt-4-turbo",
    tools=[{"type": "retrieval"}],
    file_ids=[file.id]
)

# O assistant pode buscar informações no PDF automaticamente
thread = client.beta.threads.create()

message = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="Como configurar o produto pela primeira vez?"
)

run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id
)
```

**Capacidades do Retrieval**:

- Busca semântica em documentos
- Suporta PDF, TXT, Markdown, código
- Chunking automático de documentos grandes
- Citações de fontes nas respostas

#### Function Calling

Permite ao assistant chamar funções externas (APIs, bancos de dados, etc.).

```python
# Definir função disponível
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Obtém a previsão do tempo para uma cidade",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Nome da cidade"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"]
                }
            },
            "required": ["city"]
        }
    }
}]

# Criar assistant com function calling
assistant = client.beta.assistants.create(
    name="Assistente de Clima",
    instructions="Ajude o usuário com informações sobre o tempo.",
    model="gpt-4-turbo",
    tools=tools
)

# Quando o assistant precisar chamar a função,
# run.status será "requires_action"
```

**Veremos function calling em detalhes na próxima seção.**

### 4.3. Gerenciamento de Estado e Persistência

Threads mantêm o contexto da conversa automaticamente.

#### Exemplo: Chatbot com Memória

```python
from openai import OpenAI
import time

client = OpenAI()

class PersistentChatbot:
    """Chatbot que mantém contexto da conversa."""

    def __init__(self, assistant_id: str):
        self.assistant_id = assistant_id
        self.thread = client.beta.threads.create()
        self.conversation_history = []

    def send_message(self, user_message: str) -> str:
        """
        Envia mensagem e retorna resposta do assistant.

        Args:
            user_message: Mensagem do usuário

        Returns:
            Resposta do assistant
        """
        # Adicionar mensagem do usuário
        client.beta.threads.messages.create(
            thread_id=self.thread.id,
            role="user",
            content=user_message
        )

        # Executar assistant
        run = client.beta.threads.runs.create(
            thread_id=self.thread.id,
            assistant_id=self.assistant_id
        )

        # Aguardar conclusão
        while run.status in ["queued", "in_progress"]:
            run = client.beta.threads.runs.retrieve(
                thread_id=self.thread.id,
                run_id=run.id
            )
            time.sleep(0.5)

        # Recuperar resposta
        messages = client.beta.threads.messages.list(
            thread_id=self.thread.id,
            order="desc",
            limit=1
        )

        response = messages.data[0].content[0].text.value

        # Salvar no histórico
        self.conversation_history.append({
            "user": user_message,
            "assistant": response
        })

        return response

    def get_history(self) -> list:
        """Retorna histórico completo da conversa."""
        return self.conversation_history

# Uso
assistant = client.beta.assistants.create(
    name="Tutor de Python",
    instructions="Você é um tutor paciente. Lembre-se do contexto anterior.",
    model="gpt-4"
)

chatbot = PersistentChatbot(assistant.id)

# Conversa com contexto
print(chatbot.send_message("O que são decorators?"))
print(chatbot.send_message("Me dê um exemplo prático"))  # Lembra do contexto
print(chatbot.send_message("E como testar isso?"))       # Lembra de tudo

# Ver histórico
for i, msg in enumerate(chatbot.get_history(), 1):
    print(f"\n--- Interação {i} ---")
    print(f"Você: {msg['user']}")
    print(f"IA: {msg['assistant'][:100]}...")
```

#### Persistência de Threads

Threads são persistidas automaticamente pela OpenAI:

```python
# Salvar thread_id para retomar depois
thread_id = thread.id
# Salvar em banco de dados, arquivo, etc.

# Retomar conversa depois (mesmo após reiniciar aplicação)
thread = client.beta.threads.retrieve(thread_id)

# Adicionar nova mensagem na mesma thread
message = client.beta.threads.messages.create(
    thread_id=thread_id,
    role="user",
    content="Continuando nossa conversa anterior..."
)
```

**Importante**: Threads são mantidas por 60 dias de inatividade.

### 4.4. Debugging de Assistants

Quando algo não funciona como esperado, use estas técnicas:

#### Inspecionando Steps de um Run

```python
# Após executar um run
run = client.beta.threads.runs.retrieve(
    thread_id=thread.id,
    run_id=run.id
)

# Listar steps executados
steps = client.beta.threads.runs.steps.list(
    thread_id=thread.id,
    run_id=run.id
)

print(f"Total de steps: {len(steps.data)}")

for step in steps.data:
    print(f"\nStep {step.id}:")
    print(f"  Tipo: {step.type}")
    print(f"  Status: {step.status}")

    if step.type == "tool_calls":
        for tool_call in step.step_details.tool_calls:
            print(f"  Tool: {tool_call.type}")
            if tool_call.type == "code_interpreter":
                print(f"  Código: {tool_call.code_interpreter.input}")
                print(f"  Output: {tool_call.code_interpreter.outputs}")
```

#### Tratamento de Erros

```python
from openai import OpenAIError

def safe_run_assistant(thread_id: str, assistant_id: str, max_wait: int = 60) -> dict:
    """
    Executa assistant com timeout e tratamento de erros.

    Args:
        thread_id: ID da thread
        assistant_id: ID do assistant
        max_wait: Tempo máximo de espera em segundos

    Returns:
        Dict com status e resposta ou erro
    """
    try:
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )

        elapsed = 0
        while run.status in ["queued", "in_progress"] and elapsed < max_wait:
            time.sleep(1)
            elapsed += 1

            run = client.beta.threads.runs.retrieve(
                thread_id=thread_id,
                run_id=run.id
            )

        if run.status == "completed":
            messages = client.beta.threads.messages.list(
                thread_id=thread_id,
                order="desc",
                limit=1
            )

            return {
                "success": True,
                "response": messages.data[0].content[0].text.value,
                "tokens": run.usage.total_tokens if run.usage else 0
            }

        elif run.status == "failed":
            return {
                "success": False,
                "error": run.last_error.message if run.last_error else "Unknown error"
            }

        elif run.status == "expired":
            return {
                "success": False,
                "error": f"Run expirou após {max_wait}s"
            }

        else:
            return {
                "success": False,
                "error": f"Status inesperado: {run.status}"
            }

    except OpenAIError as e:
        return {
            "success": False,
            "error": f"Erro na API: {str(e)}"
        }

# Uso
result = safe_run_assistant(thread.id, assistant.id)

if result["success"]:
    print(f"Resposta: {result['response']}")
    print(f"Tokens: {result['tokens']}")
else:
    print(f"Erro: {result['error']}")
```

### 4.5. Exemplo Completo: Tutor Interativo

```python
from openai import OpenAI
import time
from typing import Optional

client = OpenAI()

class InteractiveTutor:
    """Tutor interativo com Assistants API."""

    def __init__(self, subject: str = "Python"):
        """Inicializa tutor para um assunto específico."""
        self.assistant = client.beta.assistants.create(
            name=f"Tutor de {subject}",
            instructions=f"""Você é um tutor paciente especializado em {subject}.

            Regras:
            1. Explique conceitos de forma clara e progressiva
            2. Use exemplos práticos sempre que possível
            3. Faça perguntas para verificar compreensão
            4. Adapte explicações ao nível do aluno
            5. Mantenha contexto de perguntas anteriores""",
            model="gpt-4",
            tools=[{"type": "code_interpreter"}]
        )

        self.thread = None
        self.message_count = 0

    def start_session(self) -> str:
        """Inicia nova sessão de tutoria."""
        self.thread = client.beta.threads.create()
        self.message_count = 0
        return f"Sessão iniciada! Thread: {self.thread.id}"

    def ask(self, question: str) -> str:
        """
        Faz uma pergunta ao tutor.

        Args:
            question: Pergunta do aluno

        Returns:
            Resposta do tutor
        """
        if not self.thread:
            self.start_session()

        # Adicionar mensagem
        client.beta.threads.messages.create(
            thread_id=self.thread.id,
            role="user",
            content=question
        )

        # Executar
        run = client.beta.threads.runs.create(
            thread_id=self.thread.id,
            assistant_id=self.assistant.id
        )

        # Aguardar
        while run.status in ["queued", "in_progress"]:
            run = client.beta.threads.runs.retrieve(
                thread_id=self.thread.id,
                run_id=run.id
            )
            time.sleep(0.5)

        # Recuperar resposta
        messages = client.beta.threads.messages.list(
            thread_id=self.thread.id,
            order="desc",
            limit=1
        )

        self.message_count += 1
        return messages.data[0].content[0].text.value

    def get_session_stats(self) -> dict:
        """Retorna estatísticas da sessão."""
        return {
            "thread_id": self.thread.id if self.thread else None,
            "assistant_id": self.assistant.id,
            "messages_sent": self.message_count
        }

# Uso prático
tutor = InteractiveTutor("Python")
tutor.start_session()

print("=== Sessão de Tutoria ===\n")

# Pergunta 1
resposta1 = tutor.ask("O que são list comprehensions?")
print(f"Tutor: {resposta1}\n")

# Pergunta 2 (com contexto)
resposta2 = tutor.ask("Me dê um exemplo prático disso")
print(f"Tutor: {resposta2}\n")

# Pergunta 3 (com contexto completo)
resposta3 = tutor.ask("Como isso se compara com um loop for?")
print(f"Tutor: {resposta3}\n")

# Estatísticas
stats = tutor.get_session_stats()
print(f"\n📊 Estatísticas: {stats['messages_sent']} mensagens enviadas")
```

### 4.6. Boas Práticas com Assistants

#### 1. Reutilize Assistants

```python
# ❌ Evite criar assistant a cada requisição
def handle_request(user_message):
    assistant = client.beta.assistants.create(...)  # Caro e lento
    # ...

# ✅ Crie uma vez, reutilize
ASSISTANT_ID = "asst_..."  # Salvar em config

def handle_request(user_message):
    assistant = client.beta.assistants.retrieve(ASSISTANT_ID)
    # ...
```

#### 2. Gerencie Threads por Usuário

```python
# Estrutura recomendada
user_threads = {
    "user_123": "thread_abc...",
    "user_456": "thread_def...",
}

def get_or_create_thread(user_id: str) -> str:
    """Retorna thread existente ou cria nova."""
    if user_id in user_threads:
        return user_threads[user_id]

    thread = client.beta.threads.create()
    user_threads[user_id] = thread.id
    return thread.id
```

#### 3. Implemente Timeouts

```python
# ✅ Sempre use timeout para evitar espera infinita
MAX_WAIT = 60  # segundos

elapsed = 0
while run.status in ["queued", "in_progress"] and elapsed < MAX_WAIT:
    time.sleep(1)
    elapsed += 1
    run = client.beta.threads.runs.retrieve(thread_id, run_id)

if elapsed >= MAX_WAIT:
    # Cancelar run
    client.beta.threads.runs.cancel(thread_id=thread_id, run_id=run.id)
    print("⚠️ Timeout - run cancelado")
```

#### 4. Monitore Custos

```python
# Rastrear tokens usados
total_tokens = 0

if run.status == "completed" and run.usage:
    total_tokens += run.usage.total_tokens
    print(f"Tokens desta run: {run.usage.total_tokens}")
    print(f"Total acumulado: {total_tokens}")
```

## 5. Diferença entre Modelos

| Modelo        | Contexto    | Custo | Uso Ideal                    |
| ------------- | ----------- | ----- | ---------------------------- |
| gpt-4-turbo   | 128k tokens | $$$   | Análise de documentos longos |
| gpt-4         | 8k tokens   | $$$   | Raciocínio complexo          |
| gpt-3.5-turbo | 16k tokens  | $     | Chatbots, tarefas simples    |
| gpt-4o        | 128k tokens | $$    | Multimodal (texto + imagem)  |

## 6. Calculando Custos

```python
def calcular_custo(prompt_tokens, completion_tokens, modelo="gpt-4"):
    precos = {
        "gpt-4": {"input": 0.03, "output": 0.06},  # por 1k tokens
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002}
    }

    custo_input = (prompt_tokens / 1000) * precos[modelo]["input"]
    custo_output = (completion_tokens / 1000) * precos[modelo]["output"]

    return custo_input + custo_output

# Exemplo
usage = response.usage
custo = calcular_custo(usage.prompt_tokens, usage.completion_tokens)
print(f"Custo da requisição: ${custo:.4f}")
```

## 7. Batch Processing

Para processar grandes volumes com desconto de 50%:

```python
# Criar arquivo JSONL
with open("batch_requests.jsonl", "w") as f:
    for i, pergunta in enumerate(perguntas):
        request = {
            "custom_id": f"request-{i}",
            "method": "POST",
            "url": "/v1/chat/completions",
            "body": {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": pergunta}]
            }
        }
        f.write(json.dumps(request) + "\n")

# Enviar batch
batch_file = client.files.create(
    file=open("batch_requests.jsonl", "rb"),
    purpose="batch"
)

batch = client.batches.create(
    input_file_id=batch_file.id,
    endpoint="/v1/chat/completions",
    completion_window="24h"
)
```

## 8. Prompt Engineering na Prática

### Prompt Template Reutilizável

```python
class PromptTemplate:
    def __init__(self, template):
        self.template = template

    def format(self, **kwargs):
        return self.template.format(**kwargs)

# Uso
template = PromptTemplate(
    "Analise o sentimento do seguinte texto:\n\n{texto}\n\nClassifique como: Positivo, Negativo ou Neutro."
)

texto_usuario = "Adorei o atendimento, mas o produto chegou com defeito."
prompt = template.format(texto=texto_usuario)

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": prompt}]
)
```

## 9. Tratamento de Erros

```python
from openai import OpenAIError, RateLimitError, APIError

try:
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": "Olá"}]
    )
except RateLimitError:
    print("Limite de requisições atingido. Aguarde alguns segundos.")
except APIError as e:
    print(f"Erro na API: {e}")
except OpenAIError as e:
    print(f"Erro geral: {e}")
```

## 10. Boas Práticas

1. **Cache de Respostas:** Armazene respostas comuns para evitar custos repetidos
2. **Retry Logic:** Implemente tentativas automáticas com backoff exponencial
3. **Monitoramento:** Registre tokens usados e custos em logs
4. **Validação:** Sempre valide e sanitize inputs do usuário
5. **Fallbacks:** Tenha respostas padrão para quando a API falhar

## Exercício Prático

Crie um sistema de análise de sentimentos que:

1. Recebe uma lista de reviews de produtos
2. Classifica cada review (Positivo/Negativo/Neutro)
3. Calcula o custo total da operação
4. Salva os resultados em um arquivo JSON

```python
reviews = [
    "Produto excelente, superou expectativas!",
    "Péssima qualidade, não recomendo.",
    "Normal, nada de especial."
]

# Seu código aqui
```

---

### Resumo do Aprendizado

- A API da OpenAI oferece controle total sobre parâmetros de geração
- Assistants API permite criar conversas contextuais persistentes
- Diferentes modelos têm trade-offs entre custo, velocidade e capacidade
- Batch processing reduz custos em 50% para tarefas não urgentes
- Prompt templates e tratamento de erros são essenciais para produção
