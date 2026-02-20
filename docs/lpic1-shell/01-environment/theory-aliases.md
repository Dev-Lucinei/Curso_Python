---
id: lpic1-aliases
course_id: shell-script
title: 'Aliases e Funções Inline'
order: 2
description: 'Aprenda a criar atalhos de comandos com alias e funções simples para aumentar sua produtividade no terminal — LPIC-1 105.1.'
learning_objectives:
    - 'Criar aliases temporários e permanentes.'
    - 'Listar e remover aliases com alias e unalias.'
    - 'Definir funções simples no shell.'
    - 'Personalizar o prompt PS1.'
key_concepts:
    - 'alias'
    - 'unalias'
    - 'Funções Shell'
    - 'PS1'
    - 'PS2'
estimated_time_minutes: 25
---

# Aliases e Funções Inline

## O que são Aliases?

Um **alias** é um atalho que substitui um comando (ou sequência de comandos) por um nome mais curto ou fácil de lembrar.

```bash
# Sintaxe
alias NOME='comando'

# Exemplos práticos
alias ll='ls -la'
alias cls='clear'
alias ports='ss -tulnp'
alias update='sudo apt update && sudo apt upgrade -y'
```

> **⚠️ LPIC-1:** Aliases criados diretamente no terminal são **temporários** — existem apenas na sessão atual. Para torná-los permanentes, adicione-os ao `~/.bashrc`.

## Gerenciando Aliases

### Listar aliases definidos

```bash
# Listar TODOS os aliases ativos
alias

# Ver um alias específico
alias ll
# alias ll='ls -la'
```

### Remover aliases

```bash
# Remover um alias específico
unalias ll

# Remover TODOS os aliases
unalias -a
```

### Ignorar um alias temporariamente

Se você definiu um alias que "sobrescreve" um comando, pode ignorá-lo de três formas:

```bash
alias ls='ls --color=auto -la'

# Forma 1: usar o caminho absoluto
/bin/ls

# Forma 2: usar barra invertida antes do comando
\ls

# Forma 3: usar command
command ls
```

> **📝 LPIC-1:** A barra invertida (`\comando`) é a forma mais cobrada na prova para contornar um alias.

## Aliases Permanentes

Para que aliases sobrevivam ao reiniciar o terminal, adicione-os ao arquivo de configuração do shell:

```bash
# Editar o arquivo .bashrc
nano ~/.bashrc

# Adicionar aliases no final do arquivo
alias ll='ls -la --color=auto'
alias gs='git status'
alias ..='cd ..'
alias ...='cd ../..'

# Recarregar as configurações
source ~/.bashrc
```

## Funções Shell

Funções são mais poderosas que aliases porque aceitam **argumentos** e podem conter **lógica**:

```bash
# Sintaxe 1: usando function
function saudar() {
    echo "Olá, $1! Bem-vindo ao sistema."
}

# Sintaxe 2: sem a palavra function (compatível com sh)
saudar() {
    echo "Olá, $1! Bem-vindo ao sistema."
}

# Uso
saudar "Lucinei"
# Olá, Lucinei! Bem-vindo ao sistema.
```

### Exemplos Práticos de Funções

```bash
# Criar diretório e entrar nele
mkcd() {
    mkdir -p "$1" && cd "$1"
}
# Uso: mkcd novo-projeto

# Extrair qualquer tipo de arquivo compactado
extrair() {
    case "$1" in
        *.tar.gz)  tar xzf "$1" ;;
        *.tar.bz2) tar xjf "$1" ;;
        *.zip)     unzip "$1"   ;;
        *.gz)      gunzip "$1"  ;;
        *)         echo "Formato não suportado: $1" ;;
    esac
}

# Buscar processo por nome
pgrep_info() {
    ps aux | grep "$1" | grep -v grep
}
```

### Alias vs Função: Quando usar cada um?

| Característica            | Alias | Função |
| ------------------------- | ----- | ------ |
| Aceita argumentos no meio | ❌    | ✅     |
| Contém lógica (if, loops) | ❌    | ✅     |
| Simples e rápido          | ✅    | ❌     |
| Multilinha                | ❌    | ✅     |

> **📝 LPIC-1:** Use `alias` para atalhos simples. Use funções quando precisar de argumentos ou lógica.

## Personalizando o Prompt: `PS1`

A variável `PS1` define a aparência do prompt do terminal. `PS2` define o prompt de continuação (quando um comando não foi fechado).

### Códigos Especiais do PS1

| Código | Significado                   | Exemplo          |
| ------ | ----------------------------- | ---------------- |
| `\u`   | Nome do usuário               | `lucinei`        |
| `\h`   | Hostname (curto)              | `servidor`       |
| `\H`   | Hostname (completo)           | `servidor.local` |
| `\w`   | Diretório atual (completo)    | `~/projetos/app` |
| `\W`   | Diretório atual (apenas nome) | `app`            |
| `\d`   | Data                          | `Qui Fev 20`     |
| `\t`   | Hora (24h)                    | `14:30:00`       |
| `\$`   | `#` se root, `$` se usuário   | `$`              |
| `\n`   | Nova linha                    | —                |

### Exemplos de PS1

```bash
# Prompt simples: usuario@host:diretorio$
export PS1='\u@\h:\w\$ '

# Prompt com cores (verde para usuário, azul para diretório)
export PS1='\[\033[32m\]\u@\h\[\033[0m\]:\[\033[34m\]\w\[\033[0m\]\$ '

# Prompt minimalista
export PS1='\W \$ '
```

> **📝 LPIC-1:** `PS1` é o prompt primário. `PS2` é o prompt de continuação (padrão: `> `). Ambas podem ser customizadas.

## Exercício Rápido

1. Crie um alias `atualizar` que execute `sudo apt update && sudo apt upgrade`.
2. Verifique com `alias` que ele foi criado.
3. Crie uma função `info_sistema` que exiba hostname, usuário e data.
4. Personalize seu `PS1` para incluir a hora e o diretório atual.
5. Adicione o alias e a função ao `~/.bashrc` e recarregue com `source`.

## Resumo para a Prova

- `alias NOME='comando'` → cria atalho temporário
- `unalias NOME` → remove alias
- `\comando` → ignora o alias e executa o comando original
- Aliases permanentes → adicionar ao `~/.bashrc`
- Funções → aceitam argumentos (`$1`, `$2`) e lógica
- `PS1` → prompt primário | `PS2` → prompt de continuação
