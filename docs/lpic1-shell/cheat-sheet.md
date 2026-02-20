---
id: lpic1-cheat-sheet
course_id: shell-script
title: 'Referência Rápida: Shell Script LPIC-1'
order: 17
description: 'Guia de consulta rápida com todos os comandos, operadores e estruturas essenciais para o Tópico 105 da LPIC-1.'
learning_objectives:
    - 'Consultar rapidamente qualquer conceito do Tópico 105.'
    - 'Revisar antes da prova LPIC-1.'
key_concepts:
    - 'Referência'
    - 'Cheat Sheet'
    - 'LPIC-1'
estimated_time_minutes: 15
---

# Referência Rápida: Shell Script LPIC-1 (Tópico 105)

## 105.1 — Ambiente Shell

### Variáveis

```bash
VAR="valor"          # Local
export VAR="valor"   # Ambiente (herdada por subprocessos)
unset VAR            # Remove variável
env                  # Lista variáveis de ambiente
set                  # Lista TUDO (locais + ambiente + funções)
printenv VAR         # Valor de uma variável de ambiente
```

### Variáveis Especiais do Sistema

| Variável | Descrição                       |
| -------- | ------------------------------- |
| `HOME`   | Diretório home                  |
| `PATH`   | Diretórios de busca de comandos |
| `SHELL`  | Shell padrão                    |
| `USER`   | Usuário atual                   |
| `LANG`   | Idioma/locale                   |
| `PS1`    | Prompt primário                 |
| `PS2`    | Prompt de continuação           |
| `PWD`    | Diretório atual                 |

### Aliases

```bash
alias ll='ls -la'    # Criar alias
unalias ll           # Remover alias
alias                # Listar todos
\comando             # Ignorar alias (executar o original)
```

### Arquivos de Configuração

| Arquivo               | Tipo               | Quando carrega          |
| --------------------- | ------------------ | ----------------------- |
| `/etc/profile`        | Login, Global      | Ao fazer login          |
| `/etc/profile.d/*.sh` | Login, Global      | Via /etc/profile        |
| `~/.bash_profile`     | Login, Pessoal     | Login (prioridade 1)    |
| `~/.profile`          | Login, Pessoal     | Login (prioridade 3)    |
| `/etc/bash.bashrc`    | Non-login, Global  | Cada terminal           |
| `~/.bashrc`           | Non-login, Pessoal | Cada terminal           |
| `~/.bash_logout`      | Logout             | Ao encerrar login shell |

```bash
source ~/.bashrc     # Recarregar configurações
. ~/.bashrc          # Igual ao source
```

---

## 105.2 — Shell Scripting

### Estrutura Básica

```bash
#!/bin/bash          # Shebang (SEMPRE na primeira linha)
# Comentário
echo "Olá"           # Saída
printf "%s\n" "Olá"  # Saída formatada
read -p "Nome: " N   # Entrada
read -r LINHA        # Entrada segura (preserva \)
```

### Execução de Scripts

| Método             | Permissão   | Shebang | Escopo      |
| ------------------ | ----------- | ------- | ----------- |
| `./script.sh`      | Precisa +x  | Usa     | Subshell    |
| `bash script.sh`   | Não precisa | Ignora  | Subshell    |
| `source script.sh` | Não precisa | Ignora  | Shell atual |

```bash
chmod u+x script.sh  # Dar permissão de execução
chmod 755 script.sh   # rwxr-xr-x
```

### Variáveis Especiais do Script

| Variável    | Descrição                      |
| ----------- | ------------------------------ |
| `$0`        | Nome do script                 |
| `$1` - `$9` | Argumentos posicionais         |
| `$@`        | Todos os args (preserva aspas) |
| `$*`        | Todos os args (string única)   |
| `$#`        | Número de argumentos           |
| `$$`        | PID do processo                |
| `$?`        | Exit code do último comando    |
| `$!`        | PID do último background       |

### Condicionais

```bash
if [ condição ]; then
    comandos
elif [ condição ]; then
    comandos
else
    comandos
fi
```

### Operadores de Comparação

| Numéricos         | Strings        | Arquivos       |
| ----------------- | -------------- | -------------- |
| `-eq` igual       | `=` igual      | `-f` arquivo   |
| `-ne` diferente   | `!=` diferente | `-d` diretório |
| `-lt` menor       | `-z` vazio     | `-e` existe    |
| `-gt` maior       | `-n` não vazio | `-r` leitura   |
| `-le` menor/igual |                | `-w` escrita   |
| `-ge` maior/igual |                | `-x` execução  |
|                   |                | `-s` não vazio |
|                   |                | `-L` link      |

### Operadores Lógicos

```bash
[ cond1 ] && [ cond2 ]   # AND (entre comandos)
[ cond1 ] || [ cond2 ]   # OR (entre comandos)
[ ! condição ]            # NOT
[ cond1 -a cond2 ]        # AND (dentro de [ ])
[ cond1 -o cond2 ]        # OR (dentro de [ ])
```

### case

```bash
case "$VAR" in
    padrão1) comandos ;;
    pad2|pad3) comandos ;;
    *) default ;;
esac
```

### Loops

```bash
# for
for VAR in lista; do
    comandos
done

# while
while [ condição ]; do
    comandos
done

# until
until [ condição ]; do
    comandos
done

# Controle
break      # Sair do loop
continue   # Próxima iteração
```

### seq

```bash
seq 5            # 1 2 3 4 5
seq 2 8          # 2 3 4 5 6 7 8
seq 0 2 10       # 0 2 4 6 8 10
seq -w 1 5       # 01 02 03 04 05
```

### Funções

```bash
funcao() {
    local VAR="local"   # Variável local
    echo "$1"           # Argumento da função
    return 0            # Código de saída
}
RESULTADO=$(funcao "arg")  # Capturar saída
```

### Sinais e trap

```bash
trap 'comandos' EXIT     # Ao sair (sempre)
trap 'comandos' INT      # Ctrl+C
trap 'comandos' TERM     # kill
trap '' SINAL             # Ignorar sinal
trap - SINAL              # Restaurar padrão
```

### exec e Substituição

```bash
exec comando           # Substitui o shell
exec > arquivo         # Redireciona toda saída
RESULTADO=$(comando)   # Substituição moderna
RESULTADO=`comando`    # Substituição antiga (backticks)
```

### Códigos de Saída Comuns

| Código | Significado            |
| ------ | ---------------------- |
| 0      | Sucesso                |
| 1      | Erro genérico          |
| 2      | Uso incorreto          |
| 126    | Sem permissão          |
| 127    | Comando não encontrado |
| 130    | Ctrl+C (128+2)         |
