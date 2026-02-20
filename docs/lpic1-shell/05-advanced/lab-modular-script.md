---
id: lpic1-lab-modular
course_id: shell-script
title: 'Lab: Script Modular com Funções e Trap'
order: 16
description: 'Laboratório prático: crie um script profissional modular usando funções, trap, substituição de comandos e boas práticas — LPIC-1 105.2.'
learning_objectives:
    - 'Criar scripts modulares com funções reutilizáveis.'
    - 'Implementar trap para limpeza e tratamento de sinais.'
    - 'Combinar todos os conceitos do curso em um script completo.'
key_concepts:
    - 'Modularidade'
    - 'Scripts profissionais'
    - 'Boas práticas'
estimated_time_minutes: 25
---

# Lab: Script Modular com Funções e Trap

## Objetivo

Criar um **monitor de sistema** modular e robusto que demonstra todas as técnicas avançadas do Tópico 105.2.

---

## Exercício: monitor.sh (25 min)

```bash
#!/bin/bash
# ============================================
# Script: monitor.sh
# Descrição: Monitor de sistema modular
# Uso: ./monitor.sh [--once | --loop N]
# ============================================

# === CONFIGURAÇÃO ===
readonly VERSAO="1.0"
readonly LOG_FILE="/tmp/monitor_$(date '+%Y%m%d').log"
TEMP_FILE=""
MODO="once"
INTERVALO=5

# === FUNÇÕES UTILITÁRIAS ===

log() {
    local NIVEL="${1:-INFO}"
    shift
    printf "[%s] [%-5s] %s\n" "$(date '+%H:%M:%S')" "$NIVEL" "$*" | tee -a "$LOG_FILE"
}

uso() {
    echo "Uso: $0 [OPÇÕES]"
    echo ""
    echo "Opções:"
    echo "  --once       Executar uma vez e sair (padrão)"
    echo "  --loop N     Executar a cada N segundos"
    echo "  --help       Exibir esta ajuda"
    echo ""
    echo "Versão: $VERSAO"
}

# === FUNÇÕES DE MONITORAMENTO ===

info_sistema() {
    local HOSTNAME=$(hostname)
    local KERNEL=$(uname -r)
    local UPTIME=$(uptime -p 2>/dev/null || echo "N/A")
    local DATA=$(date '+%d/%m/%Y %H:%M:%S')

    printf "\n"
    printf "  %-15s %s\n" "Hostname:" "$HOSTNAME"
    printf "  %-15s %s\n" "Kernel:" "$KERNEL"
    printf "  %-15s %s\n" "Uptime:" "$UPTIME"
    printf "  %-15s %s\n" "Data:" "$DATA"
}

info_cpu() {
    local LOAD=$(cat /proc/loadavg 2>/dev/null | awk '{print $1, $2, $3}')
    local CPUS=$(nproc 2>/dev/null || echo "?")

    printf "\n"
    printf "  %-15s %s\n" "CPUs:" "$CPUS"
    printf "  %-15s %s\n" "Load Avg:" "${LOAD:-N/A}"
}

info_memoria() {
    if command -v free &>/dev/null; then
        local MEM_INFO=$(free -h | awk '/Mem:/ {printf "Total: %s | Usada: %s | Livre: %s", $2, $3, $4}')
        printf "\n"
        printf "  %s\n" "$MEM_INFO"
    else
        printf "\n  Comando 'free' não disponível\n"
    fi
}

info_disco() {
    printf "\n"
    df -h / /home 2>/dev/null | awk 'NR==1 {printf "  %-20s %6s %6s %6s %s\n", $1, $2, $3, $5, $6}
         NR>1  {printf "  %-20s %6s %6s %6s %s\n", $1, $2, $3, $5, $6}'
}

info_usuarios() {
    local TOTAL=$(who 2>/dev/null | wc -l)
    printf "\n"
    printf "  Usuários logados: %d\n" "$TOTAL"
    if [ "$TOTAL" -gt 0 ]; then
        who 2>/dev/null | awk '{printf "    → %s (desde %s %s)\n", $1, $3, $4}'
    fi
}

# === FUNÇÃO PRINCIPAL ===

executar_monitoramento() {
    local SEPARADOR="══════════════════════════════════════════"

    echo ""
    echo "  $SEPARADOR"
    echo "    MONITOR DO SISTEMA v$VERSAO"
    echo "  $SEPARADOR"

    echo ""
    echo "  📋 SISTEMA"
    info_sistema

    echo ""
    echo "  ⚡ CPU"
    info_cpu

    echo ""
    echo "  🧠 MEMÓRIA"
    info_memoria

    echo ""
    echo "  💾 DISCO"
    info_disco

    echo ""
    echo "  👥 USUÁRIOS"
    info_usuarios

    echo ""
    echo "  $SEPARADOR"
    echo "    Log: $LOG_FILE"
    echo "  $SEPARADOR"
    echo ""
}

# === LIMPEZA E SINAIS ===

cleanup() {
    local EXIT_CODE=$?
    [ -f "$TEMP_FILE" ] && rm -f "$TEMP_FILE"
    log "INFO" "Monitor encerrado (code: $EXIT_CODE)"
    exit $EXIT_CODE
}

trap cleanup EXIT
trap 'echo ""; log "INFO" "Interrompido pelo usuário"; exit 130' INT TERM

# === PROCESSAMENTO DE ARGUMENTOS ===

while [ $# -gt 0 ]; do
    case "$1" in
        --once)
            MODO="once"
            shift
            ;;
        --loop)
            MODO="loop"
            if [ -n "$2" ] && [ "$2" -gt 0 ] 2>/dev/null; then
                INTERVALO="$2"
                shift 2
            else
                echo "Erro: --loop requer um número positivo." >&2
                exit 1
            fi
            ;;
        --help | -h)
            uso
            exit 0
            ;;
        *)
            echo "Opção desconhecida: $1" >&2
            uso
            exit 1
            ;;
    esac
done

# === EXECUÇÃO ===

TEMP_FILE=$(mktemp)
log "INFO" "Monitor iniciado (modo: $MODO)"

case "$MODO" in
    once)
        executar_monitoramento
        ;;
    loop)
        log "INFO" "Loop a cada ${INTERVALO}s (Ctrl+C para parar)"
        while true; do
            clear
            executar_monitoramento
            sleep "$INTERVALO"
        done
        ;;
esac
```

