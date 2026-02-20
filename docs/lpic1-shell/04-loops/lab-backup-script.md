---
id: lpic1-lab-backup
course_id: shell-script
title: 'Lab: Script de Backup Automatizado'
order: 13
description: 'Laboratório prático: crie um script de backup completo que usa loops, condicionais e redirecionamento para automatizar cópias de segurança — LPIC-1 105.2.'
learning_objectives:
    - 'Combinar for, while e condicionais em um script real.'
    - 'Implementar lógica de backup com verificação de erros.'
    - 'Usar redirecionamento para logging.'
    - 'Aplicar seq e IFS em cenários práticos.'
key_concepts:
    - 'Backup automatizado'
    - 'Logging'
    - 'Loops e condicionais combinados'
estimated_time_minutes: 25
---

# Lab: Script de Backup Automatizado

## Objetivo

Criar um script de backup **real e funcional** que demonstre o uso combinado de loops, condicionais, seq e redirecionamento.

---

## Exercício: backup.sh (25 min)

Crie o arquivo `backup.sh`:

```bash
#!/bin/bash
# ============================================
# Script: backup.sh
# Uso: ./backup.sh [diretório_origem] [diretório_destino]
# Descrição: Realiza backup de arquivos com logging
# ============================================

# --- Configuração ---
ORIGEM="${1:-$HOME/Documentos}"
DESTINO="${2:-/tmp/backup_lpic1}"
DATA=$(date '+%Y%m%d_%H%M%S')
LOG_FILE="/tmp/backup_${DATA}.log"
TOTAL=0
ERROS=0
SUCESSO=0

# --- Funções ---
log() {
    local NIVEL="$1"
    shift
    local MSG="$*"
    printf "[%s] [%-5s] %s\n" "$(date '+%H:%M:%S')" "$NIVEL" "$MSG" | tee -a "$LOG_FILE"
}

# --- Validação ---
if [ ! -d "$ORIGEM" ]; then
    log "ERRO" "Diretório de origem não existe: $ORIGEM"
    exit 1
fi

# Criar diretório de destino
BACKUP_DIR="${DESTINO}/backup_${DATA}"
mkdir -p "$BACKUP_DIR"
if [ $? -ne 0 ]; then
    log "ERRO" "Falha ao criar diretório de destino: $BACKUP_DIR"
    exit 2
fi

# --- Cabeçalho ---
log "INFO" "═══════════════════════════════════════"
log "INFO" "  BACKUP INICIADO"
log "INFO" "  Origem  : $ORIGEM"
log "INFO" "  Destino : $BACKUP_DIR"
log "INFO" "  Data    : $(date '+%d/%m/%Y %H:%M:%S')"
log "INFO" "═══════════════════════════════════════"

# --- Processamento ---
# Iterar sobre arquivos na origem
for ARQUIVO in "$ORIGEM"/*; do
    TOTAL=$((TOTAL + 1))

    # Verificar se é arquivo regular
    if [ ! -f "$ARQUIVO" ]; then
        log "SKIP" "Ignorando (não é arquivo): $(basename "$ARQUIVO")"
        continue
    fi

    # Verificar se tem permissão de leitura
    if [ ! -r "$ARQUIVO" ]; then
        log "ERRO" "Sem permissão de leitura: $(basename "$ARQUIVO")"
        ERROS=$((ERROS + 1))
        continue
    fi

    # Copiar arquivo
    NOME_ARQ=$(basename "$ARQUIVO")
    cp "$ARQUIVO" "$BACKUP_DIR/$NOME_ARQ" 2>/dev/null

    if [ $? -eq 0 ]; then
        TAMANHO=$(stat --printf="%s" "$ARQUIVO" 2>/dev/null || echo "?")
        log "OK" "Copiado: $NOME_ARQ ($TAMANHO bytes)"
        SUCESSO=$((SUCESSO + 1))
    else
        log "ERRO" "Falha ao copiar: $NOME_ARQ"
        ERROS=$((ERROS + 1))
    fi
done

# --- Relatório Final ---
echo "" >> "$LOG_FILE"
log "INFO" "═══════════════════════════════════════"
log "INFO" "  BACKUP FINALIZADO"
log "INFO" "  Total processados : $TOTAL"
log "INFO" "  Copiados com sucesso : $SUCESSO"
log "INFO" "  Erros/Ignorados : $ERROS"
log "INFO" "  Log salvo em : $LOG_FILE"
log "INFO" "═══════════════════════════════════════"

# Código de saída
if [ $ERROS -gt 0 ]; then
    exit 2
fi
exit 0
```

