---
id: lpic1-loops
course_id: shell-script
title: 'Loops: for, while e until'
order: 11
description: 'Domine os loops do Shell para automatizar tarefas repetitivas — for, while, until, break e continue — LPIC-1 105.2.'
learning_objectives:
    - 'Usar o loop for para iterar sobre listas, arquivos e sequências.'
    - 'Usar while e until para loops condicionais.'
    - 'Controlar fluxo com break e continue.'
key_concepts:
    - 'for'
    - 'while'
    - 'until'
    - 'break'
    - 'continue'
    - 'do/done'
estimated_time_minutes: 25
---

# Loops: for, while e until

## Loop `for`

O `for` itera sobre uma **lista de itens**:

```bash
# Sintaxe básica
for VARIAVEL in lista_de_itens; do
    comandos
done
```

### Iterando sobre uma lista explícita

```bash
for FRUTA in maçã banana laranja uva; do
    echo "Fruta: $FRUTA"
done
# Fruta: maçã
# Fruta: banana
# Fruta: laranja
# Fruta: uva
```

### Iterando sobre arquivos

```bash
# Todos os scripts .sh no diretório atual
for SCRIPT in *.sh; do
    echo "Encontrado: $SCRIPT"
done

# Arquivos de configuração
for CONF in /etc/*.conf; do
    echo "Config: $CONF ($(wc -l < "$CONF") linhas)"
done
```

### Iterando sobre saída de comandos

```bash
# Listar usuários do sistema
for USUARIO in $(cat /etc/passwd | cut -d: -f1); do
    echo "Usuário: $USUARIO"
done

# Listar arquivos grandes
for ARQUIVO in $(find /tmp -size +1M -type f 2>/dev/null); do
    echo "Grande: $ARQUIVO"
done
```

### Iteração numérica com `{início..fim}`

```bash
# Contar de 1 a 5
for i in {1..5}; do
    echo "Número: $i"
done

# Contar de 0 a 20, pulando de 5 em 5
for i in {0..20..5}; do
    echo "Valor: $i"
done
# Valor: 0, 5, 10, 15, 20
```

> **⚠️ LPIC-1:** A expansão `{1..5}` é exclusiva do **Bash**. Em `sh`, use `seq` (visto na próxima lição).

### `for` estilo C (Bash only)

```bash
for ((i=1; i<=10; i++)); do
    echo "Contagem: $i"
done
```

## Loop `while`

O `while` repete **enquanto** a condição for verdadeira:

```bash
# Sintaxe
while [ condição ]; do
    comandos
done
```

### Exemplos

```bash
# Contador simples
CONTADOR=1
while [ $CONTADOR -le 5 ]; do
    echo "Contagem: $CONTADOR"
    CONTADOR=$((CONTADOR + 1))
done

# Esperar um arquivo aparecer
while [ ! -f /tmp/sinal.txt ]; do
    echo "Aguardando arquivo..."
    sleep 2
done
echo "Arquivo encontrado!"

# Menu com while (loop infinito controlado)
while true; do
    read -p "Digite 'sair' para encerrar: " CMD
    if [ "$CMD" = "sair" ]; then
        break
    fi
    echo "Você digitou: $CMD"
done
```

## Loop `until`

O `until` é o **oposto** do `while` — repete **até** que a condição seja verdadeira:

```bash
# Sintaxe
until [ condição ]; do
    comandos
done
```

### Exemplo

```bash
# Esperar um serviço iniciar
until ping -c1 google.com &>/dev/null; do
    echo "Sem conexão. Tentando novamente em 5s..."
    sleep 5
done
echo "Conexão estabelecida!"

# Countdown
CONTAGEM=5
until [ $CONTAGEM -eq 0 ]; do
    echo "$CONTAGEM..."
    CONTAGEM=$((CONTAGEM - 1))
    sleep 1
done
echo "🚀 Lançar!"
```

> **📝 LPIC-1:** `while [ condição ]` = executa enquanto verdadeiro. `until [ condição ]` = executa enquanto falso (até ser verdadeiro).

## Controle de Fluxo: `break` e `continue`

### `break` — Sai do loop imediatamente

```bash
for i in {1..100}; do
    if [ $i -gt 5 ]; then
        echo "Parando no $i"
        break
    fi
    echo "Processando: $i"
done
# Processando: 1, 2, 3, 4, 5
# Parando no 6
```

### `continue` — Pula para a próxima iteração

```bash
for i in {1..10}; do
    # Pular números pares
    if [ $((i % 2)) -eq 0 ]; then
        continue
    fi
    echo "Ímpar: $i"
done
# Ímpar: 1, 3, 5, 7, 9
```

### `break N` e `continue N` — Loops aninhados

```bash
# break 2 sai de DOIS níveis de loop
for i in {1..3}; do
    for j in {1..3}; do
        if [ $j -eq 2 ]; then
            break 2    # Sai de AMBOS os loops
        fi
        echo "$i-$j"
    done
done
# Apenas: 1-1
```

## Comparação dos Loops

| Loop    | Quando usar                          | Exemplo                       |
| ------- | ------------------------------------ | ----------------------------- |
| `for`   | Iterar sobre lista conhecida         | Arquivos, usuários, sequência |
| `while` | Repetir enquanto condição verdadeira | Esperar evento, ler arquivo   |
| `until` | Repetir até condição ser verdadeira  | Esperar conexão, retry        |

## Exercício Rápido

1. Use `for` para listar todos os arquivos `.conf` em `/etc/` e contar quantos existem.
2. Use `while` para criar um menu que aceita comandos até o usuário digitar "sair".
3. Use `until` para criar um countdown de 10 até 1.
4. Use `break` para sair de um loop quando encontrar um arquivo específico.

## Resumo para a Prova

- `for VAR in lista; do ... done` → itera sobre lista
- `while [ condição ]; do ... done` → repete enquanto verdadeiro
- `until [ condição ]; do ... done` → repete até ser verdadeiro
- `break` → sai do loop | `break N` → sai de N níveis
- `continue` → pula iteração | `continue N` → pula N níveis
- `{1..10}` → expansão Bash | `seq` → alternativa POSIX
