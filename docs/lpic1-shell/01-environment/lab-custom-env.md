---
id: lpic1-lab-custom-env
course_id: shell-script
title: 'Lab: Personalizando o Ambiente Shell'
order: 4
description: 'Laboratório prático: configure variáveis, aliases, funções e o prompt para criar um ambiente de trabalho produtivo — LPIC-1 105.1.'
learning_objectives:
    - 'Aplicar na prática os conceitos de variáveis de ambiente.'
    - 'Criar aliases e funções permanentes.'
    - 'Personalizar o PATH e o prompt PS1.'
    - 'Entender a diferença prática entre source e execução direta.'
key_concepts:
    - 'Configuração prática'
    - 'Personalização'
    - 'Produtividade'
estimated_time_minutes: 25
---

# Lab: Personalizando o Ambiente Shell

## Objetivo

Neste laboratório, você vai **configurar um ambiente Shell completo** do zero, aplicando todos os conceitos do Tópico 105.1 da LPIC-1.

---

## Parte 1: Variáveis de Ambiente (5 min)

### Tarefa 1.1: Criando variáveis

Execute os comandos abaixo e observe o resultado:

```bash
# 1. Crie uma variável LOCAL
MEU_NOME="Seu Nome Aqui"
echo "Nome: $MEU_NOME"

# 2. Verifique que NÃO aparece em env
env | grep MEU_NOME
# (sem resultado — é local!)

# 3. Exporte para o ambiente
export MEU_NOME
env | grep MEU_NOME
# MEU_NOME=Seu Nome Aqui ← Agora aparece!

# 4. Teste em um subshell
bash -c 'echo "No subshell: $MEU_NOME"'
# No subshell: Seu Nome Aqui ← Herdada!
```

### Tarefa 1.2: Manipulando o PATH

```bash
# 1. Crie um diretório para seus scripts pessoais
mkdir -p ~/meus-scripts

# 2. Verifique que NÃO está no PATH
echo $PATH | tr ':' '\n' | grep meus-scripts
# (sem resultado)

# 3. Adicione ao PATH
export PATH="$PATH:$HOME/meus-scripts"

# 4. Confirme
echo $PATH | tr ':' '\n' | grep meus-scripts
# /home/seu-usuario/meus-scripts ← Adicionado!

# 5. Crie um script de teste no novo diretório
cat > ~/meus-scripts/ola.sh << 'EOF'
#!/bin/bash
echo "Olá! Este script está no seu PATH personalizado."
echo "Executado às $(date '+%H:%M:%S')"
EOF
chmod +x ~/meus-scripts/ola.sh

# 6. Execute de qualquer lugar (sem ./)
ola.sh
```

---

## Parte 2: Aliases e Funções (5 min)

### Tarefa 2.1: Aliases úteis

```bash
# 1. Crie aliases temporários
alias ll='ls -la --color=auto'
alias cls='clear'
alias ip='ip -c addr'

# 2. Liste todos os aliases
alias

# 3. Teste
ll /tmp

# 4. Ignore o alias com \
\ls /tmp
# (saída sem cores e sem -la)
```

### Tarefa 2.2: Funções práticas

```bash
# 1. Função para criar diretório e entrar nele
mkcd() {
    mkdir -p "$1" && cd "$1" && echo "Criado e entrou em: $(pwd)"
}

# 2. Teste
mkcd /tmp/teste-lpic1
# Criado e entrou em: /tmp/teste-lpic1

# 3. Função para informações do sistema
sysinfo() {
    echo "═══════════════════════════════"
    echo " Hostname : $(hostname)"
    echo " Usuário  : $USER"
    echo " Shell    : $SHELL"
    echo " Data     : $(date)"
    echo " Uptime   : $(uptime -p)"
    echo "═══════════════════════════════"
}

# 4. Teste
sysinfo
```

---

## Parte 3: Personalização do Prompt (5 min)

### Tarefa 3.1: Customizar PS1

```bash
# 1. Salve o prompt atual
OLD_PS1="$PS1"

# 2. Prompt simples com hora
export PS1='[\t] \u@\h:\w\$ '

# 3. Prompt com cores (verde para usuário, azul para diretório)
export PS1='\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ '

# 4. Prompt minimalista
export PS1='\W → '

# 5. Restaure o prompt original
export PS1="$OLD_PS1"
```

---

## Parte 4: Tornando Permanente (5 min)

### Tarefa 4.1: Editar o ~/.bashrc

Agora vamos tornar tudo permanente:

```bash
# 1. Faça backup do bashrc atual
cp ~/.bashrc ~/.bashrc.backup

# 2. Adicione configurações ao final do arquivo
cat >> ~/.bashrc << 'FINAL'

# === Configurações LPIC-1 Lab ===

# Variáveis de ambiente
export EDITOR=vim
export PATH="$PATH:$HOME/meus-scripts"

# Aliases de produtividade
alias ll='ls -la --color=auto'
alias cls='clear'
alias ..='cd ..'
alias ...='cd ../..'

# Funções úteis
mkcd() {
    mkdir -p "$1" && cd "$1"
}

sysinfo() {
    echo "Host: $(hostname) | User: $USER | $(date '+%d/%m/%Y %H:%M')"
}

# Prompt personalizado
export PS1='\[\033[01;32m\]\u\[\033[00m\]:\[\033[01;34m\]\W\[\033[00m\]\$ '

# === Fim das Configurações LPIC-1 ===
FINAL

# 3. Recarregar
source ~/.bashrc

# 4. Testar
echo "Editor: $EDITOR"
ll ~
sysinfo
```

---

## Parte 5: Verificação source vs bash (5 min)

### Tarefa 5.1: Entendendo a diferença

```bash
# 1. Crie um script que define uma variável
cat > /tmp/define-var.sh << 'EOF'
#!/bin/bash
TESTE_SOURCE="Fui definida!"
echo "Dentro do script: $TESTE_SOURCE"
EOF

# 2. Execute com bash (subshell)
bash /tmp/define-var.sh
echo "Após bash: $TESTE_SOURCE"
# Dentro do script: Fui definida!
# Após bash:                        ← VAZIA!

# 3. Execute com source (shell atual)
source /tmp/define-var.sh
echo "Após source: $TESTE_SOURCE"
# Dentro do script: Fui definida!
# Após source: Fui definida!        ← DISPONÍVEL!
```

> **✅ Conclusão:** `source` mantém variáveis no shell atual. `bash` executa em subshell e as variáveis morrem.

---

## Checklist de Verificação

Antes de finalizar, confirme que você consegue:

- [ ] Criar variáveis locais e de ambiente
- [ ] Diferenciar `env` de `set` na prática
- [ ] Criar aliases e funções úteis
- [ ] Ignorar um alias com `\comando`
- [ ] Personalizar o prompt PS1
- [ ] Adicionar configurações permanentes ao `~/.bashrc`
- [ ] Usar `source` para recarregar configurações
- [ ] Explicar por que `source` é diferente de executar com `bash`

## Limpeza (Opcional)

```bash
# Restaurar o bashrc original se desejar
cp ~/.bashrc.backup ~/.bashrc
source ~/.bashrc
```
