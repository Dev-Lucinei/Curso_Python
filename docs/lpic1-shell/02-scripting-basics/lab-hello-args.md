---
id: lpic1-lab-hello-args
course_id: shell-script
title: 'Lab: Script Parametrizado com Argumentos'
order: 7
description: 'Laboratório prático: crie um script completo que processa argumentos, valida entrada e utiliza códigos de saída — LPIC-1 105.2.'
learning_objectives:
    - 'Criar scripts que recebem e processam argumentos.'
    - 'Implementar validação básica de entrada.'
    - 'Usar códigos de saída apropriados.'
    - 'Combinar echo, printf, read e variáveis especiais.'
key_concepts:
    - 'Argumentos posicionais'
    - 'Validação'
    - 'exit codes'
    - 'Script completo'
estimated_time_minutes: 25
---

# Lab: Script Parametrizado com Argumentos

## Objetivo

Criar três scripts práticos que demonstram o uso de **argumentos**, **variáveis especiais**, **permissões** e **códigos de saída**.

---

## Exercício 1: Script de Saudação (10 min)

Crie o arquivo `saudacao.sh`:

```bash
#!/bin/bash
# ============================================
# Script: saudacao.sh
# Uso: ./saudacao.sh <nome> [saudação]
# ============================================

# Verificar se pelo menos 1 argumento foi fornecido
if [ $# -eq 0 ]; then
    echo "Erro: Nenhum argumento fornecido!" >&2
    echo "Uso: $0 <nome> [saudação]" >&2
    exit 1
fi

# Variáveis
NOME="$1"
SAUDACAO="${2:-Olá}"    # Usa "Olá" como padrão se $2 não existir

# Exibir informações
printf "╔══════════════════════════════╗\n"
printf "║  %-26s  ║\n" "$SAUDACAO, $NOME!"
printf "╠══════════════════════════════╣\n"
printf "║  Script  : %-16s  ║\n" "$0"
printf "║  Args    : %-16d  ║\n" "$#"
printf "║  PID     : %-16d  ║\n" "$$"
printf "║  Data    : %-16s  ║\n" "$(date '+%d/%m/%Y')"
printf "╚══════════════════════════════╝\n"

exit 0
```

### Testando:

```bash
# Tornar executável
chmod +x saudacao.sh

# Sem argumentos (deve dar erro)
./saudacao.sh
# Erro: Nenhum argumento fornecido!
# Uso: ./saudacao.sh <nome> [saudação]
echo $?   # 1

# Com 1 argumento
./saudacao.sh "Lucinei"
# Olá, Lucinei!
echo $?   # 0

# Com 2 argumentos
./saudacao.sh "Lucinei" "Bem-vindo"
# Bem-vindo, Lucinei!
```

---

## Exercício 2: Informações de Arquivo (10 min)

Crie o arquivo `file_info.sh`:

```bash
#!/bin/bash
# ============================================
# Script: file_info.sh
# Uso: ./file_info.sh <arquivo1> [arquivo2] ...
# Descrição: Exibe informações sobre arquivos
# ============================================

# Validação
if [ $# -eq 0 ]; then
    echo "Erro: Informe ao menos um arquivo." >&2
    echo "Uso: $0 <arquivo1> [arquivo2] ..." >&2
    exit 1
fi

# Cabeçalho
printf "\n%-30s %-10s %-12s %s\n" "ARQUIVO" "TAMANHO" "PERMISSÕES" "TIPO"
printf "%-30s %-10s %-12s %s\n" "──────────────────────────────" "──────────" "────────────" "──────"

# Processar CADA argumento com "$@"
ERROS=0
for ARQUIVO in "$@"; do
    if [ -e "$ARQUIVO" ]; then
        TAMANHO=$(stat --printf="%s" "$ARQUIVO" 2>/dev/null)
        PERMS=$(stat --printf="%A" "$ARQUIVO" 2>/dev/null)

        if [ -f "$ARQUIVO" ]; then
            TIPO="arquivo"
        elif [ -d "$ARQUIVO" ]; then
            TIPO="diretório"
        elif [ -L "$ARQUIVO" ]; then
            TIPO="link"
        else
            TIPO="outro"
        fi

        printf "%-30s %-10s %-12s %s\n" "$ARQUIVO" "${TAMANHO}B" "$PERMS" "$TIPO"
    else
        printf "%-30s %-10s %-12s %s\n" "$ARQUIVO" "—" "—" "NÃO ENCONTRADO"
        ERROS=$((ERROS + 1))
    fi
done

# Resumo
echo ""
echo "Total: $# arquivo(s) verificado(s), $ERROS erro(s)."

# Código de saída baseado em erros
if [ $ERROS -gt 0 ]; then
    exit 2
fi
exit 0
```

### Testando:

```bash
chmod +x file_info.sh

# Arquivo existente
./file_info.sh /etc/hostname
echo $?   # 0

# Múltiplos arquivos (incluindo inexistente)
./file_info.sh /etc/hostname /tmp /arquivo_fake
echo $?   # 2 (houve erros)
```

---

## Exercício 3: Demonstração source vs bash (5 min)

Crie o arquivo `demo_source.sh`:

```bash
#!/bin/bash
# Script para demonstrar a diferença entre source e ./

LPIC_STATUS="Estudando para LPIC-1"
echo "Variável definida dentro do script: $LPIC_STATUS"
```

### Testando:

```bash
chmod +x demo_source.sh

# Teste 1: Execução direta (subshell)
./demo_source.sh
echo "Após ./: $LPIC_STATUS"
# Variável definida dentro do script: Estudando para LPIC-1
# Após ./:
# ↑ VAZIA! Variável morreu no subshell

# Teste 2: Source (shell atual)
source demo_source.sh
echo "Após source: $LPIC_STATUS"
# Variável definida dentro do script: Estudando para LPIC-1
# Após source: Estudando para LPIC-1
# ↑ DISPONÍVEL! Executou no shell atual

# Limpeza
unset LPIC_STATUS
```

---

## Checklist de Verificação

Confirme que você domina:

- [ ] Usar `chmod +x` para tornar scripts executáveis
- [ ] Diferenciar `./`, `bash` e `source` na prática
- [ ] Acessar argumentos com `$1`, `$2`, `$@`, `$#`
- [ ] Usar valores padrão com `${2:-valor}`
- [ ] Validar argumentos e exibir mensagem de uso
- [ ] Retornar códigos de saída apropriados com `exit`
- [ ] Verificar o código de saída com `$?`
- [ ] Combinar `echo`, `printf` e `read` em scripts reais
