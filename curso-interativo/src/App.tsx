import { useEffect, useMemo, useState } from "react";
import dados from "./dados.json";
import { api } from "./api";

// Fluxo leve por subtópicos: cada capítulo é uma sequência de doses curtas —
// ideia central em poucas linhas, vídeo do subtópico logo abaixo (quando há),
// microinteração imediata com feedback e check de avanço. O conteúdo integral
// da aula continua acessível em "Aprofundar" dentro do próprio subtópico.
type Video = { titulo: string; canal: string; duracao_seg?: number; url: string; id: string; idioma_status?: string };
type Exercicio = { id: string; titulo: string; descricao: string; instrucoes: string; inicial: string; solucao: string; teste: string; dificuldade: string };
type Licao = { id: string; titulo: string; descricao: string; objetivos: string[]; conceitos: string[]; conteudo: string; exemplos: { title: string; code: string; explanation: string }[] | string; resumo: string; minutos: number; exercicios: Exercicio[] };
type Micro = { formato: string; pergunta: string; codigo?: string; opcoes: string[]; certa: string | string[]; explicacao: string };
type Subtopico = { id: string; licao: string; titulo: string; ideia: string; conteudo: string; conceito: string; videos: Video[]; micro: Micro };
type Capitulo = { numero: number; numero_curso?: number; total_curso?: number; trilha: string; titulo: string; licoes: Licao[]; videos: Video[]; subtopicos: Subtopico[] };
const CAPS = (dados as { capitulos: Capitulo[] }).capitulos;
// Numeração exibida: individual por curso; os cursos de Python mantêm a
// sequência contínua entre si. "numero" segue global/estável (chave do progresso).
const numExibido = (c: Capitulo) => c.numero_curso ?? c.numero;
const CURSOS = [...new Set(CAPS.map((c) => c.trilha))];
const SIGLA: Record<string, string> = { "Python Básico": "Py1", "Python Intermediário": "Py2", "Python Avançado": "Py3", "Machine Learning": "ML", "Especialista em IA": "IA", "Git Avançado": "Git", "Shell Script LPIC-1": "Sh" };
const ESTACOES = ["Aquecimento", "Subtópicos", "Mapa", "Cenário", "Laboratório", "Quiz de saída", "Checklist"];
const ROTULO_MICRO: Record<string, string> = { toque: "⚡ Toque rápido", vf: "⚖️ Verdadeiro ou falso", lacuna: "🧩 Complete a lacuna", previsao: "🔮 Preveja antes de rodar", ordenar: "🔢 Toque na ordem" };
const strip = (s: string) => s.replace(/<[^>]+>/g, "");
const dur = (s?: number) => (s ? `${Math.floor(s / 60)} min` : "");
type Estado = { feitos: Record<string, boolean>; codigos: Record<string, string>; capitulo: number; subFeitos?: Record<string, boolean>; posicao?: Record<string, number> };

