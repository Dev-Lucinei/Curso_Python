#!/usr/bin/env python3
"""
Script para adicionar a lição sobre OpenAI API ao curso especialista-ia.
Mantém a ordem correta e renumera as lições seguintes.

Aplica princípios SOLID:
- SRP: Funções separadas para leitura, validação, inserção e escrita
- OCP: Estrutura de dados extensível para novas lições
- DRY: Reutilização de lógica de manipulação de JSON
"""

import json
import sys
from pathlib import Path

# Configurações
LESSONS_FILE = Path("projects/data/especialista-ia/lessons.json")
COURSE_ID = "especialista-ia"

# Nova lição a ser adicionada
NEW_LESSON = {
    "id": "ia-openai-api",
    "course_id": COURSE_ID,
    "title": "GPT e Python: Criando Ferramentas com a API",
    "order": 24,
    "description": "Domine a API da OpenAI para criar aplicações inteligentes com controle total sobre parâmetros, custos e comportamento.",
    "learning_objectives": [
        "Configurar e autenticar com a API da OpenAI",
        "Manipular parâmetros como temperature, max_tokens e top_p",
        "Implementar Assistants e Threads para conversas contextuais",
        "Calcular e otimizar custos de uso da API",
        "Processar informações em lote (batch processing)",
    ],
    "key_concepts": [
        "API Keys e Autenticação",
        "Parâmetros de Geração",
        "Assistants API",
        "Threads e Mensagens",
        "Batch Processing",
        "Gestão de Custos",
    ],
    "content": """# GPT e Python: Criando Ferramentas com a API

Usar o ChatGPT pela interface web é apenas o começo. O verdadeiro poder está em integrar a inteligência da OpenAI diretamente em suas aplicações Python.

## 1. Configuração Inicial

### Instalação da Biblioteca

```python
pip install openai
```

### Autenticação com API Key

```python
from openai import OpenAI
import os

# Método 1: Variável de ambiente (recomendado)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Método 2: Hardcoded (NÃO recomendado para produção)
client = OpenAI(api_key="sk-...")
```

**⚠️ Segurança:** Nunca commite API keys no Git. Use `.env` files ou gerenciadores de secrets.

## 2. Primeira Interação com a API

```python
response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": "Você é um assistente técnico especializado em Python."},
        {"role": "user", "content": "Como criar uma lista de números pares de 0 a 20?"}
    ]
)

print(response.choices[0].message.content)
```

### Estrutura da Resposta

A API retorna um objeto JSON com informações sobre a resposta, incluindo o conteúdo gerado, tokens usados e metadados.

## 3. Parâmetros Essenciais

### Temperature (0.0 - 2.0)

Controla a aleatoriedade das respostas. Temperature baixa (0.0) gera respostas determinísticas, ideal para código e fatos. Temperature alta (1.5-2.0) gera respostas criativas.

### Max Tokens

Limita o tamanho da resposta para controlar custos e garantir respostas concisas.

### Top P (Nucleus Sampling)

Alternativa à temperature para controlar diversidade das respostas.

### Frequency e Presence Penalty

Reduzem repetições e incentivam novos tópicos na geração de texto.

## 4. Assistants API: Conversas Contextuais

A Assistants API permite criar assistentes com memória persistente, ferramentas e instruções customizadas.

### Componentes Principais:
- **Assistant**: Configuração do comportamento e ferramentas
- **Thread**: Conversa persistente
- **Messages**: Mensagens trocadas na conversa
- **Runs**: Execuções do assistant

## 5. Diferença entre Modelos

| Modelo | Contexto | Custo | Uso Ideal |
|--------|----------|-------|-----------|
| gpt-4-turbo | 128k tokens | $ | Análise de documentos longos |
| gpt-4 | 8k tokens | $ | Raciocínio complexo |
| gpt-3.5-turbo | 16k tokens | $ | Chatbots, tarefas simples |
| gpt-4o | 128k tokens | $ | Multimodal (texto + imagem) |

## 6. Calculando Custos

É essencial monitorar o uso de tokens para controlar custos. A API retorna informações de uso em cada resposta.

```python
def calcular_custo(prompt_tokens, completion_tokens, modelo="gpt-4"):
    precos = {
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002}
    }
    custo_input = (prompt_tokens / 1000) * precos[modelo]["input"]
    custo_output = (completion_tokens / 1000) * precos[modelo]["output"]
    return custo_input + custo_output
```

## 7. Batch Processing

Para processar grandes volumes, use batch processing com desconto de 50% nos custos.

## 8. Prompt Engineering na Prática

Use templates reutilizáveis para padronizar interações e facilitar manutenção.

## 9. Tratamento de Erros

Implemente tratamento robusto para erros de API, rate limits e falhas de rede.

## 10. Boas Práticas

1. Cache de respostas comuns
2. Retry logic com backoff exponencial
3. Monitoramento de tokens e custos
4. Validação de inputs
5. Fallbacks para falhas de API

---

### Resumo do Aprendizado

- A API da OpenAI oferece controle total sobre parâmetros de geração
- Assistants API permite criar conversas contextuais persistentes
- Diferentes modelos têm trade-offs entre custo, velocidade e capacidade
- Batch processing reduz custos em 50% para tarefas não urgentes
- Prompt templates e tratamento de erros são essenciais para produção""",
    "examples": [],
    "summary": "- A API da OpenAI oferece controle total sobre parâmetros de geração\\n- Assistants API permite criar conversas contextuais persistentes\\n- Diferentes modelos têm trade-offs entre custo, velocidade e capacidade\\n- Batch processing reduz custos em 50% para tarefas não urgentes\\n- Prompt templates e tratamento de erros são essenciais para produção",
    "estimated_time_minutes": 90,
}


