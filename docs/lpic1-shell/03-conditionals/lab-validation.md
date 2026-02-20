---
id: lpic1-lab-validation
course_id: shell-script
title: 'Lab: Script de Validação de Entrada'
order: 10
description: 'Laboratório prático: crie scripts que validam entradas do usuário usando if, test, case e operadores — LPIC-1 105.2.'
learning_objectives:
    - 'Aplicar if/elif/else para validação robusta.'
    - 'Usar operadores de arquivo, string e numéricos.'
    - 'Implementar case para menus e opções.'
    - 'Combinar todas as estruturas condicionais em um script real.'
key_concepts:
    - 'Validação'
    - 'Condicionais combinados'
    - 'Script robusto'
estimated_time_minutes: 25
---

# Lab: Script de Validação de Entrada

## Objetivo

Criar dois scripts práticos que combinam **if**, **test**, **case** e todos os operadores de comparação.

---

## Exercício 1: Validador de Arquivos (15 min)

Crie o arquivo `validar_arquivo.sh`:

```bash
#!/bin/bash
# ============================================
# Script: validar_arquivo.sh
# Uso: ./validar_arquivo.sh <caminho>
# Descrição: Analisa e reporta informações de um arquivo
# ============================================

# Validação de argumentos
if [ $# -eq 0 ]; then
    echo "❌ Erro: Nenhum caminho fornecido." >&2
    echo "Uso: $0 <caminho_do_arquivo>" >&2
    exit 1
fi

CAMINHO="$1"

# Verificar existência
if [ ! -e "$CAMINHO" ]; then
    echo "❌ '$CAMINHO' não existe!"
    exit 2
fi

# Cabeçalho
echo ""
echo "═══════════════════════════════════════"
echo "  RELATÓRIO DE ANÁLISE"
echo "  Caminho: $CAMINHO"
echo "═══════════════════════════════════════"

# Tipo do arquivo
echo ""
echo "📋 TIPO:"
if [ -f "$CAMINHO" ]; then
    echo "  → Arquivo regular"

    # Verificar se está vazio
    if [ -s "$CAMINHO" ]; then
        LINHAS=$(wc -l < "$CAMINHO")
        TAMANHO=$(stat --printf="%s" "$CAMINHO")
        echo "  → $LINHAS linha(s), $TAMANHO bytes"
    else
        echo "  → ⚠️ Arquivo VAZIO"
    fi
elif [ -d "$CAMINHO" ]; then
    echo "  → Diretório"
    ITENS=$(ls -1 "$CAMINHO" 2>/dev/null | wc -l)
    echo "  → Contém $ITENS item(ns)"
elif [ -L "$CAMINHO" ]; then
    DESTINO=$(readlink "$CAMINHO")
    echo "  → Link simbólico → $DESTINO"
else
    echo "  → Tipo especial (device, pipe, socket)"
fi

# Permissões
echo ""
echo "🔒 PERMISSÕES:"
[ -r "$CAMINHO" ] && echo "  ✅ Leitura" || echo "  ❌ Leitura"
[ -w "$CAMINHO" ] && echo "  ✅ Escrita" || echo "  ❌ Escrita"
[ -x "$CAMINHO" ] && echo "  ✅ Execução" || echo "  ❌ Execução"

# Classificação por extensão (case)
if [ -f "$CAMINHO" ]; then
    echo ""
    echo "📎 CLASSIFICAÇÃO:"
    case "$CAMINHO" in
        *.sh | *.bash)
            echo "  → Script Shell"
            ;;
        *.py)
            echo "  → Script Python"
            ;;
        *.txt | *.md | *.log)
            echo "  → Documento de texto"
            ;;
        *.jpg | *.png | *.gif | *.svg)
            echo "  → Imagem"
            ;;
        *.tar.gz | *.zip | *.bz2 | *.xz)
            echo "  → Arquivo compactado"
            ;;
        *.json | *.xml | *.yaml | *.yml)
            echo "  → Arquivo de dados/configuração"
            ;;
        *)
            echo "  → Tipo não classificado"
            ;;
    esac
fi

echo ""
echo "═══════════════════════════════════════"
exit 0
```

### Testando:

```bash
chmod +x validar_arquivo.sh

# Testar com diferentes tipos
./validar_arquivo.sh /etc/hostname
./validar_arquivo.sh /tmp
./validar_arquivo.sh /usr/bin/ls
./validar_arquivo.sh /caminho/inexistente
echo $?   # Deve ser 2
```

---

## Exercício 2: Calculadora com Validação (10 min)

Crie o arquivo `calculadora.sh`:

```bash
#!/bin/bash
# ============================================
# Script: calculadora.sh
# Uso: ./calculadora.sh <num1> <operador> <num2>
# Operadores: + - x /
# ============================================

# Verificar número de argumentos
if [ $# -ne 3 ]; then
    echo "❌ Erro: São necessários exatamente 3 argumentos." >&2
    echo "Uso: $0 <número1> <operador> <número2>" >&2
    echo "Operadores: + - x /" >&2
    exit 1
fi

NUM1="$1"
OPERADOR="$2"
NUM2="$3"

# Validar se são números (usando regex com [[ ]])
if ! [[ "$NUM1" =~ ^-?[0-9]+$ ]]; then
    echo "❌ '$NUM1' não é um número inteiro válido." >&2
    exit 2
fi

if ! [[ "$NUM2" =~ ^-?[0-9]+$ ]]; then
    echo "❌ '$NUM2' não é um número inteiro válido." >&2
    exit 2
fi

# Processar operação com case
case "$OPERADOR" in
    +)
        RESULTADO=$((NUM1 + NUM2))
        ;;
    -)
        RESULTADO=$((NUM1 - NUM2))
        ;;
    x | X | \*)
        RESULTADO=$((NUM1 * NUM2))
        ;;
    /)
        # Verificar divisão por zero
        if [ "$NUM2" -eq 0 ]; then
            echo "❌ Erro: Divisão por zero!" >&2
            exit 3
        fi
        RESULTADO=$((NUM1 / NUM2))
        RESTO=$((NUM1 % NUM2))
        ;;
    *)
        echo "❌ Operador inválido: '$OPERADOR'" >&2
        echo "Use: + - x /" >&2
        exit 1
        ;;
esac

# Exibir resultado
printf "\n  %d %s %d = %d\n\n" "$NUM1" "$OPERADOR" "$NUM2" "$RESULTADO"

# Se for divisão, mostrar o resto
if [ "$OPERADOR" = "/" ] && [ "$RESTO" -ne 0 ]; then
    echo "  (Resto: $RESTO)"
fi

exit 0
```

### Testando:

```bash
chmod +x calculadora.sh

./calculadora.sh 10 + 5      # 15
./calculadora.sh 100 - 37    # 63
./calculadora.sh 7 x 8       # 56
./calculadora.sh 20 / 3      # 6 (Resto: 2)
./calculadora.sh 10 / 0      # Erro: Divisão por zero!
./calculadora.sh abc + 5     # Erro: não é número
```

---

## Checklist de Verificação

- [ ] Usar `if [ condição ]; then ... fi` corretamente
- [ ] Testar arquivos com `-f`, `-d`, `-e`, `-r`, `-w`, `-x`, `-s`
- [ ] Comparar números com `-eq`, `-ne`, `-lt`, `-gt`
- [ ] Comparar strings com `=`, `!=`, `-z`, `-n`
- [ ] Usar `case` com padrões e wildcards
- [ ] Combinar condições com `&&`, `||`, `!`
- [ ] Sempre usar aspas em variáveis dentro de `[ ]`
- [ ] Usar `exit` com códigos de saída apropriados
