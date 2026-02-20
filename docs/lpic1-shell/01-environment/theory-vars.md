---
id: lpic1-env-vars
course_id: shell-script
title: 'Variáveis de Ambiente e Locais'
order: 1
description: 'Aprenda a diferenciar, criar e manipular variáveis locais e de ambiente no Bash, essencial para o Tópico 105.1 da LPIC-1.'
learning_objectives:
    - 'Diferenciar variáveis locais de variáveis de ambiente.'
    - 'Usar export para promover variáveis locais a variáveis de ambiente.'
    - 'Listar variáveis com env, printenv e set.'
    - 'Remover variáveis com unset.'
key_concepts:
    - 'Variáveis de Ambiente'
    - 'export'
    - 'env'
    - 'set'
    - 'unset'
    - 'printenv'
estimated_time_minutes: 25
---

# Variáveis de Ambiente e Locais

## O que são Variáveis?

Variáveis no Shell são espaços nomeados na memória que armazenam valores. Elas são fundamentais para configurar o comportamento do sistema e dos programas.

Existem **dois tipos** principais:

| Tipo            | Escopo                     | Herdada por subprocessos? | Exemplo              |
| --------------- | -------------------------- | ------------------------- | -------------------- |
| **Local**       | Apenas o shell atual       | ❌ Não                    | `NOME="João"`        |
| **De Ambiente** | Shell atual + subprocessos | ✅ Sim                    | `export NOME="João"` |

## Criando Variáveis Locais

```bash
# Sintaxe: NOME=valor (SEM espaços ao redor do =)
SAUDACAO="Olá, mundo!"
NUMERO=42
ARQUIVO=/tmp/log.txt

# Exibindo o valor
echo $SAUDACAO
echo "O número é: $NUMERO"
echo "Arquivo: ${ARQUIVO}"    # Chaves delimitam o nome
```

> **⚠️ LPIC-1:** Não coloque espaços ao redor do `=`. O comando `VAR = valor` gerará um erro!

## Promovendo a Variáveis de Ambiente: `export`

Uma variável local só existe no shell atual. Para que ela seja **herdada por subprocessos** (scripts, programas), use `export`:

```bash
# Forma 1: criar e exportar separadamente
EDITOR=vim
export EDITOR

# Forma 2: criar e exportar de uma vez
export LANG="pt_BR.UTF-8"

# Forma 3: exportar múltiplas variáveis
export VAR1="a" VAR2="b" VAR3="c"
```

### Demonstração Prática: Local vs Ambiente

```bash
# Criando uma variável LOCAL
LOCAL_VAR="Eu sou local"

# Criando uma variável de AMBIENTE
export ENV_VAR="Eu sou de ambiente"

# Abrindo um subshell para testar
bash -c 'echo "Local: $LOCAL_VAR"; echo "Ambiente: $ENV_VAR"'
# Saída:
# Local:               ← VAZIA! Não foi herdada
# Ambiente: Eu sou de ambiente   ← Herdada!
```

## Listando Variáveis

O Shell oferece vários comandos para inspecionar variáveis:

### `env` e `printenv` — Variáveis de Ambiente

```bash
# Listar TODAS as variáveis de ambiente
env

# Listar com printenv (aceita nome específico)
printenv HOME
printenv PATH

# Filtrar com grep
env | grep LANG
```

### `set` — Todas as Variáveis (locais + ambiente + funções)

```bash
# Exibe tudo: variáveis locais, de ambiente e funções definidas
set

# Filtrar apenas variáveis que começam com "PS"
set | grep "^PS"
```

> **📝 LPIC-1:** A diferença entre `env` e `set` é frequentemente cobrada na prova:
>
> - `env` / `printenv` → Apenas variáveis de **ambiente**
> - `set` → **Tudo** (locais + ambiente + funções do shell)

## Removendo Variáveis: `unset`

```bash
# Criar e verificar
export TEMP_VAR="temporária"
echo $TEMP_VAR    # temporária

# Remover
unset TEMP_VAR
echo $TEMP_VAR    # (vazio)
```

> **⚠️ Atenção:** `unset` remove completamente a variável. Se quiser apenas esvaziar o valor, use `VAR=""`.

## Variáveis Especiais do Sistema

O Shell define diversas variáveis importantes que você deve conhecer para a LPIC-1:

| Variável   | Descrição                       | Exemplo de Valor          |
| ---------- | ------------------------------- | ------------------------- |
| `HOME`     | Diretório home do usuário       | `/home/lucinei`           |
| `PATH`     | Diretórios de busca de comandos | `/usr/bin:/usr/local/bin` |
| `SHELL`    | Shell padrão do usuário         | `/bin/bash`               |
| `USER`     | Nome do usuário atual           | `lucinei`                 |
| `LANG`     | Idioma/localização              | `pt_BR.UTF-8`             |
| `PWD`      | Diretório atual                 | `/home/lucinei/projetos`  |
| `OLDPWD`   | Diretório anterior              | `/home/lucinei`           |
| `TERM`     | Tipo do terminal                | `xterm-256color`          |
| `HOSTNAME` | Nome da máquina                 | `servidor01`              |

### A Variável `PATH`

`PATH` é a variável mais importante para o funcionamento do Shell. Ela define **onde o sistema procura** por comandos executáveis:

```bash
# Ver o PATH atual
echo $PATH
# /usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin

# Adicionar um diretório ao PATH (temporariamente)
export PATH="$PATH:$HOME/meus-scripts"

# Adicionar ao INÍCIO do PATH (prioridade maior)
export PATH="$HOME/bin:$PATH"
```

> **📝 LPIC-1:** Os diretórios no `PATH` são separados por `:` (dois pontos). O sistema busca **da esquerda para a direita**, e o primeiro match é executado.

## Exercício Rápido

1. Crie uma variável local chamada `MEU_PROJETO` com o valor `"LPIC-1 Shell"`.
2. Verifique que ela **não aparece** na saída de `env`.
3. Exporte-a com `export` e verifique novamente com `env | grep MEU`.
4. Abra um subshell (`bash`) e confirme que a variável foi herdada.
5. Remova-a com `unset` e confirme a remoção.

## Resumo para a Prova

- `VAR=valor` → cria variável **local**
- `export VAR` → promove a variável de **ambiente**
- `env` / `printenv` → lista variáveis de **ambiente**
- `set` → lista **tudo** (locais + ambiente + funções)
- `unset VAR` → **remove** a variável
- `PATH` → define onde o Shell procura comandos
