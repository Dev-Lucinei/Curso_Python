---
id: lpic1-config-files
course_id: shell-script
title: 'Arquivos de Inicialização do Shell'
order: 3
description: 'Entenda a ordem de carregamento do .bashrc, .profile, /etc/profile e a diferença entre login e non-login shell — LPIC-1 105.1.'
learning_objectives:
    - 'Diferenciar login shell de non-login shell.'
    - 'Diferenciar shell interativo de não-interativo.'
    - 'Conhecer a ordem de carregamento dos arquivos de configuração.'
    - 'Usar source para recarregar configurações.'
key_concepts:
    - '.bashrc'
    - '.bash_profile'
    - '.profile'
    - '/etc/profile'
    - '/etc/bash.bashrc'
    - '/etc/profile.d/'
    - 'login shell'
    - 'non-login shell'
    - 'source'
estimated_time_minutes: 25
---

# Arquivos de Inicialização do Shell

## Tipos de Shell

Antes de entender os arquivos de configuração, é essencial saber que o Bash pode ser iniciado de **quatro formas diferentes**, e cada uma carrega arquivos distintos:

| Tipo                         | Descrição                         | Exemplo                    |
| ---------------------------- | --------------------------------- | -------------------------- |
| **Login interativo**         | Usuário fez login (SSH, console)  | `ssh user@server`          |
| **Non-login interativo**     | Terminal aberto dentro do desktop | Abrir um terminal no GNOME |
| **Non-login não-interativo** | Script executado                  | `bash meu_script.sh`       |
| **Login não-interativo**     | Raro, forçado com flag            | `bash --login script.sh`   |

### Como identificar?

```bash
# Verificar se é login shell
echo $0
# -bash   ← O "-" no início indica LOGIN shell
# bash    ← Sem "-" indica NON-LOGIN shell

# Verificar se é interativo
[[ $- == *i* ]] && echo "Interativo" || echo "Não-interativo"
```

## Ordem de Carregamento dos Arquivos

### Login Shell (SSH, console, `su -`)

```
1. /etc/profile           ← Global (todos os usuários)
   └── /etc/profile.d/*.sh  ← Scripts adicionais globais
2. ~/.bash_profile         ← Pessoal (prioridade 1)
   OU ~/.bash_login        ← Pessoal (prioridade 2, se bash_profile não existe)
   OU ~/.profile           ← Pessoal (prioridade 3, se nenhum acima existe)
```

> **⚠️ LPIC-1:** O Bash lê **apenas o primeiro** arquivo pessoal que encontrar. Se `~/.bash_profile` existe, ele NÃO lê `~/.profile`.

### Non-Login Shell (terminal no desktop)

```
1. /etc/bash.bashrc       ← Global (todos os usuários)
2. ~/.bashrc              ← Pessoal
```

### Ao fazer Logout

```
~/.bash_logout            ← Executado ao encerrar login shell
```

## Diagrama Visual

```
┌─────────────────────────────────────────────┐
│              SHELL INICIADO                 │
│                                             │
│        É LOGIN SHELL?                       │
│        ┌──────┴──────┐                      │
│       SIM           NÃO                     │
│        │              │                     │
│  /etc/profile    /etc/bash.bashrc           │
│  /etc/profile.d/     ~/.bashrc              │
│  ~/.bash_profile                            │
│  (ou ~/.profile)                            │
│        │              │                     │
│        └──────┬──────┘                      │
│          SHELL PRONTO                       │
│                                             │
│        AO FAZER LOGOUT                      │
│        (apenas login shell)                 │
│        ~/.bash_logout                       │
└─────────────────────────────────────────────┘
```

## Detalhes de Cada Arquivo

### `/etc/profile` — Configuração Global (Login)

Executado para **todos os usuários** ao fazer login. Geralmente define variáveis como `PATH`, `LANG`, `HISTSIZE`.

```bash
# Exemplo típico de /etc/profile
export PATH="/usr/local/bin:/usr/bin:/bin"
export HISTSIZE=1000

# Carrega scripts de /etc/profile.d/
for script in /etc/profile.d/*.sh; do
    [ -r "$script" ] && source "$script"
done
```

### `/etc/profile.d/` — Scripts Modulares Globais

Diretório que contém scripts `.sh` carregados automaticamente pelo `/etc/profile`. É a forma recomendada de adicionar configurações globais sem editar `/etc/profile` diretamente.