function MicroInteracao({ micro, feito, aoAcertar }: { micro: Micro; feito: boolean; aoAcertar: () => void }) {
  const [resp, setResp] = useState<string>("");
  const [ordem, setOrdem] = useState<string[]>([]);
  const acertou = feito || (micro.formato === "ordenar"
    ? ordem.length === (micro.certa as string[]).length && ordem.every((o, i) => o === (micro.certa as string[])[i])
    : resp !== "" && resp === micro.certa);
  const errouOrdem = micro.formato === "ordenar" && ordem.length === (micro.certa as string[]).length && !acertou;
  useEffect(() => { if (acertou && !feito) aoAcertar(); }, [acertou]);
  const tocarOrdem = (o: string) => { if (!ordem.includes(o)) setOrdem([...ordem, o]); };
  return <div className="rounded-xl border-2 border-dashed border-[var(--accent)] bg-[var(--surface)] p-4">
    <p className="text-xs font-bold uppercase tracking-wide text-[var(--accent)]">{ROTULO_MICRO[micro.formato] || "⚡ Microinteração"}</p>
    <p className="mt-1 font-semibold">{micro.pergunta}</p>
    {micro.codigo && <pre className="mt-2 overflow-x-auto rounded-lg bg-[var(--surface2)] p-3 font-mono text-sm">{micro.codigo}</pre>}
    <div className="mt-3 flex flex-wrap gap-2">
      {micro.opcoes.map((o) => {
        const escolhida = micro.formato === "ordenar" ? ordem.includes(o) : resp === o;
        const certa = micro.formato === "ordenar" ? (micro.certa as string[])[ordem.indexOf(o)] === o : o === micro.certa;
        return <button key={o} disabled={acertou}
          onClick={() => (micro.formato === "ordenar" ? tocarOrdem(o) : setResp(o))}
          className={`rounded-full border px-4 py-2 text-sm font-medium transition ${escolhida ? (certa ? "bg-[var(--green-bg)] border-[var(--green)]" : "bg-[var(--red-bg)] border-[var(--red)]") : "border-[var(--border)] hover:bg-[var(--surface2)]"}`}>
          {micro.formato === "ordenar" && escolhida ? `${ordem.indexOf(o) + 1}. ` : ""}{o}</button>;
      })}
    </div>
    {acertou && <p className="mt-3 rounded-lg bg-[var(--green-bg)] p-3 text-sm">✓ Isso! {micro.explicacao}</p>}
    {!acertou && resp && micro.formato !== "ordenar" && <p className="mt-3 rounded-lg bg-[var(--red-bg)] p-3 text-sm">✗ Quase — tente outra opção. Dica: releia a ideia central acima.</p>}
    {errouOrdem && <p className="mt-3 rounded-lg bg-[var(--red-bg)] p-3 text-sm">✗ Ordem diferente da aula. <button className="font-bold underline" onClick={() => setOrdem([])}>Tentar de novo</button></p>}
  </div>;
}

