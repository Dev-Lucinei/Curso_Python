#!/usr/bin/env python3
"""
Script para adicionar exercícios práticos da lição OpenAI API.

Aplica princípios SOLID:
- SRP: Funções separadas para leitura, validação e escrita
- OCP: Estrutura de dados extensível para novos exercícios
- DRY: Reutilização de lógica de manipulação de JSON
"""

import json
import sys
from pathlib import Path

# Configurações
EXERCISES_FILE = Path("projects/data/especialista-ia/exercises.json")
LESSON_ID = "ia-openai-api"
LEVEL = "especialista"

# Definições de exercícios
NEW_EXERCISES = [
    {
        "id": "ex-ia-openai-api-1",
        "lesson_id": LESSON_ID,
        "title": "Configuração e Primeira Chamada à API",
        "description": "Configure a biblioteca OpenAI e faça sua primeira chamada à API para gerar uma resposta simples.",
        "difficulty": "Fácil",
        "order": 1,
        "instructions": """# Exercício 1: Configuração e Primeira Chamada

## Objetivo
Configurar o ambiente e fazer sua primeira chamada bem-sucedida à API da OpenAI.

## Passos

1. Instale a biblioteca OpenAI:
```bash
pip install openai
```

2. Configure sua API key (use variável de ambiente ou Colab Secrets)

3. Crie um script que:
   - Inicializa o cliente OpenAI
   - Faz uma chamada simples perguntando "Qual a diferença entre lista e tupla em Python?"
   - Exibe a resposta formatada

## Dicas
- Use `os.getenv()` para carregar a API key de forma segura
- Comece com o modelo `gpt-3.5-turbo` para economizar
- Capture e trate possíveis erros de autenticação

## Entrega
Cole o código completo e a resposta gerada pela IA.""",
        "initial_code": "from openai import OpenAI\nimport os\n\n# Seu código aqui\n",
        "solution_code": 'from openai import OpenAI\nimport os\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\nresponse = client.chat.completions.create(\n    model="gpt-3.5-turbo",\n    messages=[\n        {"role": "user", "content": "Qual a diferença entre lista e tupla em Python?"}\n    ]\n)\n\nprint(response.choices[0].message.content)',
        "test_code": "assert True  # Verificação manual necessária",
        "level": LEVEL,
    },
    {
        "id": "ex-ia-openai-api-2",
        "lesson_id": LESSON_ID,
        "title": "Experimentando com Parâmetros",
        "description": "Explore como diferentes parâmetros (temperature, max_tokens) afetam as respostas da IA.",
        "difficulty": "Médio",
        "order": 2,
        "instructions": """# Exercício 2: Experimentando com Parâmetros

## Objetivo
Entender na prática como temperature e max_tokens influenciam as respostas.

## Desafio

Crie um script que gera 3 respostas diferentes para o mesmo prompt:
"Sugira um nome criativo para uma startup de IA"

**Configurações:**
1. Temperature 0.0 (determinística)
2. Temperature 1.0 (balanceada)
3. Temperature 1.8 (muito criativa)

Para cada resposta:
- Exiba o nome sugerido
- Mostre quantos tokens foram usados
- Calcule o custo aproximado

## Dicas
- Use um loop para evitar repetição de código
- Acesse `response.usage` para ver tokens
- Preço do gpt-3.5-turbo: $0.0015 por 1k tokens de input, $0.002 por 1k de output

## Entrega
Cole o código e compare as 3 respostas. Qual temperature gerou o nome mais interessante?""",
        "initial_code": 'from openai import OpenAI\nimport os\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\n# Seu código aqui\n',
        "solution_code": 'from openai import OpenAI\nimport os\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\ntemperatures = [0.0, 1.0, 1.8]\nprompt = "Sugira um nome criativo para uma startup de IA"\n\nfor temp in temperatures:\n    response = client.chat.completions.create(\n        model="gpt-3.5-turbo",\n        messages=[{"role": "user", "content": prompt}],\n        temperature=temp\n    )\n    \n    content = response.choices[0].message.content\n    usage = response.usage\n    custo = (usage.prompt_tokens / 1000 * 0.0015) + (usage.completion_tokens / 1000 * 0.002)\n    \n    print(f"\\n--- Temperature: {temp} ---")\n    print(f"Resposta: {content}")\n    print(f"Tokens: {usage.total_tokens}")\n    print(f"Custo: ${custo:.6f}")',
        "test_code": "assert True  # Verificação manual necessária",
        "level": LEVEL,
    },
    {
        "id": "ex-ia-openai-api-3",
        "lesson_id": LESSON_ID,
        "title": "Sistema de Análise de Sentimentos",
        "description": "Construa um sistema completo que analisa sentimentos de reviews e calcula custos.",
        "difficulty": "Médio",
        "order": 3,
        "instructions": """# Exercício 3: Sistema de Análise de Sentimentos

## Objetivo
Criar um sistema profissional de análise de sentimentos com controle de custos.

## Especificações

Crie um programa que:

1. Recebe uma lista de reviews de produtos
2. Para cada review, usa a API para classificar como: Positivo, Negativo ou Neutro
3. Salva os resultados em um arquivo JSON com a estrutura:
```json
{
  "reviews": [
    {
      "texto": "...",
      "sentimento": "Positivo",
      "confianca": "alta"
    }
  ],
  "estatisticas": {
    "total": 5,
    "positivos": 3,
    "negativos": 1,
    "neutros": 1,
    "custo_total": 0.0045
  }
}
```

## Reviews para Testar
```python
reviews = [
    "Produto excelente, superou expectativas!",
    "Péssima qualidade, não recomendo.",
    "Normal, nada de especial.",
    "Adorei! Melhor compra do ano.",
    "Chegou com defeito, mas o atendimento resolveu rápido."
]
```

## Dicas
- Use um prompt claro: "Classifique o sentimento como: Positivo, Negativo ou Neutro"
- Use temperature=0 para respostas consistentes
- Implemente tratamento de erros (try/except)
- Use `json.dump()` para salvar o arquivo

## Entrega
Cole o código completo e o arquivo JSON gerado.""",
        "initial_code": 'from openai import OpenAI\nimport os\nimport json\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\nreviews = [\n    "Produto excelente, superou expectativas!",\n    "Péssima qualidade, não recomendo.",\n    "Normal, nada de especial.",\n    "Adorei! Melhor compra do ano.",\n    "Chegou com defeito, mas o atendimento resolveu rápido."\n]\n\n# Seu código aqui\n',
        "solution_code": 'from openai import OpenAI\nimport os\nimport json\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\nreviews = [\n    "Produto excelente, superou expectativas!",\n    "Péssima qualidade, não recomendo.",\n    "Normal, nada de especial.",\n    "Adorei! Melhor compra do ano.",\n    "Chegou com defeito, mas o atendimento resolveu rápido."\n]\n\nresultados = []\ncusto_total = 0\n\nfor review in reviews:\n    try:\n        response = client.chat.completions.create(\n            model="gpt-3.5-turbo",\n            messages=[\n                {"role": "system", "content": "Classifique o sentimento como: Positivo, Negativo ou Neutro. Responda apenas com uma palavra."},\n                {"role": "user", "content": review}\n            ],\n            temperature=0\n        )\n        \n        sentimento = response.choices[0].message.content.strip()\n        usage = response.usage\n        custo = (usage.prompt_tokens / 1000 * 0.0015) + (usage.completion_tokens / 1000 * 0.002)\n        custo_total += custo\n        \n        resultados.append({\n            "texto": review,\n            "sentimento": sentimento,\n            "confianca": "alta"\n        })\n    except Exception as e:\n        print(f"Erro ao processar review: {e}")\n\ncontagem = {"Positivo": 0, "Negativo": 0, "Neutro": 0}\nfor r in resultados:\n    sentimento = r["sentimento"]\n    if sentimento in contagem:\n        contagem[sentimento] += 1\n\noutput = {\n    "reviews": resultados,\n    "estatisticas": {\n        "total": len(resultados),\n        "positivos": contagem["Positivo"],\n        "negativos": contagem["Negativo"],\n        "neutros": contagem["Neutro"],\n        "custo_total": round(custo_total, 6)\n    }\n}\n\nwith open("analise_sentimentos.json", "w", encoding="utf-8") as f:\n    json.dump(output, f, ensure_ascii=False, indent=2)\n\nprint(json.dumps(output, ensure_ascii=False, indent=2))',
        "test_code": "assert True  # Verificação manual necessária",
        "level": LEVEL,
    },
    {
        "id": "ex-ia-openai-api-4",
        "lesson_id": LESSON_ID,
        "title": "Chatbot com Memória (Assistants API)",
        "description": "Crie um chatbot que mantém contexto da conversa usando Threads.",
        "difficulty": "Avançado",
        "order": 4,
        "instructions": """# Exercício 4: Chatbot com Memória

## Objetivo
Implementar um chatbot que lembra do contexto da conversa usando a Assistants API.

## Desafio

Crie um chatbot de tutor de Python que:

1. Cria um Assistant com instruções personalizadas
2. Mantém uma Thread (conversa) ativa
3. Permite múltiplas perguntas na mesma sessão
4. Exibe o histórico completo ao final

## Funcionalidades Esperadas

- O usuário pode fazer várias perguntas
- O assistant lembra de perguntas anteriores
- Digite "sair" para encerrar e ver o histórico
- Exiba "IA pensando..." enquanto processa

## Exemplo de Uso
```
Você: O que são decorators?
IA: Decorators são funções que modificam...

Você: Me dê um exemplo prático
IA: Baseado no conceito que expliquei, aqui está um exemplo...

Você: sair
=== Histórico da Conversa ===
...
```

## Dicas
- Use `client.beta.assistants.create()`
- Use `client.beta.threads.create()`
- Implemente um loop while para múltiplas perguntas
- Use `time.sleep()` para aguardar o processamento

## Entrega
Cole o código completo e um exemplo de conversa com pelo menos 3 perguntas encadeadas.""",
        "initial_code": 'from openai import OpenAI\nimport os\nimport time\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\n# Seu código aqui\n',
        "solution_code": 'from openai import OpenAI\nimport os\nimport time\n\nclient = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n\n# Criar Assistant\nassistant = client.beta.assistants.create(\n    name="Tutor de Python",\n    instructions="Você é um tutor paciente que explica conceitos de Python com exemplos práticos. Mantenha contexto das perguntas anteriores.",\n    model="gpt-4o-mini"\n)\n\n# Criar Thread\nthread = client.beta.threads.create()\n\nprint("=== Chatbot Tutor de Python ===")\nprint("(Digite \'sair\' para encerrar)\\n")\n\nwhile True:\n    pergunta = input("Você: ")\n    \n    if pergunta.lower() == "sair":\n        break\n    \n    # Adicionar mensagem\n    client.beta.threads.messages.create(\n        thread_id=thread.id,\n        role="user",\n        content=pergunta\n    )\n    \n    # Executar\n    print("IA pensando...")\n    run = client.beta.threads.runs.create(\n        thread_id=thread.id,\n        assistant_id=assistant.id\n    )\n    \n    # Aguardar conclusão\n    while run.status != "completed":\n        run = client.beta.threads.runs.retrieve(\n            thread_id=thread.id,\n            run_id=run.id\n        )\n        time.sleep(1)\n    \n    # Recuperar resposta\n    messages = client.beta.threads.messages.list(thread_id=thread.id)\n    resposta = messages.data[0].content[0].text.value\n    print(f"IA: {resposta}\\n")\n\nprint("\\n=== Histórico da Conversa ===")\nmessages = client.beta.threads.messages.list(thread_id=thread.id)\nfor msg in reversed(messages.data):\n    role = "Você" if msg.role == "user" else "IA"\n    content = msg.content[0].text.value\n    print(f"{role}: {content}\\n")',
        "test_code": "assert True  # Verificação manual necessária",
        "level": LEVEL,
    },
]