def load_lessons(file_path: Path) -> list[dict]:
    """
    Carrega lições existentes do arquivo JSON.

    Args:
        file_path: Caminho do arquivo de lições

    Returns:
        Lista de lições existentes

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


def lesson_exists(lessons: list[dict], lesson_id: str) -> bool:
    """
    Verifica se uma lição já existe na lista.

    Args:
        lessons: Lista de lições existentes
        lesson_id: ID da lição a verificar

    Returns:
        True se a lição já existe, False caso contrário
    """
    return any(lesson["id"] == lesson_id for lesson in lessons)


def find_insertion_index(lessons: list[dict], target_order: int) -> int:
    """
    Encontra o índice de inserção baseado na ordem desejada.

    Args:
        lessons: Lista de lições existentes
        target_order: Ordem desejada para a nova lição

    Returns:
        Índice onde a lição deve ser inserida
    """
    for i, lesson in enumerate(lessons):
        if lesson["order"] >= target_order:
            return i
    return len(lessons)


def renumber_lessons(lessons: list[dict], start_index: int) -> int:
    """
    Renumera lições a partir de um índice específico.

    Args:
        lessons: Lista de lições (modificada in-place)
        start_index: Índice a partir do qual renumerar

    Returns:
        Quantidade de lições renumeradas
    """
    count = 0
    for lesson in lessons[start_index:]:
        lesson["order"] += 1
        count += 1
    return count


def save_lessons(file_path: Path, lessons: list[dict]) -> None:
    """
    Salva lições no arquivo JSON.

    Args:
        file_path: Caminho do arquivo de lições
        lessons: Lista completa de lições

    Raises:
        SystemExit: Se houver erro ao salvar o arquivo
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(lessons, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"❌ Erro ao salvar arquivo: {e}", file=sys.stderr)
        sys.exit(1)


def print_summary(lesson: dict, total_lessons: int, renumbered_count: int) -> None:
    """
    Exibe resumo da operação.

    Args:
        lesson: Lição adicionada
        total_lessons: Total de lições após adição
        renumbered_count: Quantidade de lições renumeradas
    """
    print(f"\n✅ Lição '{lesson['title']}' adicionada com sucesso!")
    print(f"📍 Posição: order {lesson['order']}")
    print(f"📝 Total de lições: {total_lessons}")
    print(f"🔄 Lições renumeradas: {renumbered_count}")


def main():
    """Função principal para adicionar lição."""
    print("=" * 60)
    print("  Adicionando Lição: OpenAI API")
    print("=" * 60)
    print(f"\n📂 Arquivo: {LESSONS_FILE}")
    print(f"📚 Curso: {COURSE_ID}")
    print(f"🎯 Ordem: {NEW_LESSON['order']}\n")

    # Carregar lições existentes
    lessons = load_lessons(LESSONS_FILE)

    # Verificar se a lição já existe
    if lesson_exists(lessons, NEW_LESSON["id"]):
        print(f"⚠️  Lição '{NEW_LESSON['id']}' já existe no arquivo.")
        return

    # Encontrar posição de inserção
    insert_index = find_insertion_index(lessons, NEW_LESSON["order"])

    # Renumerar lições seguintes
    renumbered_count = renumber_lessons(lessons, insert_index)

    # Inserir nova lição
    lessons.insert(insert_index, NEW_LESSON)

    # Salvar arquivo atualizado
    save_lessons(LESSONS_FILE, lessons)

    # Exibir resumo
    print_summary(NEW_LESSON, len(lessons), renumbered_count)
    print(f"\n{'=' * 60}")


if __name__ == "__main__":
    main()