function Subtopicos({ cap, estado, salvar }: { cap: Capitulo; estado: Estado; salvar: (e: Estado) => void }) {
  const subs = cap.subtopicos;
  const pos = Math.min(estado.posicao?.[`cap${cap.numero}`] ?? 0, subs.length - 1);
  const [idx, setIdx] = useState(pos);
  const [aprofundar, setAprofundar] = useState(false);
  useEffect(() => { setIdx(Math.min(estado.posicao?.[`cap${cap.numero}`] ?? 0, subs.length - 1)); setAprofundar(false); }, [cap.numero]);
  const sub = subs[idx];
  const feitos = subs.filter((s) => estado.subFeitos?.[s.id]).length;
  const ir = (n: number) => {
    const novo = Math.max(0, Math.min(subs.length - 1, n));
    setIdx(novo); setAprofundar(false);
    salvar({ ...estado, posicao: { ...(estado.posicao || {}), [`cap${cap.numero}`]: novo } });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  const acertar = () => salvar({ ...estado, subFeitos: { ...(estado.subFeitos || {}), [sub.id]: true } });
  return <div className="space-y-4">
    <div>
      <div className="flex items-center justify-between text-sm">
        <p className="font-semibold">Subtópico {idx + 1} de {subs.length}</p>
        <p className="text-[var(--dim)]">{feitos}/{subs.length} concluídos {feitos === subs.length ? "🎉 capítulo dominado!" : ""}</p>
      </div>
      <div className="mt-1 h-2.5 rounded-full bg-[var(--surface2)]">
        <div className="h-2.5 rounded-full bg-[var(--green)] transition-all" style={{ width: `${Math.round(100 * feitos / subs.length)}%` }} />
      </div>
      <div className="mt-2 flex flex-wrap gap-1">
        {subs.map((s, i) => <button key={s.id} title={`${s.licao} — ${s.titulo}`} onClick={() => ir(i)}
          className={`h-7 min-w-7 rounded-full border px-1 text-xs font-bold ${i === idx ? "bg-[var(--accent)] text-[var(--on-accent)] border-transparent" : estado.subFeitos?.[s.id] ? "bg-[var(--green-bg)] border-[var(--green)]" : "border-[var(--border)] bg-[var(--surface)]"}`}>
          {estado.subFeitos?.[s.id] ? "✓" : i + 1}</button>)}
      </div>
    </div>

    <article className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5">
      <p className="text-xs font-bold uppercase tracking-wide text-[var(--dim)]">{sub.licao}</p>
      <h3 className="mt-1 text-2xl font-extrabold">{sub.titulo} {estado.subFeitos?.[sub.id] && <span className="text-[var(--green)]">✓</span>}</h3>
      <p className="mt-3 text-lg leading-relaxed">{sub.ideia}</p>
      <p className="mt-3 inline-block rounded-full bg-[var(--amber-bg)] px-3 py-1 text-sm font-semibold">🎯 Conceito: {sub.conceito}</p>

      {sub.videos.map((v) => <div key={v.id} className="mt-4">
        <div className="aspect-video w-full overflow-hidden rounded-xl bg-black">
          <iframe className="h-full w-full" src={`https://www.youtube-nocookie.com/embed/${v.id}`} title={v.titulo}
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowFullScreen loading="lazy" /></div>
        <p className="mt-2 text-sm"><strong>▶ {v.titulo}</strong> <span className="text-[var(--dim)]">· {v.canal}{v.duracao_seg ? ` · ${dur(v.duracao_seg)}` : ""} · </span>
          <a className="underline" href={v.url} target="_blank" rel="noreferrer">abrir no YouTube</a></p>
        <p className="text-sm text-[var(--dim)]">Assista pensando em <strong>{sub.conceito}</strong> — logo abaixo você testa o que pegou.</p>
      </div>)}

      <div className="mt-4">
        <MicroInteracao key={sub.id} micro={sub.micro} feito={!!estado.subFeitos?.[sub.id]} aoAcertar={acertar} />
      </div>

      <button onClick={() => setAprofundar(!aprofundar)} className="mt-4 text-sm font-semibold text-[var(--accent)] underline">
        {aprofundar ? "▾ Ocultar aprofundamento" : "▸ Aprofundar: conteúdo completo deste subtópico"}</button>
      {aprofundar && <div className="prose-sm mt-3 space-y-2 [&_code]:font-mono [&_h2]:font-bold [&_pre]:overflow-x-auto [&_pre]:rounded-lg [&_pre]:bg-[var(--surface2)] [&_pre]:p-3"
        dangerouslySetInnerHTML={{ __html: sub.conteudo }} />}
    </article>

    <div className="flex justify-between">
      <button disabled={idx === 0} onClick={() => ir(idx - 1)} className="rounded-lg border border-[var(--border)] px-4 py-2 disabled:opacity-40">← Subtópico anterior</button>
      {idx < subs.length - 1
        ? <button onClick={() => ir(idx + 1)} className="rounded-lg bg-[var(--accent)] px-5 py-2 font-semibold text-[var(--on-accent)]">
            {estado.subFeitos?.[sub.id] ? "✓ Próximo subtópico →" : "Pular por agora →"}</button>
        : <p className="rounded-lg bg-[var(--green-bg)] px-4 py-2 font-semibold">Último subtópico — siga para o Mapa ↓</p>}
    </div>
  </div>;
}

function Quiz({ cap, aoAcertar }: { cap: Capitulo; aoAcertar: () => void }) {
  const perguntas = useMemo(() => cap.licoes.slice(0, 3).map((l, i) => {
    const certa = strip(l.conceitos[0] || l.titulo);
    const outras = CAPS.filter((c) => c.numero !== cap.numero).slice(i, i + 3)
      .map((c) => strip(c.licoes[0]?.conceitos[0] || c.titulo));
    const opcoes = [certa, ...outras].sort((a, b) => a.length - b.length);
    return { q: `Qual conceito é central em “${l.titulo}”?`, opcoes, certa };
  }), [cap]);
  const [resp, setResp] = useState<Record<number, string>>({});
  const acertos = perguntas.filter((p, i) => resp[i] === p.certa).length;
  useEffect(() => { if (perguntas.length && acertos === perguntas.length) aoAcertar(); }, [acertos]);
  return <div className="space-y-4">{perguntas.map((p, i) => (
    <div key={i} className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4">
      <p className="font-semibold">{p.q}</p>
      <div className="mt-2 flex flex-wrap gap-2">{p.opcoes.map((o) => (
        <button key={o} onClick={() => setResp({ ...resp, [i]: o })}
          className={`rounded-lg border px-3 py-1.5 text-sm ${resp[i] === o ? (o === p.certa ? "bg-[var(--green-bg)] border-[var(--green)]" : "bg-[var(--red-bg)] border-[var(--red)]") : "border-[var(--border)]"}`}>{o}</button>))}
      </div>
      {resp[i] && <p className="mt-2 text-sm">{resp[i] === p.certa ? "✓ Correto." : `✗ O conceito central é: ${p.certa}`}</p>}
    </div>))}
    <p className="text-sm text-[var(--dim)]">{acertos}/{perguntas.length} corretas</p></div>;
}

function Lab({ ex, codigo, setCodigo, feito, marcar }: { ex: Exercicio; codigo: string; setCodigo: (c: string) => void; feito: boolean; marcar: () => void }) {
  const [resultado, setResultado] = useState<string>("");
  const [verSolucao, setVerSolucao] = useState(false);
  const corrigir = () => {
    const chaves = Array.from(new Set((ex.solucao.match(/[A-Za-z_][A-Za-z0-9_]*/g) || [])
      .filter((w) => w.length > 2 && !["print"].includes(w)))).slice(0, 6);
    const faltam = chaves.filter((k) => !codigo.includes(k));
    if (!codigo.trim() || codigo.trim() === ex.inicial.trim()) setResultado("✗ Escreva sua solução antes de corrigir.");
    else if (faltam.length) setResultado(`✗ Ainda falta usar: ${faltam.join(", ")}. Compare com as instruções e tente de novo.`);
    else { setResultado("✓ Aprovado pelo corretor: sua solução usa os elementos-chave esperados. Rode também no seu Python para conferir a saída."); marcar(); }
  };
  return <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4">
    <p className="font-semibold">{ex.titulo} {ex.dificuldade && <span className="text-xs text-[var(--dim)]">· {ex.dificuldade}</span>} {feito && <span className="text-[var(--green)]">✓</span>}</p>
    <p className="mt-1 text-sm" dangerouslySetInnerHTML={{ __html: ex.descricao }} />
    <p className="mt-1 text-sm text-[var(--dim)]" dangerouslySetInnerHTML={{ __html: ex.instrucoes }} />
    <textarea value={codigo} onChange={(e) => setCodigo(e.target.value)} rows={7} spellCheck={false}
      className="mt-3 w-full rounded-lg border border-[var(--border)] bg-[var(--surface2)] p-3 font-mono text-sm" />
    <div className="mt-2 flex flex-wrap gap-2">
      <button onClick={corrigir} className="rounded-lg bg-[var(--accent)] px-4 py-1.5 text-sm font-semibold text-[var(--on-accent)]">Corrigir</button>
      <button onClick={() => setVerSolucao(!verSolucao)} className="rounded-lg border border-[var(--border)] px-4 py-1.5 text-sm">{verSolucao ? "Ocultar solução" : "Ver solução de referência"}</button>
    </div>
    {resultado && <p className="mt-2 text-sm">{resultado}</p>}
    {verSolucao && <pre className="mt-2 overflow-x-auto rounded-lg bg-[var(--surface2)] p-3 font-mono text-sm">{ex.solucao}</pre>}
  </div>;
}

export function App() {
  const [estado, setEstado] = useState<Estado>({ feitos: {}, codigos: {}, capitulo: 1, subFeitos: {}, posicao: {} });
  const [navOpen, setNavOpen] = useState(() => {
    try { const s = window.localStorage.getItem("curso-python-nav-aberta"); return s === null ? window.innerWidth > 768 : s === "1"; } catch { return true; }
  });
  const [estacao, setEstacao] = useState(1);
  const [cursoAberto, setCursoAberto] = useState<string | null>(null);
  useEffect(() => { api.getProgress({}).then((r) => { if (r.stateJson) try { setEstado({ subFeitos: {}, posicao: {}, ...JSON.parse(r.stateJson) }); } catch { /* ignora */ } }); }, []);
  const salvar = (e: Estado) => { setEstado(e); api.saveProgress({ stateJson: JSON.stringify(e) }).catch(() => {}); };
  const cap = CAPS.find((c) => c.numero === estado.capitulo) || CAPS[0];
  const chave = (s: number) => `cap${cap.numero}-est${s}`;
  const pctCap = (c: Capitulo) => {
    const subs = c.subtopicos.length ? c.subtopicos.filter((s) => estado.subFeitos?.[s.id]).length / c.subtopicos.length : 0;
    const resto = [4, 5, 6].filter((s) => estado.feitos[`cap${c.numero}-est${s}`]).length / 3;
    return Math.round(100 * (0.7 * subs + 0.3 * resto));
  };
  const totalAulas = CAPS.reduce((a, c) => a + c.licoes.length, 0);
  const totalVideos = CAPS.reduce((a, c) => a + c.videos.length, 0);
  const totalSubs = CAPS.reduce((a, c) => a + c.subtopicos.length, 0);
  const exercicios = cap.licoes.flatMap((l) => l.exercicios);
  const irCap = (n: number) => { salvar({ ...estado, capitulo: n }); setEstacao(1); const alvo = CAPS.find((c) => c.numero === n); if (alvo) setCursoAberto(alvo.trilha); if (window.innerWidth <= 768) setNavOpen(false); window.scrollTo(0, 0); };
  const concluir = () => salvar({ ...estado, feitos: { ...estado.feitos, [chave(estacao)]: true } });
  // Acordeão: um curso aberto por vez; por padrão, o do capítulo atual.
  const aberto = cursoAberto ?? cap.trilha;
  const pctCurso = (trilha: string) => { const cs = CAPS.filter((c) => c.trilha === trilha); return Math.round(cs.reduce((a, c) => a + pctCap(c), 0) / cs.length); };

  return <div className="min-h-screen bg-[var(--bg)] text-[var(--text)]">
    <div className="mx-auto flex max-w-[1500px]">
      <aside className={`${navOpen ? "w-72" : "w-14"} sticky top-0 h-screen shrink-0 overflow-y-auto border-r border-[var(--border)] bg-[var(--surface)] p-2 transition-all max-md:fixed max-md:z-20 ${navOpen ? "" : "max-md:hidden"}`}>
        <button aria-expanded={navOpen} aria-label={navOpen ? "Recolher coluna de capítulos" : "Expandir coluna de capítulos"}
          onClick={() => { const v = !navOpen; setNavOpen(v); try { window.localStorage.setItem("curso-python-nav-aberta", v ? "1" : "0"); } catch { /* ignora */ } }}
          className="mb-2 w-full rounded-lg border border-[var(--border)] px-2 py-1.5 text-sm font-semibold">{navOpen ? "« Capítulos" : "☰"}</button>
        {CURSOS.map((curso) => { const capsCurso = CAPS.filter((c) => c.trilha === curso); const expandido = aberto === curso; return <div key={curso}>
          {navOpen
            ? <button aria-expanded={expandido} onClick={() => setCursoAberto(expandido ? "" : curso)}
                className="mt-3 flex w-full items-center justify-between rounded-lg px-2 py-2 text-left hover:bg-[var(--surface2)]">
                <span className="text-xs font-bold uppercase tracking-wide">{expandido ? "▾" : "▸"} {curso}</span>
                <span className="text-xs text-[var(--dim)]">{pctCurso(curso)}%</span></button>
            : <button aria-expanded={expandido} title={curso} onClick={() => { setCursoAberto(curso); setNavOpen(true); try { window.localStorage.setItem("curso-python-nav-aberta", "1"); } catch { /* ignora */ } }}
                className={`mt-2 w-full rounded-lg px-1 py-2 text-center text-xs font-bold ${expandido ? "bg-[var(--accent)] text-[var(--on-accent)]" : "hover:bg-[var(--surface2)]"}`}>{SIGLA[curso] || curso.slice(0, 3)}</button>}
          {navOpen && expandido && capsCurso.map((c) => (
            <button key={c.numero} onClick={() => irCap(c.numero)} title={c.titulo}
              className={`mt-1 w-full rounded-lg px-2 py-2 text-left text-sm ${c.numero === cap.numero ? "bg-[var(--accent)] text-[var(--on-accent)]" : "hover:bg-[var(--surface2)]"}`}>
              <span className="font-semibold">{numExibido(c)}. {c.titulo}</span>
              <span className="mt-1 block h-1.5 rounded bg-[var(--surface2)]"><span className="block h-1.5 rounded bg-[var(--green)]" style={{ width: `${pctCap(c)}%` }} /></span>
              <span className="text-xs opacity-80">{pctCap(c)}% · {c.subtopicos.length} subtópicos · {c.videos.length} vídeos</span>
            </button>))}
        </div>; })}
      </aside>
      <main className="min-w-0 flex-1 px-4 py-6 md:px-10">
        <button onClick={() => setNavOpen(true)} className="mb-3 rounded-lg border border-[var(--border)] px-3 py-1.5 text-sm font-semibold md:hidden">☰ CAPÍTULOS</button>
        <p className="text-xs font-bold uppercase tracking-wide text-[var(--dim)]">{cap.trilha} · Capítulo {numExibido(cap)} de {cap.total_curso ?? CAPS.length} · {totalAulas} aulas · {totalSubs} subtópicos · {totalVideos} vídeos no curso</p>
        <h1 className="mt-1 font-display text-3xl font-extrabold">{cap.titulo}</h1>
        <div className="mt-4 flex flex-wrap gap-1.5">{ESTACOES.map((e, s) => (
          <button key={e} onClick={() => setEstacao(s)}
            className={`rounded-full border px-3 py-1.5 text-sm ${s === estacao ? "bg-[var(--accent)] text-[var(--on-accent)] border-transparent" : "border-[var(--border)] bg-[var(--surface)]"}`}>
            {estado.feitos[chave(s)] ? "✓ " : `${s + 1}. `}{e}</button>))}</div>

        <section className="mt-6 space-y-4">
          {estacao === 0 && <><h2 className="text-xl font-bold">🌡️ Aquecimento: 30 segundos</h2>
            <p>Sem olhar o conteúdo: o que você já sabe sobre <strong>{cap.titulo.toLowerCase()}</strong>? Ao final deste capítulo, você vai conseguir:</p>
            <ul className="list-disc space-y-1 pl-6">{cap.licoes.flatMap((l) => l.objetivos.slice(0, 1)).map((o, i) => <li key={i} dangerouslySetInnerHTML={{ __html: o }} />)}</ul>
            <button onClick={() => { concluir(); setEstacao(1); }} className="rounded-lg bg-[var(--accent)] px-5 py-2 font-semibold text-[var(--on-accent)]">Começar os subtópicos →</button></>}

          {estacao === 1 && <Subtopicos cap={cap} estado={estado} salvar={salvar} />}

          {estacao === 2 && <><h2 className="text-xl font-bold">🗺️ Mapa do capítulo</h2>
            <div className="flex flex-wrap items-stretch gap-2">{cap.licoes.map((l, i) => (
              <div key={l.id} className="flex items-center gap-2">
                <div className="max-w-56 rounded-xl border border-[var(--accent)] bg-[var(--surface)] p-3">
                  <p className="text-xs font-bold text-[var(--dim)]">AULA {i + 1}</p><p className="font-semibold">{l.titulo}</p>
                  <p className="mt-1 text-xs text-[var(--dim)]">{l.conceitos.slice(0, 3).map(strip).join(" · ")}</p></div>
                {i < cap.licoes.length - 1 && <span className="text-xl text-[var(--accent)]">→</span>}</div>))}
            </div><p className="text-sm text-[var(--dim)]">Como as aulas se conectam: cada caixa alimenta a próxima.</p></>}

          {estacao === 3 && <><h2 className="text-xl font-bold">🎬 Cenário aplicado</h2>
            <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-5">
              <p>Você precisa entregar uma tarefa real usando <strong>{cap.titulo.toLowerCase()}</strong>. Antes de codar, planeje em 3 linhas:</p>
              <ol className="mt-2 list-decimal space-y-1 pl-6">
                <li>Quais conceitos entram? ({cap.licoes.flatMap((l) => l.conceitos.slice(0, 1).map(strip)).join(", ")})</li>
                <li>Qual é a entrada, a saída esperada e um caso de borda?</li>
                <li>Como você prova que funciona?</li></ol></div></>}

          {estacao === 4 && <><h2 className="text-xl font-bold">🧪 Laboratório corrigido ({exercicios.length} exercícios)</h2>
            {exercicios.map((ex) => <Lab key={ex.id} ex={ex}
              codigo={estado.codigos[ex.id] ?? ex.inicial}
              setCodigo={(c) => salvar({ ...estado, codigos: { ...estado.codigos, [ex.id]: c } })}
              feito={!!estado.feitos[`ex-${ex.id}`]}
              marcar={() => salvar({ ...estado, feitos: { ...estado.feitos, [`ex-${ex.id}`]: true, [chave(4)]: true } })} />)}</>}

          {estacao === 5 && <><h2 className="text-xl font-bold">🏁 Quiz de saída</h2><Quiz cap={cap} aoAcertar={concluir} /></>}

          {estacao === 6 && <><h2 className="text-xl font-bold">✅ Checklist leve</h2>
            <ul className="space-y-2">{cap.licoes.map((l) => <li key={l.id} className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
              ☐ Explico <strong>{l.titulo}</strong> com minhas palavras.</li>)}
              <li className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">☐ Revisão espaçada: amanhã, em 7 dias e em 30 dias.</li></ul>
            {cap.numero < CAPS.length
              ? <button onClick={() => { concluir(); irCap(cap.numero + 1); }} className="rounded-lg bg-[var(--accent)] px-5 py-2 font-semibold text-[var(--on-accent)]">Concluir capítulo e ir ao próximo →</button>
              : <p className="rounded-xl bg-[var(--green-bg)] p-4 font-bold">🎉 Último capítulo: curso completo — {CAPS.length} capítulos, {totalSubs} subtópicos, {totalVideos} vídeos.</p>}</>}
        </section>

        <div className="mt-8 flex justify-between">
          <button disabled={estacao === 0} onClick={() => setEstacao(estacao - 1)} className="rounded-lg border border-[var(--border)] px-4 py-2 disabled:opacity-40">← Estação anterior</button>
          <button onClick={() => { concluir(); if (estacao < ESTACOES.length - 1) setEstacao(estacao + 1); }} className="rounded-lg bg-[var(--accent)] px-4 py-2 font-semibold text-[var(--on-accent)]">
            {estado.feitos[chave(estacao)] ? "✓ Concluída" : "Marcar concluída"} {estacao < ESTACOES.length - 1 ? "e avançar →" : ""}</button>
        </div>
      </main>
    </div>
  </div>;
}
