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

# --- Subtópicos interativos -------------------------------------------------
# Cada aula é quebrada em subtópicos curtos (pelos títulos h2/h3 do conteúdo
# original; sem títulos, por grupos de parágrafos). Cada subtópico carrega a
# ideia central em poucas linhas, o trecho integral do conteúdo (nada se
# perde), o vídeo correspondente quando houver e uma microinteração de
# formato variado com feedback imediato na interface.
def _texto(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()

def _pedacos(licao):
    conteudo = licao.get("conteudo", "") or ""
    partes = re.split(r"(<h[23][^>]*>.*?</h[23]>)", conteudo, flags=re.S)
    pedacos, titulo_atual, corpo = [], None, ""
    def fechar():
        if titulo_atual is not None or len(_texto(corpo)) > 80:
            pedacos.append((titulo_atual or licao["titulo"], corpo))
    for parte in partes:
        m = re.match(r"<h[23][^>]*>(.*?)</h[23]>", parte, flags=re.S)
        if m:
            fechar(); titulo_atual, corpo = _texto(m.group(1)), ""
        else:
            corpo += parte
    fechar()
    if len(pedacos) <= 1 and len(_texto(conteudo)) > 1200:
        # Sem títulos internos: grupos de até ~2 parágrafos por subtópico.
        paras = re.findall(r"<p>.*?</p>|<pre>.*?</pre>|<ul>.*?</ul>", conteudo, flags=re.S)
        if len(paras) > 2:
            pedacos = [(licao["titulo"] + (f" — parte {i//2+1}" if i else ""),
                        "".join(paras[i:i+2])) for i in range(0, len(paras), 2)]
    return pedacos or [(licao["titulo"], conteudo)]

def _opcoes(certa, pool, semente):
    # Distratores dos primeiros itens do pool (conceitos do próprio capítulo),
    # girando o ponto de partida pela semente para variar entre subtópicos.
    janela = pool[:14]
    outras, vistos = [], {certa.lower()}
    for i in range(len(janela)):
        cand = janela[(semente + i) % len(janela)] if janela else ""
        if cand and cand.lower() not in vistos:
            outras.append(cand); vistos.add(cand.lower())
        if len(outras) == 3:
            break
    opcoes = outras + [certa]
    pos = semente % len(opcoes)
    opcoes.remove(certa); opcoes.insert(pos, certa)
    return opcoes

FORMATOS = ["toque", "vf", "lacuna", "previsao", "ordenar"]

def _micro(formato, licao, conceito, pool, semente):
    if formato == "vf":
        if semente % 2 == 0:
            return {"formato": "vf", "pergunta": f"Verdadeiro ou falso: “{conceito}” é um conceito central de {licao['titulo']}.",
                    "opcoes": ["Verdadeiro", "Falso"], "certa": "Verdadeiro",
                    "explicacao": f"Sim: {conceito} está entre os conceitos-chave desta aula."}
        outro = next((c for c in pool[:14] if c.lower() != conceito.lower()), "Outro tema")
        return {"formato": "vf", "pergunta": f"Verdadeiro ou falso: “{outro}” é o conceito central deste subtópico de {licao['titulo']}.",
                "opcoes": ["Verdadeiro", "Falso"], "certa": "Falso",
                "explicacao": f"Não: aqui o foco é {conceito}."}
    if formato == "lacuna":
        return {"formato": "lacuna", "pergunta": f"Complete: neste subtópico de {licao['titulo']}, o conceito-chave é ____.",
                "opcoes": _opcoes(conceito, pool, semente), "certa": conceito,
                "explicacao": f"Isso: {conceito}."}
    if formato == "previsao":
        exemplos = licao.get("exemplos") if isinstance(licao.get("exemplos"), list) else []
        if exemplos:
            ex = exemplos[semente % len(exemplos)]
            return {"formato": "previsao", "pergunta": "Antes de rodar: qual conceito este código demonstra?",
                    "codigo": ex.get("code", ""), "opcoes": _opcoes(conceito, pool, semente),
                    "certa": conceito, "explicacao": ex.get("explanation", "") or f"Demonstra: {conceito}."}
        formato = "toque"
    if formato == "ordenar":
        passos = [_texto(c) for c in licao.get("conceitos", [])[:3]]
        if len(passos) == 3 and len(set(passos)) == 3:
            embaralhados = [passos[1], passos[2], passos[0]] if semente % 2 else [passos[2], passos[0], passos[1]]
            return {"formato": "ordenar", "pergunta": f"Toque na ordem em que estes conceitos aparecem em {licao['titulo']}:",
                    "opcoes": embaralhados, "certa": passos,
                    "explicacao": "Ordem da aula: " + " → ".join(passos) + "."}
        formato = "toque"
    return {"formato": "toque", "pergunta": f"Qual conceito é o foco deste subtópico de {licao['titulo']}?",
            "opcoes": _opcoes(conceito, pool, semente), "certa": conceito,
            "explicacao": f"Isso: {conceito}."}

def subtopicos_do_capitulo(licoes, videos_cap, pool_conceitos, semente0):
    # Distratores plausíveis: primeiro conceitos das outras aulas do capítulo.
    locais = []
    for l in licoes:
        for c in l.get("conceitos", []):
            t = _texto(c)
            if t and t not in locais:
                locais.append(t)
    pool_conceitos = locais + [c for c in pool_conceitos if c not in locais]
    subs = []
    for l in licoes:
        conceitos = [_texto(c) for c in l.get("conceitos", [])] or [l["titulo"]]
        for j, (titulo, corpo) in enumerate(_pedacos(l)):
            ideia = _texto(re.search(r"<p>(.*?)</p>", corpo, flags=re.S).group(1)) if "<p>" in corpo else _texto(corpo)
            ideia = (ideia[:300] + "…") if len(ideia) > 300 else ideia
            conceito = conceitos[j % len(conceitos)]
            semente = semente0 + len(subs)
            subs.append({"id": f"{l['id']}#{j}", "licao": l["titulo"], "titulo": titulo,
                         "ideia": ideia or l.get("descricao", ""), "conteudo": corpo,
                         "conceito": conceito, "videos": [],
                         "micro": _micro(FORMATOS[semente % len(FORMATOS)], l, conceito, pool_conceitos, semente)})
    # Vídeo -> subtópico de maior afinidade de palavras (penaliza subtópico
    # que já tem vídeo, para espalhar em vez de empilhar).
    def tokens(t):
        return {w for w in re.findall(r"[a-zà-ÿ0-9]+", t.lower()) if len(w) > 3}
    for v in videos_cap:
        tv = tokens(v.get("titulo", ""))
        melhor, melhor_pontos = None, -10**9
        for sub in subs:
            pontos = len(tv & tokens(sub["titulo"] + " " + sub["licao"] + " " + sub["conceito"])) * 10 - len(sub["videos"]) * 3
            if pontos > melhor_pontos:
                melhor, melhor_pontos = sub, pontos
        if melhor is not None:
            melhor["videos"].append(v)
    return subs

def main():
    aulas, exercicios = carregar()
    vids = videos()
    usados, capitulos = set(), []
    pool_conceitos = sorted({_texto(c) for l in aulas.values() for c in l.get("key_concepts", []) if _texto(c)})
    semente = 0
    # Numeração exibida é individual por curso, exceto os cursos de Python
    # (Básico/Intermediário/Avançado), relacionados: sequência contínua 1-13.
    # "numero" continua global e estável: é a chave do progresso salvo.
    def grupo(trilha):
        return "Python" if trilha.startswith("Python ") else trilha
    totais = {}
    for trilha, _, _ in CAPITULOS:
        totais[grupo(trilha)] = totais.get(grupo(trilha), 0) + 1
    contadores = {}
    for i, (trilha, titulo, ids) in enumerate(CAPITULOS, 1):
        contadores[grupo(trilha)] = contadores.get(grupo(trilha), 0) + 1
        numero_curso = contadores[grupo(trilha)]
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
        subs = subtopicos_do_capitulo(licoes, vids.get(i, []), pool_conceitos, semente)
        semente += len(subs)
        capitulos.append({"numero":i,"numero_curso":numero_curso,"total_curso":totais[grupo(trilha)],
                          "trilha":trilha,"titulo":titulo,"licoes":licoes,
                          "videos":vids.get(i,[]),"subtopicos":subs})
    faltando = set(aulas) - usados
    assert not faltando, f"aulas fora dos capítulos: {faltando}"
    total_ex = sum(len(l["exercicios"]) for c in capitulos for l in c["licoes"])
    total_v = sum(len(c["videos"]) for c in capitulos)
    saida = {"capitulos":capitulos}
    destino = os.path.join(RAIZ,"curso-interativo/src/dados.json")
    json.dump(saida, open(destino,"w"), ensure_ascii=False)
    total_sub = sum(len(c["subtopicos"]) for c in capitulos)
    total_micro = sum(1 for c in capitulos for s_ in c["subtopicos"] if s_["micro"])
    total_vmap = sum(len(s_["videos"]) for c in capitulos for s_ in c["subtopicos"])
    assert total_vmap == total_v, f"vídeos mapeados {total_vmap} != {total_v}"
    assert total_micro == total_sub
    print(f"{len(capitulos)} capítulos, {len(usados)} aulas, {total_ex} exercícios, {total_v} vídeos, {total_sub} subtópicos, {total_micro} microinterações, {total_vmap} vídeos mapeados -> {destino} ({os.path.getsize(destino)//1024} KB)")

if __name__ == "__main__":
    main()
