---
id: lpic1-signals-exec
course_id: shell-script
title: 'Sinais, exec e Substituição de Comandos'
order: 15
description: 'Aprenda a tratar sinais com trap, substituir processos com exec e capturar saídas com substituição de comandos — LPIC-1 105.2.'
learning_objectives:
    - 'Tratar sinais com trap para scripts robustos.'
    - 'Usar exec para substituição de processos.'
    - 'Dominar substituição de comandos com $(cmd) e backticks.'
key_concepts:
    - 'trap'
    - 'exec'
    - '$(comando)'
    - 'Sinais'
    - 'SIGTERM'
    - 'SIGINT'
estimated_time_minutes: 25
---

# Sinais, exec e Substituição de Comandos

## Substituição de Comandos

Permite capturar a **saída de um comando** em uma variável:

```bash
# Forma moderna (recomendada)
DATA=$(date '+%d/%m/%Y')
USUARIOS=$(who | wc -l)
IP=$(hostname -I | awk '{print $1}')

# Forma antiga (backticks) — funciona, mas evite
DATA=`date '+%d/%m/%Y'`
```

### Por que preferir `$()`?

```bash
# $() permite aninhamento fácil
RESULTADO=$(echo "Hoje é $(date '+%A')")

# Backticks exigem escape para aninhar
RESULTADO=`echo "Hoje é \`date '+%A'\`"`  # Confuso!
```

> **📝 LPIC-1:** A prova aceita ambas as formas, mas `$()` é a recomendada. Saiba que backticks existem.

### Exemplos Práticos

```bash
#!/bin/bash

# Informações do sistema
echo "Hostname: $(hostname)"
echo "Kernel: $(uname -r)"
echo "Uptime: $(uptime -p)"
echo "Memória livre: $(free -h | awk '/Mem:/ {print $4}')"

# Em condicionais
if [ $(id -u) -eq 0 ]; then
    echo "Executando como root"
fi

# Em loops
for PROC in $(ps aux --sort=-%mem | head -6 | tail -5 | awk '{print $11}'); do
    echo "Top processo: $PROC"
done
```

## O Comando `exec`

`exec` tem duas funções principais:

### 1. Substituir o processo atual

`exec` **substitui** o shell atual por outro comando. O shell **não continua** após `exec`:

```bash
#!/bin/bash
echo "Antes do exec"
exec ls -la          # Substitui o shell pelo ls
echo "Nunca chega aqui!"   # NUNCA executado!
```

### 2. Redirecionar file descriptors

```bash
#!/bin/bash

# Redirecionar TODA a saída do script para um arquivo
exec > /tmp/output.log 2>&1

echo "Esta linha vai para o arquivo"
echo "Esta também"
date
# Tudo acima vai para /tmp/output.log

# Redirecionar para novo file descriptor
exec 3> /tmp/custom.log
echo "Para stdout"
echo "Para FD 3" >&3
exec 3>&-   # Fechar FD 3
```

> **📝 LPIC-1:** `exec` sem argumentos (só com redirecionamento) mantém o shell rodando. Com argumentos, substitui o processo.

## Sinais e `trap`

**Sinais** são notificações enviadas a processos pelo sistema operacional.

### Sinais Comuns

| Sinal     | Número | Disparado por   | Ação padrão                  |
| --------- | ------ | --------------- | ---------------------------- |
| `SIGINT`  | 2      | Ctrl+C          | Terminar                     |
| `SIGTERM` | 15     | `kill PID`      | Terminar                     |
| `SIGHUP`  | 1      | Terminal fechou | Terminar                     |
| `SIGKILL` | 9      | `kill -9 PID`   | Terminar (não interceptável) |
| `EXIT`    | —      | Script encerrou | —                            |

### O Comando `trap`

`trap` permite definir ações a serem executadas quando um sinal é recebido:

```bash
# Sintaxe
trap 'comandos' SINAL1 SINAL2 ...
```

### Exemplos de `trap`

