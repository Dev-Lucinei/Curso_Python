---
id: ia-lab-lovable-deploy
course_id: especialista-ia
title: 'LAB 7: Publicando seu Primeiro Web App de IA'
order: 5
description: 'O grande final! Use o Lovable para criar e publicar uma aplicação web que resolve um problema real com IA.'
learning_objectives:
    - 'Desenvolver uma aplicação web full-stack do zero.'
    - 'Configurar a integração entre Lovable e Supabase.'
    - 'Implementar uma funcionalidade de IA generativa no frontend.'
    - 'Realizar o deploy e compartilhar o link público.'
key_concepts:
    - 'Full-stack Deployment'
    - 'Supabase Edge Functions'
    - 'React UI'
    - 'Product Launch'
estimated_time_minutes: 90
---

# LAB 7: Publicando seu Primeiro Web App de IA

Chegou o momento de mostrar o seu trabalho para o mundo. Neste laboratório, vamos criar um **"Gerador de Projetos de IA"** — um web app onde o usuário descreve uma ideia e a IA gera uma lista de passos técnicos para implementá-la.

## Passo 1: Iniciando o Projeto no Lovable

1. Acesse [Lovable.dev](https://lovable.dev).
2. Use o prompt inicial:
    > "Crie um aplicativo web moderno usando React e Tailwind. O app deve ter um campo de texto grande para o usuário descrever uma ideia de projeto de IA, um botão de 'Gerar Roadmap' e uma área para exibir a resposta da IA formatada em Markdown."

## Passo 2: Conectando o Supabase (Opcional, mas Recomendado)

1. Clique em **Connect Supabase**.
2. Isso criará uma estrutura de banco de dados para salvar cada ideia gerada pelos usuários.
3. No Lovable, peça para:
    > "Adicione uma aba de 'Histórico' que mostre as ideias geradas anteriormente, buscando os dados do Supabase."

## Passo 3: Integrando a IA

1. O Lovable permite simular a IA ou conectar uma chave real.
2. Para o lab, peça para o Lovable criar uma **Edge Function** no Supabase:
    > "Crie uma função que chame a API da OpenAI (GPT-4o) para gerar o roadmap técnico. Certifique-se de que a resposta seja detalhada e encoraje o uso de LangChain e N8N."

## Passo 4: O Refinamento Visual

Peça ajustes para deixar o app com cara de produto profissional:

- "Mude o tema para Dark Mode com detalhes em roxo neon."
- "Adicione um componente de carregamento (Skeleton) enquanto a IA processa."
- "Garanta que a resposta da IA tenha um botão de 'Copiar para o Clipboard'."

## Passo 5: O Grande Clique (Deploy)

1. Clique no botão **Share** ou **Deploy**.
2. O Lovable gerará uma URL pública (ex: `https://seu-projeto-ia.lovable.app`).
3. Teste o app do celular para garantir a responsividade.

---

## O Desafio Final

Este projeto será a peça central do seu portfólio.

- **Dica:** Adicione uma seção de "Créditos" no rodapé com o seu nome e link para o seu LinkedIn.

---

## Entrega do Lab

Envie a URL pública do seu Web App e responda:

1. Qual foi a maior dificuldade ao conectar a interface com a lógica da IA?
2. Como você explicaria o funcionamento técnico desse app para um cliente leigo em 2 frases?

---

### Parabéns, Especialista!

Você concluiu todos os módulos técnicos e práticos. Agora, o limite é a sua criatividade para orquestrar o futuro com Inteligência Artificial!
