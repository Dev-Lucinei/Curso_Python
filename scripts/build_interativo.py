#!/usr/bin/env python3
"""Gera curso-interativo/src/dados.json a partir das aulas/exercícios originais
(projects/data/*) + curadoria de vídeos verificada (curadoria-*.json).
Nenhuma aula é apagada: as 139 aulas e 219 exercícios são reorganizados
em 30 capítulos no molde de 8 estações do curso de arquitetura de IA."""
import json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (trilha, título do capítulo, ids das aulas na ordem)
CAPITULOS = [
 ("Python Básico","Fundamentos: programação, ambiente e primeiro programa",["intro-programacao-python","configurando-ambiente-python","ola-mundo-python"]),
 ("Python Básico","Variáveis, tipos e operadores",["variaveis-tipos-dados-numericos","tipos-dados-string-booleano","operadores-python","precedencia-conversao-tipos"]),
 ("Python Básico","Condicionais e laços de repetição",["condicionais-if-elif-else","loop-for","loop-while","controle-loops-break-continue-pass"]),
 ("Python Básico","Coleções: listas, tuplas, dicionários e conjuntos",["listas-python-basico","listas-python-avancado","tuplas-python","dicionarios-python-basico","dicionarios-python-avancado","conjuntos-python"]),
 ("Python Básico","Funções e projeto final do básico",["funcoes-python-definicao-chamada","funcoes-python-argumentos-escopo","projeto-final-curso-basico"]),
 ("Python Intermediário","POO: classes, herança, polimorfismo e abstração",["poo-intro-conceitos","poo-classes-objetos-python","poo-heranca-python","poo-polimorfismo-abstracao-python"]),
 ("Python Intermediário","Módulos, pacotes, arquivos, CSV e JSON",["modulos-python-basico","modulos-pacotes-python","arquivos-pastas-python","formatos-arquivos-csv-json"]),
 ("Python Intermediário","Regex, APIs web e bancos de dados",["expressoes-regulares-python","apis-requisicoes-web-python","bancos-dados-intro-python"]),
 ("Python Intermediário","Testes, exceções e projeto final intermediário",["testes-python-intro","tratamento-excecoes","projeto-final-curso-intermediario"]),
 ("Python Avançado","POO avançada: patterns, metaclasses e decoradores",["poo-avancado-patterns","poo-avancado-metaclasses-decorators","poo-avancado-patterns-parte2"]),
 ("Python Avançado","Estruturas de dados, algoritmos e geradores",["estruturas-algoritmos-avancados","estruturas-algoritmos-avancados-impl","estruturas-algoritmos-avancados-ordenacao-grafos","python-avancado-generators"]),
 ("Python Avançado","Web com Flask e Django",["web-flask-intro","web-flask-avancado","web-django-intro","web-django-forms-security"]),
 ("Python Avançado","Dados, concorrência, GUI e projeto final avançado",["data-science-numpy-pandas","data-science-matplotlib-sklearn","concorrencia-paralelismo","gui-tkinter-intro","topicos-especiais-python","projetos-avancados-python","projeto-final-curso-avancado"]),
 ("Machine Learning","Fundamentos de ML e regressões",["ml-intro-conceitos","ml-regressao-linear","ml-regressao-polinomial","ml-regressao-logistica"]),
 ("Machine Learning","Classificação: árvores, florestas, SVM e métricas",["ml-arvores-decisao","ml-random-forest","ml-svm","ml-metricas-classificacao","ml-validacao-cruzada","ml-otimizacao-hiperparametros"]),
 ("Machine Learning","Clustering, PCA, Transformers e embeddings",["ml-kmeans-clustering","ml-pca","ml-transformers","ml-modelos-transformers","ml-embeddings"]),
 ("Machine Learning","Deep learning, ética e projeto final de ML",["ml-intro-deep-learning","ml-etica-vies","ml-projeto-final"]),
 ("Especialista em IA","Fundamentos e produtividade com IA",["ia-pensamento-computacional","ia-hardware-software","ia-terminal-ide","ia-produtividade-generativa","ia-lab-roadmap","ia-planejamento-erros"]),
 ("Especialista em IA","Python essencial, anatomia do LLM e prompts",["ia-python-variaveis","ia-python-fluxo","ia-anatomia-llm","ia-prompt-techniques","ia-lab-prompts"]),
 ("Especialista em IA","Bibliotecas, funções, estruturas e chatbot",["ia-python-bibliotecas","ia-python-funcoes-custom","ia-python-estruturas-compostas","ia-python-excecoes","ia-lab-chatbot"]),
 ("Especialista em IA","Busca, lógica, ML e deep learning aplicados",["ia-busca-estados","ia-logica-conhecimento","ia-ml-fundamentos","ia-deep-learning","ia-lab-ml-classificacao"]),
 ("Especialista em IA","Automação com n8n e APIs de IA",["ia-automacao-n8n","ia-n8n-integracao","ia-openai-api","ia-fine-tuning","ia-gestao-api","ia-lab-n8n-automacao"]),
 ("Especialista em IA","LangChain, RAG, agentes e Hugging Face",["ia-langchain-intro","ia-rag-vector","ia-langgraph-agentes","ia-huggingface-local","ia-lab-rag-avancado"]),
 ("Especialista em IA","Produto, governança, carreira e deploy",["ia-fullstack-lovable","ia-etica-governanca","ia-negociacao-estratégia","ia-carreira-portfolio","ia-lab-lovable-deploy"]),
 ("Git Avançado","Git: fundamentos, primeiro commit e branches",["cheat-sheet","01-basic-theory-basics","01-basic-lab-first-commit","02-intermediario-theory-branches","02-intermediario-lab-merge-conflict"]),
 ("Git Avançado","Git internals e manipulação de histórico",["01-internals-theory","01-internals-lab-objects","02-advanced-history-theory-rebase","02-advanced-history-lab-interactive-rebase"]),
 ("Git Avançado","Workflows, hooks, bisect, LFS e submódulos",["03-workflows-theory-gitflow","03-workflows-lab-workflow-sim","04-tools-theory-hooks","04-tools-lab-bisect","05-complex-structures-theory-lfs","05-complex-structures-theory-submodules"]),
 ("Shell Script LPIC-1","Ambiente shell e estrutura de scripts",["lpic1-env-vars","lpic1-aliases","lpic1-config-files","lpic1-lab-custom-env","lpic1-script-structure","lpic1-execution","lpic1-lab-hello-args"]),
 ("Shell Script LPIC-1","Condicionais e laços em shell",["lpic1-conditionals","lpic1-case","lpic1-lab-validation","lpic1-loops","lpic1-seq-redirect","lpic1-lab-backup"]),
 ("Shell Script LPIC-1","Funções, sinais e script modular",["lpic1-functions","lpic1-signals-exec","lpic1-lab-modular","lpic1-cheat-sheet"]),
]