```bash
#!/bin/bash

# Limpeza ao sair (EXIT inclui saída normal e por sinal)
TEMP_FILE=$(mktemp)
trap 'rm -f "$TEMP_FILE"; echo "Arquivo temporário removido."' EXIT

echo "Trabalhando com $TEMP_FILE..."
echo "dados importantes" > "$TEMP_FILE"
sleep 5   # Tente Ctrl+C aqui — o trap será executado!
echo "Fim normal."
# O trap EXIT é executado SEMPRE (normal ou Ctrl+C)
```

```bash
#!/bin/bash

# Tratar Ctrl+C graciosamente
trap 'echo ""; echo "Interrompido pelo usuário!"; exit 130' INT

echo "Script rodando (Ctrl+C para parar)..."
CONTADOR=0
while true; do
    CONTADOR=$((CONTADOR + 1))
    printf "\rProcessando item %d..." "$CONTADOR"
    sleep 1
done
```

```bash
#!/bin/bash

# Ignorar um sinal
trap '' INT   # Ctrl+C é IGNORADO!
echo "Não consigo ser interrompido! (Use Ctrl+\ ou kill)"
sleep 10

# Restaurar comportamento padrão
trap - INT    # Remove o trap
echo "Agora Ctrl+C funciona novamente"
sleep 5
```

### trap Prático: Script com Limpeza

```bash
#!/bin/bash
# Padrão robusto para scripts profissionais

# Variáveis de limpeza
TEMP_DIR=""
LOCK_FILE="/tmp/meu_script.lock"

# Função de limpeza
cleanup() {
    local EXIT_CODE=$?
    echo ""
    echo "Executando limpeza..."
    [ -d "$TEMP_DIR" ] && rm -rf "$TEMP_DIR"
    [ -f "$LOCK_FILE" ] && rm -f "$LOCK_FILE"
    echo "Limpeza concluída (exit code: $EXIT_CODE)."
    exit $EXIT_CODE
}

# Registrar trap
trap cleanup EXIT INT TERM HUP

# Verificar lock
if [ -f "$LOCK_FILE" ]; then
    echo "Outra instância já está rodando!"
    exit 1
fi
touch "$LOCK_FILE"

# Criar diretório temporário
TEMP_DIR=$(mktemp -d)
echo "Diretório temp: $TEMP_DIR"

# Trabalho principal...
echo "Processando dados..."
sleep 3

echo "Concluído com sucesso."
# O cleanup será chamado automaticamente via EXIT
```

## Resumo Completo

```bash
#!/bin/bash
# Demonstração de todos os conceitos

# Substituição de comandos
SISTEMA=$(uname -s)
printf "Sistema: %s\n" "$SISTEMA"

# Trap para limpeza
trap 'echo "Saindo..."; exit' INT TERM

# Exec para redirecionamento
exec 3> /tmp/debug.log
echo "Mensagem de debug" >&3

echo "Script principal executando..."
exec 3>&-   # Fechar FD de debug
```

## Exercício Rápido

1. Crie um script que usa `$(comando)` para exibir 5 informações do sistema.
2. Adicione um `trap EXIT` que remova arquivos temporários ao sair.
3. Adicione um `trap INT` que trate Ctrl+C com uma mensagem amigável.
4. Use `exec` para redirecionar toda a saída do script para um arquivo de log.

## Resumo para a Prova

- `$(comando)` → substituição moderna (recomendada)
- `` `comando` `` → substituição antiga (backticks)
- `exec comando` → substitui o shell pelo comando
- `exec > arquivo` → redireciona toda saída do shell
- `trap 'cmds' SINAL` → executa cmds ao receber sinal
- `trap '' SINAL` → ignora o sinal
- `trap - SINAL` → restaura comportamento padrão
- `SIGINT` (Ctrl+C), `SIGTERM` (kill), `EXIT` (ao sair)
- `SIGKILL` (kill -9) **não pode** ser interceptado