```bash
# Exemplo: /etc/profile.d/java.sh
export JAVA_HOME=/usr/lib/jvm/java-17
export PATH="$PATH:$JAVA_HOME/bin"
```

### `~/.bash_profile` ou `~/.profile` — Configuração Pessoal (Login)

Carregado **apenas uma vez** no login. Ideal para variáveis de ambiente permanentes:

```bash
# Exemplo típico de ~/.bash_profile
export EDITOR=vim
export LANG=pt_BR.UTF-8

# Prática comum: carregar o .bashrc a partir do .bash_profile
if [ -f ~/.bashrc ]; then
    source ~/.bashrc
fi
```

> **📝 LPIC-1:** É muito comum que `~/.bash_profile` faça `source ~/.bashrc` para que as configurações do bashrc também sejam carregadas em login shells.

### `~/.bashrc` — Configuração Pessoal (Non-Login)

Carregado **toda vez** que um terminal é aberto. Ideal para aliases, funções e configurações do prompt:

```bash
# Exemplo típico de ~/.bashrc
alias ll='ls -la --color=auto'
alias gs='git status'

export PS1='\u@\h:\w\$ '

mkcd() {
    mkdir -p "$1" && cd "$1"
}
```

### `/etc/bash.bashrc` — Configuração Global (Non-Login)

Equivalente global do `~/.bashrc`. Afeta todos os usuários em shells non-login:

```bash
# Exemplo: /etc/bash.bashrc
PS1='\u@\h:\w\$ '
alias grep='grep --color=auto'
```

### `~/.bash_logout` — Script de Logout

Executado quando o usuário encerra um **login shell**:

```bash
# Exemplo: ~/.bash_logout
clear
echo "Até logo, $USER!"
```

## O Comando `source` (ou `.`)

O comando `source` (ou seu sinônimo `.`) **executa um arquivo no shell atual**, sem abrir um subshell. É usado para recarregar configurações:

```bash
# Ambos são equivalentes:
source ~/.bashrc
. ~/.bashrc

# Diferença crucial entre source e execução direta:
# source → executa NO shell atual (variáveis ficam disponíveis)
# bash arquivo.sh → executa em SUBSHELL (variáveis morrem ao terminar)
```

> **⚠️ LPIC-1:** `source arquivo` e `. arquivo` são comandos **idênticos**. A prova pode usar qualquer um.

## Tabela Resumo (Referência LPIC-1)

| Arquivo               | Tipo      | Escopo  | Quando carrega            |
| --------------------- | --------- | ------- | ------------------------- |
| `/etc/profile`        | Login     | Global  | Login de qualquer usuário |
| `/etc/profile.d/*.sh` | Login     | Global  | Chamado por /etc/profile  |
| `~/.bash_profile`     | Login     | Pessoal | Login (prioridade 1)      |
| `~/.bash_login`       | Login     | Pessoal | Login (prioridade 2)      |
| `~/.profile`          | Login     | Pessoal | Login (prioridade 3)      |
| `/etc/bash.bashrc`    | Non-login | Global  | Cada terminal aberto      |
| `~/.bashrc`           | Non-login | Pessoal | Cada terminal aberto      |
| `~/.bash_logout`      | Logout    | Pessoal | Ao encerrar login shell   |

## Exercício Rápido

1. Identifique se seu terminal atual é um login shell ou non-login shell.
2. Examine o conteúdo de `/etc/profile` e identifique se ele carrega `/etc/profile.d/`.
3. Verifique se seu `~/.bash_profile` faz `source ~/.bashrc`.
4. Adicione uma variável `LPIC_STUDY="sim"` ao `~/.bashrc`, recarregue com `source` e confirme.
5. Crie um arquivo `/tmp/test-env.sh` com `echo $LPIC_STUDY` e compare a saída entre `source /tmp/test-env.sh` e `bash /tmp/test-env.sh`.

## Resumo para a Prova

- **Login shell** → `/etc/profile` → `~/.bash_profile` (ou `~/.profile`)
- **Non-login shell** → `/etc/bash.bashrc` → `~/.bashrc`
- **Logout** → `~/.bash_logout`
- `source` = `.` → executa no shell **atual** (não cria subshell)
- `/etc/profile.d/` → forma modular de adicionar configs globais
- Bash lê apenas o **primeiro** arquivo pessoal de login que encontrar
