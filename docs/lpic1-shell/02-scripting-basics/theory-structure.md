---
id: lpic1-script-structure
course_id: shell-script
title: 'Estrutura de um Script Shell'
order: 5
description: 'Aprenda a criar scripts Shell desde a primeira linha (Shebang) até a comunicação com o usuário usando echo, printf e read — LPIC-1 105.2.'
learning_objectives:
    - 'Entender e usar corretamente o Shebang (#!/bin/bash).'
    - 'Adicionar comentários descritivos em scripts.'
    - 'Usar echo e printf para saída de dados.'
    - 'Capturar entrada do usuário com read.'
key_concepts:
    - 'Shebang'
    - '#!/bin/bash'
    - '#!/bin/sh'
    - 'echo'
    - 'printf'
    - 'read'
    - 'Comentários'
estimated_time_minutes: 25
---

# Estrutura de um Script Shell

## O que é um Script Shell?

Um script Shell é um **arquivo de texto** contendo uma sequência de comandos que o interpretador Shell executa automaticamente. É como um "roteiro" para o computador seguir.

```bash
#!/bin/bash
# Meu primeiro script
echo "Olá, mundo!"
echo "Data atual: $(date)"
```

## O Shebang: `#!`

A **primeira linha** de todo script deve ser o **Shebang** (ou hashbang). Ele informa ao sistema operacional **qual interpretador** usar para executar o script.

```bash
#!/bin/bash        # Usar Bash (mais recursos)
#!/bin/sh          # Usar sh POSIX (mais portável)
#!/usr/bin/env bash  # Buscar bash via PATH (mais portável entre distros)
```

### Bash vs sh: Qual usar?

| Característica           | `#!/bin/bash`  | `#!/bin/sh` |
| ------------------------ | -------------- | ----------- |
| `[[ ]]` (teste avançado) | ✅             | ❌          |
| Arrays                   | ✅             | ❌          |
| `{1..10}` (expansão)     | ✅             | ❌          |
| Portabilidade            | Boa            | Máxima      |
| Padrão POSIX             | Não totalmente | Sim         |

> **📝 LPIC-1:** `#!/bin/sh` garante compatibilidade POSIX. `#!/bin/bash` dá acesso aos recursos exclusivos do Bash. A prova cobra essa diferença.

### O que acontece sem Shebang?

```bash
# Sem shebang, o sistema usa o shell padrão do usuário
# Isso pode causar comportamento inesperado!
echo "Qual shell me executou?"   # Funciona, mas é imprevisível
```

> **⚠️ Sempre** inclua o Shebang na primeira linha. É uma boa prática e um requisito da LPIC-1.

## Comentários

Comentários começam com `#` e são ignorados pelo interpretador:

```bash
#!/bin/bash

# ============================================
# Script: info_sistema.sh
# Autor: Seu Nome
# Data: 2025-02-20
# Descrição: Exibe informações do sistema
# ============================================

# Exibe o hostname
echo "Servidor: $(hostname)"    # Comentário inline

# TODO: adicionar verificação de memória
```

> **📝 Dica:** O Shebang (`#!`) na primeira linha parece um comentário, mas é **interpretado especialmente** pelo kernel.

## Saída de Dados: `echo` e `printf`

### `echo` — Simples e direto

```bash
# Texto simples
echo "Olá, mundo!"

# Variáveis
NOME="LPIC-1"
echo "Estudando para: $NOME"

# Opções úteis de echo
echo -n "Sem quebra de linha no final"   # -n remove \n
echo -e "Linha 1\nLinha 2\tTabulação"    # -e habilita escapes
echo -e "\033[32mTexto verde\033[0m"     # Cores ANSI
```

### `printf` — Formatação precisa

`printf` oferece controle total sobre a formatação (similar ao C):

```bash
# Formatação com printf
printf "Nome: %s\n" "João"
printf "Idade: %d anos\n" 30
printf "Preço: R$ %.2f\n" 49.9
printf "%-20s %5d\n" "Produto A" 100
printf "%-20s %5d\n" "Produto B" 2500

# Saída:
# Nome: João
# Idade: 30 anos
# Preço: R$ 49.90
# Produto A              100
# Produto B             2500
```