### Testando:

```bash
chmod +x monitor.sh

# Execução única
./monitor.sh

# Com ajuda
./monitor.sh --help

# Modo loop (Ctrl+C para parar)
./monitor.sh --loop 3

# Verificar o log
cat /tmp/monitor_*.log
```

---

## Conceitos LPIC-1 Demonstrados

| Conceito               | Onde no script              |
| ---------------------- | --------------------------- |
| Funções com `local`    | Todas as funções            |
| `$()` substituição     | Dentro das funções          |
| `trap EXIT/INT/TERM`   | Bloco de limpeza            |
| `case` para argumentos | Processamento de args       |
| `while [ $# -gt 0 ]`   | Parsing de argumentos       |
| `shift`                | Consumindo argumentos       |
| `readonly`             | Constantes                  |
| `command -v`           | Verificar se comando existe |
| `mktemp`               | Arquivo temporário seguro   |
| `exit N`               | Códigos de saída            |

---

## Checklist de Verificação

- [ ] Definir funções com `local` para variáveis internas
- [ ] Usar `$(cmd)` para capturar saída
- [ ] Implementar `trap` para limpeza automática
- [ ] Processar argumentos com `case` e `shift`
- [ ] Usar `readonly` para constantes
- [ ] Retornar códigos de saída apropriados
- [ ] Separar código em funções reutilizáveis