### Testando:

```bash
chmod +x backup.sh

# Preparar ambiente de teste
mkdir -p /tmp/teste_origem
echo "Arquivo 1" > /tmp/teste_origem/doc1.txt
echo "Arquivo 2" > /tmp/teste_origem/doc2.txt
echo "Arquivo 3" > /tmp/teste_origem/notas.md
mkdir /tmp/teste_origem/subdir    # Será ignorado (não é arquivo)

# Executar backup
./backup.sh /tmp/teste_origem /tmp/meus_backups
echo "Exit code: $?"

# Visualizar resultado
ls -la /tmp/meus_backups/backup_*/
cat /tmp/backup_*.log
```

### Saída esperada:

```
[14:30:01] [INFO ] ═══════════════════════════════════════
[14:30:01] [INFO ]   BACKUP INICIADO
[14:30:01] [INFO ]   Origem  : /tmp/teste_origem
[14:30:01] [INFO ]   Destino : /tmp/meus_backups/backup_20250220_143001
[14:30:01] [INFO ] ═══════════════════════════════════════
[14:30:01] [OK   ] Copiado: doc1.txt (10 bytes)
[14:30:01] [OK   ] Copiado: doc2.txt (10 bytes)
[14:30:01] [OK   ] Copiado: notas.md (10 bytes)
[14:30:01] [SKIP ] Ignorando (não é arquivo): subdir
[14:30:01] [INFO ] ═══════════════════════════════════════
[14:30:01] [INFO ]   BACKUP FINALIZADO
[14:30:01] [INFO ]   Total processados : 4
[14:30:01] [INFO ]   Copiados com sucesso : 3
[14:30:01] [INFO ]   Erros/Ignorados : 0
[14:30:01] [INFO ] ═══════════════════════════════════════
```

---

## Conceitos LPIC-1 Demonstrados

| Conceito                       | Onde no script                 |
| ------------------------------ | ------------------------------ |
| `for ... in ... ; do ... done` | Loop principal                 |
| `if [ condição ]; then`        | Validações                     |
| `[ -f ]`, `[ -r ]`, `[ -d ]`   | Testes de arquivo              |
| `$?`                           | Verificação de sucesso do `cp` |
| `exit 0`, `exit 1`, `exit 2`   | Códigos de saída               |
| `$1`, `$2`, `${1:-padrão}`     | Argumentos com valor padrão    |
| `$(comando)`                   | Substituição de comandos       |
| `continue`                     | Pular itens inválidos          |
| `tee -a`                       | Escrever em tela e arquivo     |
| `2>/dev/null`                  | Redirecionar erros             |

---

## Checklist de Verificação

- [ ] Usar `for` para iterar sobre arquivos
- [ ] Usar `continue` para pular itens inválidos
- [ ] Combinar testes de arquivo (`-f`, `-r`) com condicionais
- [ ] Verificar `$?` após comandos críticos
- [ ] Usar valores padrão com `${VAR:-padrão}`
- [ ] Redirecionar saída para log com `tee -a`
- [ ] Retornar códigos de saída diferentes para sucesso e erro

## Limpeza

```bash
rm -rf /tmp/teste_origem /tmp/meus_backups /tmp/backup_*.log
```