def load_exercises(file_path: Path) -> list[dict]:
    """
    Carrega exercícios existentes do arquivo JSON.

    Args:
        file_path: Caminho do arquivo de exercícios

    Returns:
        Lista de exercícios existentes

    Raises:
        SystemExit: Se o arquivo não existir ou JSON for inválido
    """
    if not file_path.exists():
        print(f"❌ Arquivo não encontrado: {file_path}", file=sys.stderr)
        sys.exit(1)

    try:
        with open(file_path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao ler JSON: {e}", file=sys.stderr)
        sys.exit(1)


def filter_new_exercises(exercises: list[dict], new_exercises: list[dict]) -> list[dict]:
    """
    Filtra exercícios que ainda não existem no arquivo.

    Args:
        exercises: Lista de exercícios existentes
        new_exercises: Lista de novos exercícios a adicionar

    Returns:
        Lista de exercícios que ainda não existem
    """
    existing_ids = {ex["id"] for ex in exercises}
    return [ex for ex in new_exercises if ex["id"] not in existing_ids]


def save_exercises(file_path: Path, exercises: list[dict]) -> None:
    """
    Salva exercícios no arquivo JSON.

    Args:
        file_path: Caminho do arquivo de exercícios
        exercises: Lista completa de exercícios

    Raises:
        SystemExit: Se houver erro ao salvar o arquivo
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(exercises, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"❌ Erro ao salvar arquivo: {e}", file=sys.stderr)
        sys.exit(1)


def print_summary(new_exercises: list[dict], total_exercises: int) -> None:
    """
    Exibe resumo da operação.

    Args:
        new_exercises: Lista de exercícios adicionados
        total_exercises: Total de exercícios após adição
    """
    print(f"\n✅ {len(new_exercises)} exercício(s) adicionado(s) com sucesso!")
    for ex in new_exercises:
        print(f"   - {ex['title']} (Dificuldade: {ex['difficulty']})")
    print(f"📝 Total de exercícios: {total_exercises}")


def main():
    """Função principal para adicionar exercícios."""
    print("=" * 60)
    print("  Adicionando Exercícios: OpenAI API")
    print("=" * 60)
    print(f"\n📂 Arquivo: {EXERCISES_FILE}")
    print(f"📚 Lição: {LESSON_ID}")
    print(f"🎯 Nível: {LEVEL}\n")

    # Carregar exercícios existentes
    exercises = load_exercises(EXERCISES_FILE)

    # Filtrar novos exercícios
    new_exercises = filter_new_exercises(exercises, NEW_EXERCISES)

    if not new_exercises:
        print("⚠️  Todos os exercícios já existem no arquivo.")
        return

    # Adicionar e salvar
    exercises.extend(new_exercises)
    save_exercises(EXERCISES_FILE, exercises)

    # Exibir resumo
    print_summary(new_exercises, len(exercises))
    print(f"\n{'=' * 60}")


if __name__ == "__main__":
    main()
