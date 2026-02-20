---
id: lpic1-functions
course_id: shell-script
title: 'Funções, Escopo e Retorno de Valores'
order: 14
description: 'Aprenda a criar funções modulares com passagem de argumentos, variáveis locais e retorno de valores — LPIC-1 105.2.'
learning_objectives:
    - 'Definir e chamar funções em scripts.'
    - 'Passar argumentos e retornar valores.'
    - 'Usar variáveis locais com local.'
    - 'Entender escopo de variáveis em funções.'
key_concepts:
    - 'function'
    - 'local'
    - 'return'
    - 'Escopo'
    - 'Argumentos'
estimated_time_minutes: 25
---

# Funções, Escopo e Retorno de Valores

## Definindo Funções

Existem duas sintaxes equivalentes:

```bash
# Sintaxe 1: com keyword 'function' (Bash)
function saudar() {
    echo "Olá, $1!"
}

# Sintaxe 2: sem keyword (POSIX — mais portável)
saudar() {
    echo "Olá, $1!"
}

# Chamar a função
saudar "Lucinei"
# Olá, Lucinei!
```

> **📝 LPIC-1:** A sintaxe sem `function` é compatível com POSIX/sh. Prefira essa para scripts portáveis.

## Argumentos em Funções

Dentro de uma função, `$1`, `$2`, `$@`, `$#` referem-se aos **argumentos da função**, não do script:

```bash
#!/bin/bash

info_usuario() {
    echo "Função recebeu $# argumentos"
    echo "Nome: $1"
    echo "Cargo: $2"
    echo "Todos: $@"
}

info_usuario "João" "DevOps"
# Função recebeu 2 argumentos
# Nome: João
# Cargo: DevOps
# Todos: João DevOps
```

## Retorno de Valores: `return`

`return` define o **código de saída** da função (0-255):

```bash
#!/bin/bash

# Função que verifica se um arquivo é legível
verificar_arquivo() {
    if [ -f "$1" ] && [ -r "$1" ]; then
        return 0    # Sucesso
    else
        return 1    # Falha
    fi
}

# Usando a função
verificar_arquivo "/etc/hostname"
if [ $? -eq 0 ]; then
    echo "Arquivo OK!"
else
    echo "Arquivo não acessível!"
fi

# Forma mais compacta
verificar_arquivo "/etc/hostname" && echo "OK" || echo "Falha"
```

### Retornando "dados" (não apenas códigos)

Como `return` aceita apenas números (0-255), para retornar **dados**, use `echo` + captura:

```bash
#!/bin/bash

# Retornar dados via echo + captura
obter_ip() {
    hostname -I | awk '{print $1}'
}

# Capturar o retorno
MEU_IP=$(obter_ip)
echo "Meu IP: $MEU_IP"

# Outra forma: calcular e retornar
somar() {
    echo $(( $1 + $2 ))
}

RESULTADO=$(somar 15 27)
echo "Soma: $RESULTADO"    # 42
```

> **📝 LPIC-1:** `return N` → código de saída (0=sucesso). Para retornar dados, use `echo` dentro da função e capture com `$(funcao)`.

## Variáveis Locais: `local`

Por padrão, variáveis em funções são **globais**. Use `local` para restringir ao escopo da função:

```bash
#!/bin/bash

MENSAGEM="Global"

funcao_sem_local() {
    MENSAGEM="Modificada pela função"  # Altera a global!
}

funcao_com_local() {
    local MENSAGEM="Local da função"   # Não altera a global
    echo "Dentro: $MENSAGEM"
}

echo "Antes: $MENSAGEM"        # Global

funcao_sem_local
echo "Após sem local: $MENSAGEM"  # Modificada pela função (!)

MENSAGEM="Global"
funcao_com_local                # Dentro: Local da função
echo "Após com local: $MENSAGEM" # Global (preservada!)
```

### Quando usar `local`?

| Cenário                                 | Usar `local`? |
| --------------------------------------- | ------------- |
| Variáveis auxiliares (contadores, temp) | ✅ Sempre     |
| Variáveis que devem afetar o caller     | ❌ Não        |
| Iteradores de loop dentro de funções    | ✅ Sempre     |

> **⚠️ LPIC-1:** Não usar `local` é um dos **erros mais comuns** em scripts Shell. Variáveis de funções "vazam" para o escopo global.

## Funções Recursivas

Funções podem chamar a si mesmas:

```bash
#!/bin/bash

# Fatorial recursivo
fatorial() {
    local N=$1
    if [ $N -le 1 ]; then
        echo 1
    else
        local PREV=$(fatorial $((N - 1)))
        echo $((N * PREV))
    fi
}

echo "5! = $(fatorial 5)"    # 120
echo "10! = $(fatorial 10)"  # 3628800
```

## Exemplo Completo: Biblioteca de Funções

```bash
#!/bin/bash
# lib_utils.sh — Biblioteca de funções reutilizáveis

# Verificar se um comando existe
comando_existe() {
    command -v "$1" &>/dev/null
}

# Log com timestamp
log() {
    local NIVEL="${1:-INFO}"
    shift
    printf "[%s] [%s] %s\n" "$(date '+%H:%M:%S')" "$NIVEL" "$*"
}

# Confirmar ação com o usuário
confirmar() {
    local MSG="${1:-Deseja continuar?}"
    read -p "$MSG (s/n): " RESP
    case "$RESP" in
        [Ss] | [Ss][Ii][Mm]) return 0 ;;
        *) return 1 ;;
    esac
}

# Verificar se script roda como root
requer_root() {
    if [ "$(id -u)" -ne 0 ]; then
        log "ERRO" "Este script requer privilégios de root!"
        exit 1
    fi
}
```

```bash
# Em outro script, carregar a biblioteca:
source lib_utils.sh

log "INFO" "Iniciando processo..."

if comando_existe "curl"; then
    log "OK" "curl está instalado"
else
    log "ERRO" "curl não encontrado"
fi

confirmar "Executar backup?" && echo "Fazendo backup..." || echo "Cancelado."
```

## Exercício Rápido

1. Crie uma função `maximo` que recebe dois números e retorna o maior (via `echo`).
2. Crie uma função `contar_arquivos` que recebe um diretório e retorna a quantidade de arquivos.
3. Use `local` para todas as variáveis internas.
4. Crie um script que usa `source` para carregar uma "biblioteca" de funções.

## Resumo para a Prova

- `funcao() { ... }` → definição POSIX (portável)
- `function funcao() { ... }` → definição Bash
- `$1`, `$2`, `$@`, `$#` → argumentos **da função**
- `return N` → código de saída (0-255)
- `echo` + `$(funcao)` → retornar dados
- `local VAR=valor` → variável restrita à função
- Sem `local` → variáveis são **globais** (cuidado!)
