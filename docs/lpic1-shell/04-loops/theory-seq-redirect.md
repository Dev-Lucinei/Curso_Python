---
id: lpic1-seq-redirect
course_id: shell-script
title: 'seq, Redirecionamento em Loops e Leitura de Arquivos'
order: 12
description: 'Aprenda a gerar sequências com seq, ler arquivos linha a linha com while read e redirecionar saída em loops — LPIC-1 105.2.'
learning_objectives:
    - 'Usar seq para gerar sequências numéricas.'
    - 'Ler arquivos linha a linha com while read.'
    - 'Aplicar redirecionamento de entrada e saída em loops.'
key_concepts:
    - 'seq'
    - 'while read'
    - 'Redirecionamento'
    - 'Leitura de arquivos'
    - 'IFS'
estimated_time_minutes: 25
---

# seq, Redirecionamento em Loops e Leitura de Arquivos

## O Comando `seq`

`seq` gera **sequências numéricas**. É a alternativa POSIX à expansão `{1..N}` do Bash:

```bash
# Sintaxe
seq ÚLTIMO            # De 1 até ÚLTIMO
seq PRIMEIRO ÚLTIMO   # De PRIMEIRO até ÚLTIMO
seq PRIMEIRO PASSO ÚLTIMO  # Com incremento

# Exemplos
seq 5           # 1 2 3 4 5
seq 3 7         # 3 4 5 6 7
seq 0 2 10      # 0 2 4 6 8 10
seq 10 -2 0     # 10 8 6 4 2 0 (decrescente)
```

### Opções úteis

```bash
# Separador personalizado (-s)
seq -s ", " 5        # 1, 2, 3, 4, 5

# Largura fixa com zeros (-w)
seq -w 1 10          # 01 02 03 04 05 06 07 08 09 10

# Formato personalizado (-f)
seq -f "arquivo_%03g.txt" 1 5
# arquivo_001.txt
# arquivo_002.txt
# ...
```

### `seq` no `for`

```bash
# POSIX (funciona em sh)
for i in $(seq 1 10); do
    echo "Número: $i"
done

# Criar múltiplos arquivos
for n in $(seq -w 1 5); do
    touch "backup_$n.log"
done
# backup_01.log backup_02.log ... backup_05.log
```

> **📝 LPIC-1:** `seq` é compatível POSIX e funciona em `sh`. `{1..10}` é exclusivo do Bash.

## Leitura de Arquivos Linha a Linha

### Método principal: `while read`

```bash
# Sintaxe com redirecionamento
while read LINHA; do
    echo "→ $LINHA"
done < /etc/hostname

# Sintaxe com pipe (menos recomendado)
cat /etc/hostname | while read LINHA; do
    echo "→ $LINHA"
done
```

> **⚠️ LPIC-1:** Prefira `while read ... done < arquivo` ao invés de `cat arquivo | while read`. O pipe cria um subshell, e variáveis definidas dentro dele **não persistem**!

### Exemplo: Processar /etc/passwd

```bash
#!/bin/bash
# Listar usuários com shell válido

echo "Usuários com shell de login:"
echo "════════════════════════════"

while IFS=: read -r USUARIO _ UID_ GID_ DESCRICAO HOME SHELL; do
    # Filtrar apenas shells válidos (não /nologin, não /false)
    case "$SHELL" in
        */nologin | */false)
            continue
            ;;
    esac

    printf "  %-15s UID:%-5s Shell: %s\n" "$USUARIO" "$UID_" "$SHELL"
done < /etc/passwd
```

### A Variável `IFS`

`IFS` (Internal Field Separator) define o **separador de campos**:

```bash
# IFS padrão: espaço, tab, newline
echo "IFS padrão: '$IFS'"

# Mudar IFS para ler CSV
while IFS=, read -r NOME IDADE CIDADE; do
    printf "Nome: %-10s Idade: %-3s Cidade: %s\n" "$NOME" "$IDADE" "$CIDADE"
done << 'EOF'
João,30,São Paulo
Maria,25,Rio de Janeiro
Carlos,35,Brasília
EOF

# Mudar IFS para ler PATH
IFS=: read -ra DIRETORIOS <<< "$PATH"
for DIR in "${DIRETORIOS[@]}"; do
    echo "  → $DIR"
done
```

> **📝 LPIC-1:** `IFS=:` antes do `read` afeta **apenas aquele comando**. O IFS global não é alterado.

### A Opção `-r` do `read`

```bash
# Sem -r: barras invertidas são interpretadas como escapes
echo "caminho\novo" | read LINHA
echo "$LINHA"    # caminhonovo (\ foi interpretado!)

# Com -r: barras invertidas são preservadas
echo "caminho\novo" | read -r LINHA
echo "$LINHA"    # caminho\novo (preservado!)
```

> **⚠️ LPIC-1:** **Sempre** use `read -r` ao ler arquivos. Isso evita interpretação indesejada de escapes.

## Redirecionamento em Loops

### Saída: redirecionar resultado do loop

```bash
# Redirecionar TODA a saída do loop para um arquivo
for i in $(seq 1 5); do
    echo "Linha $i: $(date)"
done > /tmp/log_loop.txt

# Append (adicionar ao arquivo)
while read -r USUARIO; do
    echo "Processado: $USUARIO"
done < /etc/hostname >> /tmp/log_processamento.txt
```

### Entrada: alimentar o loop com dados

```bash
# Here document
while read -r SERVIDOR PORTA; do
    echo "Verificando $SERVIDOR:$PORTA..."
done << 'EOF'
google.com 443
github.com 443
localhost 8080
EOF

# Here string
while IFS=/ read -r PARTE1 PARTE2 PARTE3; do
    echo "Partes: $PARTE1 / $PARTE2 / $PARTE3"
done <<< "2025/02/20"
```

## Padrões Úteis

### Processar arquivos em lote

```bash
#!/bin/bash
# Renomear todos os .txt para .bak
for ARQUIVO in *.txt; do
    [ -f "$ARQUIVO" ] || continue
    NOVO="${ARQUIVO%.txt}.bak"
    echo "Renomeando: $ARQUIVO → $NOVO"
    # mv "$ARQUIVO" "$NOVO"   # Descomente para executar
done
```

### Monitorar log em tempo real

```bash
#!/bin/bash
# Monitorar um arquivo de log
tail -f /var/log/syslog | while read -r LINHA; do
    case "$LINHA" in
        *error* | *ERROR*)
            echo "🔴 ERRO: $LINHA"
            ;;
        *warning* | *WARNING*)
            echo "🟡 AVISO: $LINHA"
            ;;
    esac
done
```

## Exercício Rápido

1. Use `seq -w` para criar 10 arquivos chamados `log_01.txt` a `log_10.txt`.
2. Leia `/etc/passwd` e exiba apenas os nomes dos usuários com UID >= 1000.
3. Crie um arquivo CSV, depois leia-o linha a linha com `IFS=,` e `while read`.
4. Redirecione a saída de um loop `for` para um arquivo de log.

## Resumo para a Prova

- `seq PRIMEIRO [PASSO] ÚLTIMO` → gera sequência numérica (POSIX)
- `seq -w` → largura fixa com zeros | `seq -s "," ` → separador
- `while read -r LINHA; do ... done < arquivo` → lê linha a linha
- `IFS=:` → separador de campos (afeta apenas o `read` seguinte)
- `read -r` → **sempre usar** (preserva barras invertidas)
- Redirecionar **saída** do loop: `done > arquivo`
- Redirecionar **entrada** do loop: `done < arquivo`
- Evite `cat arquivo | while read` — use redirecionamento `< arquivo`
