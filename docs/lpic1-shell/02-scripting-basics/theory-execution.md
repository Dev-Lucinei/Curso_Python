---
id: lpic1-execution
course_id: shell-script
title: 'Execução, Permissões e Variáveis Especiais'
order: 6
description: 'Aprenda a executar scripts de diferentes formas, gerenciar permissões com chmod e dominar variáveis especiais de argumentos — LPIC-1 105.2.'
learning_objectives:
    - 'Tornar um script executável com chmod.'
    - 'Diferenciar as formas de execução: ./, bash, source.'
    - 'Usar variáveis especiais de argumentos ($0, $1, $@, $#).'
    - 'Entender códigos de saída ($?, exit).'
key_concepts:
    - 'chmod'
    - 'Permissões'
    - './'
    - 'source'
    - '$0, $1, $2'
    - '$@, $*, $#'
    - '$?'
    - 'exit'
estimated_time_minutes: 25
---

# Execução, Permissões e Variáveis Especiais

## Tornando um Script Executável: `chmod`

Um script recém-criado **não tem permissão de execução** por padrão. É preciso adicioná-la:

```bash
# Verificar permissões atuais
ls -l meu_script.sh
# -rw-rw-r-- 1 user user 45 fev 20 14:00 meu_script.sh
#  ↑ Sem 'x' = não executável

# Dar permissão de execução ao dono
chmod u+x meu_script.sh

# Verificar novamente
ls -l meu_script.sh
# -rwxrw-r-- 1 user user 45 fev 20 14:00 meu_script.sh
#  ↑↑↑ 'x' adicionado!

# Alternativas com chmod
chmod +x script.sh         # Execução para todos
chmod 755 script.sh        # rwxr-xr-x (padrão para scripts compartilhados)
chmod 700 script.sh        # rwx------ (apenas o dono)
```

> **📝 LPIC-1:** `chmod u+x` é a forma mais cirúrgica. `chmod +x` dá permissão para todos. A prova pode cobrar a notação octal (755, 700).

## Três Formas de Executar um Script

### 1. Execução direta: `./script.sh`

```bash
chmod +x script.sh
./script.sh
```

- ✅ Requer permissão de execução (`+x`)
- ✅ Usa o Shebang para escolher o interpretador
- ✅ Executa em **subshell** (não afeta o shell atual)

### 2. Chamando o interpretador: `bash script.sh`

```bash
bash script.sh
sh script.sh
```

- ✅ **Não** requer permissão de execução
- ⚠️ Ignora o Shebang (usa o interpretador especificado)
- ✅ Executa em **subshell**

### 3. Sourcing: `source script.sh` ou `. script.sh`

```bash
source script.sh
. script.sh
```

- ✅ **Não** requer permissão de execução
- ⚠️ Executa no **shell atual** (variáveis e funções ficam disponíveis)
- Ideal para carregar configurações

### Comparação das Três Formas

| Característica      | `./script.sh` | `bash script.sh` | `source script.sh`   |
| ------------------- | ------------- | ---------------- | -------------------- |
| Precisa de `+x`     | ✅ Sim        | ❌ Não           | ❌ Não               |
| Usa Shebang         | ✅ Sim        | ❌ Não           | ❌ Não               |
| Executa em subshell | ✅ Sim        | ✅ Sim           | ❌ Não (shell atual) |
| Variáveis persistem | ❌ Não        | ❌ Não           | ✅ Sim               |

> **⚠️ LPIC-1:** Essa tabela é **frequentemente cobrada**. Memorize-a!

## Variáveis Especiais de Argumentos

Quando um script recebe argumentos na linha de comando, o Bash os armazena em variáveis especiais:

```bash
#!/bin/bash
# Salve como: args_demo.sh

echo "Nome do script: $0"
echo "Argumento 1: $1"
echo "Argumento 2: $2"
echo "Argumento 3: $3"
echo "Todos os argumentos (\$@): $@"
echo "Todos os argumentos (\$*): $*"
echo "Número de argumentos: $#"
echo "PID do script: $$"
```

