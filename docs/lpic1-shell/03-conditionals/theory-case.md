---
id: lpic1-case
course_id: shell-script
title: 'Estrutura case/esac'
order: 9
description: 'Aprenda a usar case para múltiplas condições de forma elegante, ideal para menus e validação de opções — LPIC-1 105.2.'
learning_objectives:
    - 'Usar a estrutura case/esac para múltiplas condições.'
    - 'Aplicar padrões (wildcards) em case.'
    - 'Criar menus interativos com case.'
key_concepts:
    - 'case/esac'
    - 'Padrões'
    - 'Menus interativos'
    - '|'
    - '*'
estimated_time_minutes: 25
---

# Estrutura case/esac

## Por que usar `case`?

Quando você tem **múltiplas condições** que comparam a mesma variável, `case` é mais legível e eficiente que uma sequência de `if/elif`:

```bash
# Com if/elif (verboso)
if [ "$1" = "start" ]; then
    echo "Iniciando..."
elif [ "$1" = "stop" ]; then
    echo "Parando..."
elif [ "$1" = "restart" ]; then
    echo "Reiniciando..."
else
    echo "Uso: $0 {start|stop|restart}"
fi

# Com case (limpo e elegante)
case "$1" in
    start)   echo "Iniciando..."   ;;
    stop)    echo "Parando..."     ;;
    restart) echo "Reiniciando..." ;;
    *)       echo "Uso: $0 {start|stop|restart}" ;;
esac
```

## Sintaxe do `case`

```bash
case "$VARIAVEL" in
    padrão1)
        comandos
        ;;
    padrão2 | padrão3)
        comandos
        ;;
    *)
        comandos padrão (default)
        ;;
esac
```

**Elementos importantes:**

- Cada padrão termina com `)`
- Cada bloco de comandos termina com `;;`
- `|` separa múltiplos padrões (OR)
- `*` é o caso padrão (default/wildcard)
- `esac` (case ao contrário) encerra a estrutura

> **📝 LPIC-1:** O `;;` é **obrigatório** ao final de cada bloco. Esquecê-lo é um erro comum na prova.

## Padrões (Pattern Matching)

O `case` suporta wildcards (glob patterns):

```bash
#!/bin/bash
ARQUIVO="$1"

case "$ARQUIVO" in
    *.txt)
        echo "Arquivo de texto"
        ;;
    *.sh)
        echo "Script Shell"
        ;;
    *.tar.gz | *.tgz)
        echo "Arquivo compactado (tar.gz)"
        ;;
    *.jpg | *.png | *.gif)
        echo "Imagem"
        ;;
    [0-9]*)
        echo "Começa com número"
        ;;
    *)
        echo "Tipo desconhecido: $ARQUIVO"
        ;;
esac
```

### Padrões Suportados

| Padrão               | Significado               | Exemplo        |
| -------------------- | ------------------------- | -------------- |
| `*`                  | Qualquer sequência        | `*.txt`        |
| `?`                  | Qualquer caractere único  | `arquivo?.log` |
| `[abc]`              | Um caractere da lista     | `[Ss]im`       |
| `[a-z]`              | Um caractere do intervalo | `[0-9]*`       |
| `padrão1 \| padrão2` | OR (alternativa)          | `sim \| yes`   |

## Exemplo: Menu Interativo

```bash
#!/bin/bash
# menu.sh — Menu do sistema com case

while true; do
    echo ""
    echo "═══════════════════════════════"
    echo "     MENU DO SISTEMA"
    echo "═══════════════════════════════"
    echo "  1) Informações do Sistema"
    echo "  2) Uso de Disco"
    echo "  3) Usuários Logados"
    echo "  4) Processos (top 5)"
    echo "  q) Sair"
    echo "═══════════════════════════════"
    read -p "  Escolha uma opção: " OPCAO

    case "$OPCAO" in
        1)
            echo ""
            uname -a
            ;;
        2)
            echo ""
            df -h /
            ;;
        3)
            echo ""
            who
            ;;
        4)
            echo ""
            ps aux --sort=-%cpu | head -6
            ;;
        q | Q | sair)
            echo "Até logo!"
            exit 0
            ;;
        *)
            echo "❌ Opção inválida: '$OPCAO'"
            ;;
    esac
done
```

## Exemplo: Validação de Entrada

```bash
#!/bin/bash
# Perguntar sim ou não de forma robusta

read -p "Deseja continuar? (s/n): " RESPOSTA

case "$RESPOSTA" in
    [Ss] | [Ss][Ii][Mm] | [Yy] | [Yy][Ee][Ss])
        echo "Continuando..."
        ;;
    [Nn] | [Nn][AaÃã][Oo] | [Nn][Oo])
        echo "Operação cancelada."
        exit 0
        ;;
    *)
        echo "Resposta inválida. Use s/n."
        exit 1
        ;;
esac
```

## Exemplo: Script de Serviço (Estilo Init)

```bash
#!/bin/bash
# service_ctl.sh — Simulação de controle de serviço

SERVICO="meu-app"

case "$1" in
    start)
        echo "Iniciando $SERVICO..."
        # Aqui entraria o comando real
        echo "$SERVICO iniciado com PID $$"
        ;;
    stop)
        echo "Parando $SERVICO..."
        echo "$SERVICO parado."
        ;;
    restart)
        echo "Reiniciando $SERVICO..."
        $0 stop     # Chama a si mesmo com "stop"
        sleep 1
        $0 start    # Chama a si mesmo com "start"
        ;;
    status)
        echo "$SERVICO está rodando (simulação)."
        ;;
    *)
        echo "Uso: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac
```

> **📝 LPIC-1:** Esse padrão `{start|stop|restart|status}` é usado em scripts de init do Linux. É um caso de uso clássico de `case`.

## Exercício Rápido

1. Crie um script `calculadora.sh` que receba 3 argumentos: `número1 operador número2`.
2. Use `case` para processar as operações: `+`, `-`, `*`, `/`.
3. Adicione validação para divisão por zero.
4. Use o padrão `*` para operadores inválidos.

## Resumo para a Prova

- `case "$VAR" in padrão) comandos ;; esac`
- `|` → OR entre padrões
- `*` → padrão default (sempre por último)
- `;;` → **obrigatório** ao fim de cada bloco
- `esac` → encerra o case (é "case" ao contrário)
- Suporta wildcards: `*`, `?`, `[abc]`, `[a-z]`
- Ideal para menus, validação e scripts de serviço
