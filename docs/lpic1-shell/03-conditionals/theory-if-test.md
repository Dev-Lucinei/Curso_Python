---
id: lpic1-conditionals
course_id: shell-script
title: 'Testes Condicionais: if, test e Operadores'
order: 8
description: 'Domine as estruturas condicionais if/elif/else, o comando test e todos os operadores de comparação cobrados na LPIC-1 105.2.'
learning_objectives:
    - 'Usar a estrutura if/elif/else/fi corretamente.'
    - 'Entender o comando test e as sintaxes [ ] e [[ ]].'
    - 'Aplicar operadores de comparação numérica, de string e de arquivo.'
    - 'Combinar condições com operadores lógicos (&&, ||, !).'
key_concepts:
    - 'if/elif/else'
    - 'test'
    - '[ ]'
    - '[[ ]]'
    - 'Operadores de comparação'
    - 'Operadores de arquivo'
    - '&&'
    - '||'
estimated_time_minutes: 25
---

# Testes Condicionais: if, test e Operadores

## Estrutura Básica: `if`

```bash
if [ condição ]; then
    # Comandos se verdadeiro
fi

# Com else
if [ condição ]; then
    # Comandos se verdadeiro
else
    # Comandos se falso
fi

# Com elif (múltiplas condições)
if [ condição1 ]; then
    echo "Condição 1 verdadeira"
elif [ condição2 ]; then
    echo "Condição 2 verdadeira"
else
    echo "Nenhuma condição verdadeira"
fi
```

> **⚠️ LPIC-1:** Os espaços dentro de `[ ]` são **obrigatórios**. `[$VAR]` está errado; `[ $VAR ]` está correto.

## O Comando `test`

`test` e `[ ]` são **sinônimos**. Ambos avaliam uma expressão e retornam 0 (verdadeiro) ou 1 (falso):

```bash
# As duas formas abaixo são idênticas:
test -f /etc/hostname && echo "Arquivo existe"
[ -f /etc/hostname ] && echo "Arquivo existe"

# [[ ]] é a versão aprimorada do Bash (não POSIX)
[[ -f /etc/hostname ]] && echo "Arquivo existe"
```

### `[ ]` vs `[[ ]]`

| Característica | `[ ]` (test)        | `[[ ]]` (Bash) |
| -------------- | ------------------- | -------------- | ------------------- | --- |
| Padrão POSIX   | ✅                  | ❌             |
| Glob/Regex     | ❌                  | ✅ (`=~`, `*`) |
| Word splitting | ⚠️ Precisa de aspas | ✅ Seguro      |
| `&&` e `       |                     | ` internos     | ❌ (usa `-a`, `-o`) | ✅  |

> **📝 LPIC-1:** Use `[ ]` para scripts portáveis (POSIX/sh). Use `[[ ]]` apenas com `#!/bin/bash`.

## Operadores de Comparação Numérica

```bash
A=10
B=20

[ $A -eq $B ]   # Igual (equal)
[ $A -ne $B ]   # Diferente (not equal)
[ $A -lt $B ]   # Menor que (less than)
[ $A -gt $B ]   # Maior que (greater than)
[ $A -le $B ]   # Menor ou igual (less or equal)
[ $A -ge $B ]   # Maior ou igual (greater or equal)
```

### Exemplo Prático

```bash
#!/bin/bash
IDADE=$1

if [ -z "$IDADE" ]; then
    echo "Uso: $0 <idade>"
    exit 1
fi

if [ "$IDADE" -ge 18 ]; then
    echo "Maior de idade."
elif [ "$IDADE" -ge 12 ]; then
    echo "Adolescente."
else
    echo "Criança."
fi
```

### Tabela Resumo — Operadores Numéricos

| Operador | Significado    | Exemplo                    |
| -------- | -------------- | -------------------------- |
| `-eq`    | Igual a        | `[ 5 -eq 5 ]` → verdadeiro |
| `-ne`    | Diferente de   | `[ 5 -ne 3 ]` → verdadeiro |
| `-lt`    | Menor que      | `[ 3 -lt 5 ]` → verdadeiro |
| `-gt`    | Maior que      | `[ 5 -gt 3 ]` → verdadeiro |
| `-le`    | Menor ou igual | `[ 3 -le 3 ]` → verdadeiro |
| `-ge`    | Maior ou igual | `[ 5 -ge 5 ]` → verdadeiro |

## Operadores de Comparação de Strings

```bash
NOME="Linux"

[ "$NOME" = "Linux" ]    # Strings iguais
[ "$NOME" != "Windows" ]  # Strings diferentes
[ -z "$NOME" ]            # String vazia (zero length)
[ -n "$NOME" ]            # String NÃO vazia (non-zero)
```

### Exemplo Prático

```bash
#!/bin/bash
read -p "Qual seu sistema operacional? " SO

if [ "$SO" = "Linux" ]; then
    echo "Excelente escolha!"
elif [ "$SO" = "macOS" ]; then
    echo "Boa escolha!"
elif [ -z "$SO" ]; then
    echo "Você não digitou nada."
else
    echo "Hmm, $SO... Considere Linux!"
fi
```