```bash
# Executando:
./args_demo.sh Alice Bob Charlie

# Saída:
# Nome do script: ./args_demo.sh
# Argumento 1: Alice
# Argumento 2: Bob
# Argumento 3: Charlie
# Todos os argumentos ($@): Alice Bob Charlie
# Todos os argumentos ($*): Alice Bob Charlie
# Número de argumentos: 3
# PID do script: 12345
```

### Tabela de Variáveis Especiais

| Variável    | Descrição                                   |
| ----------- | ------------------------------------------- |
| `$0`        | Nome/caminho do script                      |
| `$1` a `$9` | Argumentos posicionais (1º ao 9º)           |
| `${10}`     | A partir do 10º, use chaves                 |
| `$@`        | Todos os argumentos (cada um entre aspas)   |
| `$*`        | Todos os argumentos (como uma string única) |
| `$#`        | Número total de argumentos                  |
| `$$`        | PID do processo atual                       |
| `$!`        | PID do último processo em background        |
| `$?`        | Código de saída do último comando           |

### `$@` vs `$*`: A Diferença Sutil

```bash
#!/bin/bash
# Diferença entre $@ e $*

echo "=== Usando \$@ ==="
for arg in "$@"; do
    echo "  Argumento: [$arg]"
done

echo "=== Usando \$* ==="
for arg in "$*"; do
    echo "  Argumento: [$arg]"
done
```

```bash
./script.sh "Olá Mundo" "Foo Bar"

# === Usando $@ ===
#   Argumento: [Olá Mundo]       ← Preserva as aspas!
#   Argumento: [Foo Bar]
# === Usando $* ===
#   Argumento: [Olá Mundo Foo Bar]  ← Junta tudo!
```

> **📝 LPIC-1:** Use `"$@"` (com aspas) para preservar argumentos com espaços. `"$*"` junta todos em uma única string.

## Códigos de Saída: `$?` e `exit`

Todo comando retorna um **código de saída** (exit status):

- **0** = Sucesso ✅
- **1-255** = Erro ❌ (cada número pode ter significado diferente)

```bash
# Verificando o código de saída
ls /tmp
echo "Exit status: $?"   # 0 (sucesso)

ls /diretorio_inexistente 2>/dev/null
echo "Exit status: $?"   # 2 (erro: não encontrado)

# Usando exit em scripts
#!/bin/bash
if [ -z "$1" ]; then
    echo "Erro: forneça um argumento!" >&2
    exit 1    # Sai com código de erro
fi

echo "Argumento recebido: $1"
exit 0        # Sai com sucesso
```

### Códigos de Saída Comuns

| Código  | Significado                              |
| ------- | ---------------------------------------- |
| `0`     | Sucesso                                  |
| `1`     | Erro genérico                            |
| `2`     | Uso incorreto do comando                 |
| `126`   | Comando encontrado mas sem permissão     |
| `127`   | Comando não encontrado                   |
| `128+N` | Terminado por sinal N (ex: 130 = Ctrl+C) |

### Usando em Condicionais

```bash
# Encadear comandos com && e ||
comando1 && echo "Sucesso"   # Executa se $? == 0
comando1 || echo "Falhou"    # Executa se $? != 0

# Exemplo prático
mkdir /tmp/teste 2>/dev/null && echo "Diretório criado" || echo "Falha ao criar"
```

## Exercício Rápido

1. Crie um script `saudacao.sh` que receba um **nome** como argumento.
2. Se nenhum argumento for passado (`$# -eq 0`), exiba uma mensagem de erro e saia com `exit 1`.
3. Se o argumento existir, exiba "Olá, $1! Você está executando $0".
4. Exiba o PID do script (`$$`).
5. Teste as 3 formas de execução e observe as diferenças.

## Resumo para a Prova

- `chmod u+x` → permissão de execução
- `./script` → usa Shebang, roda em subshell, precisa de `+x`
- `bash script` → não precisa de `+x`, ignora Shebang
- `source script` → executa no shell **atual**
- `$0` = script, `$1`-`$9` = argumentos, `$#` = contagem
- `"$@"` → argumentos separados | `"$*"` → argumentos juntos
- `$?` → código de saída (0 = sucesso)
- `exit N` → encerra script com código N