### echo vs printf

| Característica             | `echo`               | `printf`                 |
| -------------------------- | -------------------- | ------------------------ |
| Quebra de linha automática | ✅ Sim               | ❌ Não (precisa de `\n`) |
| Formatação numérica        | ❌                   | ✅ (`%d`, `%f`)          |
| Portabilidade              | Varia entre sistemas | Consistente (POSIX)      |
| Uso típico                 | Mensagens simples    | Saída formatada          |

> **📝 LPIC-1:** `printf` é mais portável que `echo` entre diferentes shells e sistemas.

## Entrada de Dados: `read`

O comando `read` captura a entrada do teclado e armazena em variáveis:

```bash
#!/bin/bash

# Leitura básica
echo -n "Qual é o seu nome? "
read NOME
echo "Olá, $NOME!"

# Leitura com prompt embutido (-p)
read -p "Qual sua idade? " IDADE
echo "Você tem $IDADE anos."

# Leitura silenciosa/secreta (-s) — ideal para senhas
read -sp "Digite sua senha: " SENHA
echo ""  # Quebra de linha após input oculto
echo "Senha recebida (${#SENHA} caracteres)."

# Leitura com timeout (-t segundos)
read -t 5 -p "Responda em 5 segundos: " RESPOSTA || echo "Tempo esgotado!"

# Leitura de múltiplas variáveis
echo "Digite nome e sobrenome:"
read PRIMEIRO SEGUNDO
echo "Primeiro: $PRIMEIRO | Segundo: $SEGUNDO"
```

### Opções importantes do `read`

| Opção        | Descrição                       | Exemplo                  |
| ------------ | ------------------------------- | ------------------------ |
| `-p "texto"` | Exibe prompt antes de ler       | `read -p "Nome: " N`     |
| `-s`         | Modo silencioso (esconde input) | `read -sp "Senha: " S`   |
| `-t N`       | Timeout de N segundos           | `read -t 10 -p "? " R`   |
| `-n N`       | Lê apenas N caracteres          | `read -n 1 -p "S/N: " R` |
| `-r`         | Não interpreta `\` como escape  | `read -r LINHA`          |

> **📝 LPIC-1:** A opção `-r` é recomendada quando lendo linhas de arquivos, pois evita que barras invertidas sejam interpretadas como escapes.

## Estrutura Completa de um Script

```bash
#!/bin/bash
# ============================================
# Script: exemplo_completo.sh
# Descrição: Modelo de script bem estruturado
# ============================================

# --- Variáveis ---
VERSAO="1.0"
DATA=$(date '+%d/%m/%Y')

# --- Funções ---
exibir_cabecalho() {
    printf "═%.0s" {1..40}
    printf "\n"
    printf " Script Exemplo v%s\n" "$VERSAO"
    printf " Data: %s\n" "$DATA"
    printf "═%.0s" {1..40}
    printf "\n"
}

# --- Programa Principal ---
exibir_cabecalho

read -p "Qual é o seu nome? " NOME
echo "Bem-vindo, $NOME!"
echo "Script finalizado com sucesso."
```

## Exercício Rápido

1. Crie um script `identidade.sh` com Shebang `#!/bin/bash`.
2. Adicione um cabeçalho de comentário com seu nome, data e descrição.
3. Use `read -p` para perguntar o nome e a profissão do usuário.
4. Use `printf` para exibir os dados formatados em uma tabela.
5. Adicione uma mensagem final com `echo`.

## Resumo para a Prova

- `#!/bin/bash` → Shebang, **sempre na primeira linha**
- `#!/bin/sh` → mais portável (POSIX)
- `#` → comentários (exceto Shebang)
- `echo` → saída simples, `echo -e` habilita escapes
- `printf` → saída formatada, mais portável
- `read` → entrada do usuário, `-p` (prompt), `-s` (silencioso), `-t` (timeout)