### Tabela Resumo — Operadores de String

| Operador | Significado        | Exemplo                     |
| -------- | ------------------ | --------------------------- |
| `=`      | Strings iguais     | `[ "a" = "a" ]`             |
| `!=`     | Strings diferentes | `[ "a" != "b" ]`            |
| `-z`     | String vazia       | `[ -z "" ]` → verdadeiro    |
| `-n`     | String não vazia   | `[ -n "abc" ]` → verdadeiro |

> **⚠️ LPIC-1:** **Sempre** coloque variáveis entre aspas em comparações: `[ "$VAR" = "valor" ]`. Sem aspas, uma variável vazia pode causar erro de sintaxe!

## Operadores de Teste de Arquivos

Os mais cobrados na LPIC-1:

```bash
ARQUIVO="/etc/hostname"

[ -e "$ARQUIVO" ]    # Existe (qualquer tipo)
[ -f "$ARQUIVO" ]    # É um arquivo regular
[ -d "$ARQUIVO" ]    # É um diretório
[ -r "$ARQUIVO" ]    # Tem permissão de leitura
[ -w "$ARQUIVO" ]    # Tem permissão de escrita
[ -x "$ARQUIVO" ]    # Tem permissão de execução
[ -s "$ARQUIVO" ]    # Existe e NÃO está vazio (size > 0)
[ -L "$ARQUIVO" ]    # É um link simbólico
```

### Exemplo Prático

```bash
#!/bin/bash
ARQUIVO="$1"

if [ -z "$ARQUIVO" ]; then
    echo "Uso: $0 <caminho>"
    exit 1
fi

if [ ! -e "$ARQUIVO" ]; then
    echo "❌ '$ARQUIVO' não existe!"
    exit 2
fi

echo "📋 Informações de: $ARQUIVO"

[ -f "$ARQUIVO" ] && echo "  ✅ É um arquivo regular"
[ -d "$ARQUIVO" ] && echo "  📁 É um diretório"
[ -L "$ARQUIVO" ] && echo "  🔗 É um link simbólico"
[ -r "$ARQUIVO" ] && echo "  👁  Permissão de leitura"
[ -w "$ARQUIVO" ] && echo "  ✏️  Permissão de escrita"
[ -x "$ARQUIVO" ] && echo "  ⚡ Permissão de execução"
[ -s "$ARQUIVO" ] && echo "  📦 Não está vazio"
```

### Tabela Resumo — Operadores de Arquivo

| Operador | Significado             |
| -------- | ----------------------- |
| `-e`     | Existe                  |
| `-f`     | Arquivo regular         |
| `-d`     | Diretório               |
| `-r`     | Leitura permitida       |
| `-w`     | Escrita permitida       |
| `-x`     | Execução permitida      |
| `-s`     | Existe e não está vazio |
| `-L`     | Link simbólico          |

## Operadores Lógicos

```bash
# AND: ambas condições devem ser verdadeiras
[ $A -gt 0 ] && [ $A -lt 100 ]       # Forma com &&
[ $A -gt 0 -a $A -lt 100 ]           # Forma com -a (dentro de [ ])

# OR: pelo menos uma condição verdadeira
[ $A -eq 0 ] || [ $A -eq 1 ]         # Forma com ||
[ $A -eq 0 -o $A -eq 1 ]             # Forma com -o (dentro de [ ])

# NOT: nega a condição
[ ! -f "/tmp/lock" ]                  # Verdadeiro se o arquivo NÃO existe

# Combinando em if
if [ -f "$1" ] && [ -r "$1" ]; then
    echo "Arquivo existe e é legível"
fi
```

> **📝 LPIC-1:** `-a` (AND) e `-o` (OR) são usados **dentro** de `[ ]`. `&&` e `||` são usados **entre** comandos ou dentro de `[[ ]]`.

## Exercício Rápido

1. Crie um script que receba uma nota (0-100) como argumento.
2. Valide que o argumento é um número.
3. Exiba "Aprovado" (≥70), "Recuperação" (≥50), ou "Reprovado" (<50).
4. Use operadores de arquivo para verificar se `/etc/passwd` existe e é legível.

## Resumo para a Prova

- `if [ condição ]; then ... fi` → estrutura condicional
- `test` = `[ ]` → POSIX, portável
- `[[ ]]` → Bash only, mais seguro
- Numéricos: `-eq`, `-ne`, `-lt`, `-gt`, `-le`, `-ge`
- Strings: `=`, `!=`, `-z` (vazia), `-n` (não vazia)
- Arquivos: `-f`, `-d`, `-e`, `-r`, `-w`, `-x`, `-s`
- Lógicos: `&&`, `||`, `!`, `-a`, `-o`
- **Sempre use aspas** nas variáveis dentro de `[ ]`