def carregar():
    aulas, exercicios = {}, {}
    for slug in ["basic","intermediate","advanced","machine-learn","especialista-ia","git-advanced","shell-script"]:
        for l in json.load(open(os.path.join(RAIZ,"projects/data",slug,"lessons.json"))):
            aulas[l["id"]] = l
        for e in json.load(open(os.path.join(RAIZ,"projects/data",slug,"exercises.json"))):
            exercicios.setdefault(e["lesson_id"], []).append(e)
    return aulas, exercicios

def videos():
    por_cap = {}
    for nome in ["curadoria-guanabara.json","curadoria-ptbr-a.json","curadoria-ptbr-b.json"]:
        caminho = os.path.join(RAIZ, nome)
        if not os.path.exists(caminho):
            print("aviso: sem", nome); continue
        for v in json.load(open(caminho)):
            por_cap.setdefault(int(v["capitulo"]), []).append(v)
    return por_cap

def main():
    aulas, exercicios = carregar()
    vids = videos()
    usados, capitulos = set(), []
    for i, (trilha, titulo, ids) in enumerate(CAPITULOS, 1):
        licoes = []
        for lid in ids:
            l = aulas[lid]; usados.add(lid)
            licoes.append({
                "id": lid, "titulo": l["title"], "descricao": l.get("description",""),
                "objetivos": l.get("learning_objectives",[]), "conceitos": l.get("key_concepts",[]),
                "conteudo": l.get("content",""), "exemplos": l.get("examples",[]),
                "resumo": l.get("summary",""), "minutos": l.get("estimated_time_minutes",0),
                "exercicios": ([{"id":e["id"],"titulo":e["title"],"descricao":e.get("description",""),
                    "instrucoes":e.get("instructions",""),"inicial":e.get("initial_code",""),
                    "solucao":e.get("solution_code",""),"teste":e.get("test_code",""),
                    "dificuldade":e.get("difficulty","")} for e in exercicios.get(lid,[])]
                    or [{"id":f"lab-gerado-{lid}","titulo":f"Laboratório de aplicação: {l['title']}",
                         "descricao":"Exercício gerado para cobrir lacuna: esta aula não tinha exercício no projeto original.",
                         "instrucoes":"Escreva código ou um roteiro comentado aplicando os conceitos centrais da aula: "+", ".join(re.sub(r"<[^>]+>","",c) for c in l.get("key_concepts",[])[:4])+". Inclua os nomes dos conceitos nos comentários e um exemplo executável ou passo a passo.",
                         "inicial":"# Aplique aqui os conceitos da aula\n",
                         "solucao":"# "+" ".join(re.sub(r"<[^>]+>","",c) for c in l.get("key_concepts",[])[:4])+"\n# exemplo aplicado com entrada, processamento e saída conferida",
                         "teste":"","dificuldade":"aplicação"}]),
            })
        capitulos.append({"numero":i,"trilha":trilha,"titulo":titulo,"licoes":licoes,
                          "videos":vids.get(i,[])})
    faltando = set(aulas) - usados
    assert not faltando, f"aulas fora dos capítulos: {faltando}"
    total_ex = sum(len(l["exercicios"]) for c in capitulos for l in c["licoes"])
    total_v = sum(len(c["videos"]) for c in capitulos)
    saida = {"capitulos":capitulos}
    destino = os.path.join(RAIZ,"curso-interativo/src/dados.json")
    json.dump(saida, open(destino,"w"), ensure_ascii=False)
    print(f"{len(capitulos)} capítulos, {len(usados)} aulas, {total_ex} exercícios, {total_v} vídeos -> {destino} ({os.path.getsize(destino)//1024} KB)")

if __name__ == "__main__":
    main()
