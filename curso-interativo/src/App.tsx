import { useEffect, useMemo, useState } from "react";
import dados from "./dados.json";
import { api } from "./api";

// Mesmo molde do curso de arquitetura de IA: coluna vertical colapsável de
// capítulos à esquerda, 8 estações por capítulo, bloco próprio por vídeo com
// conteúdo abaixo, laboratório corrigido e progresso no navegador.
type Video = { titulo: string; canal: string; duracao_seg?: number; url: string; id: string; idioma_status?: string };
type Exercicio = { id: string; titulo: string; descricao: string; instrucoes: string; inicial: string; solucao: string; teste: string; dificuldade: string };
type Licao = { id: string; titulo: string; descricao: string; objetivos: string[]; conceitos: string[]; conteudo: string; exemplos: { title: string; code: string; explanation: string }[]; resumo: string; minutos: number; exercicios: Exercicio[] };
type Capitulo = { numero: number; trilha: string; titulo: string; licoes: Licao[]; videos: Video[] };
const CAPS = (dados as { capitulos: Capitulo[] }).capitulos;
const ESTACOES = ["Recuperação", "Conceito", "Vídeos", "Diagrama", "Cenário", "Laboratório", "Quiz de saída", "Checklist"];
const strip = (s: string) => s.replace(/<[^>]+>/g, "");
const dur = (s?: number) => (s ? `${Math.floor(s / 60)} min` : "");
type Estado = { feitos: Record<string, boolean>; codigos: Record<string, string>; capitulo: number };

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
    // Corretor local: exige os identificadores/comandos-chave da solução de
    // referência e rejeita código vazio/igual ao inicial.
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
  const [estado, setEstado] = useState<Estado>({ feitos: {}, codigos: {}, capitulo: 1 });
  const [navOpen, setNavOpen] = useState(() => {
    try { const s = window.localStorage.getItem("curso-python-nav-aberta"); return s === null ? window.innerWidth > 768 : s === "1"; } catch { return true; }
  });
  const [estacao, setEstacao] = useState(0);
  useEffect(() => { api.getProgress({}).then((r) => { if (r.stateJson) try { setEstado(JSON.parse(r.stateJson)); } catch { /* ignora */ } }); }, []);
  const salvar = (e: Estado) => { setEstado(e); api.saveProgress({ stateJson: JSON.stringify(e) }).catch(() => {}); };
  const cap = CAPS.find((c) => c.numero === estado.capitulo) || CAPS[0];
  const chave = (s: number) => `cap${cap.numero}-est${s}`;
  const pctCap = (c: Capitulo) => Math.round(100 * ESTACOES.filter((_, s) => estado.feitos[`cap${c.numero}-est${s}`]).length / ESTACOES.length);
  const totalAulas = CAPS.reduce((a, c) => a + c.licoes.length, 0);
  const totalVideos = CAPS.reduce((a, c) => a + c.videos.length, 0);
  const exercicios = cap.licoes.flatMap((l) => l.exercicios);
  const irCap = (n: number) => { salvar({ ...estado, capitulo: n }); setEstacao(0); if (window.innerWidth <= 768) setNavOpen(false); window.scrollTo(0, 0); };
  const concluir = () => salvar({ ...estado, feitos: { ...estado.feitos, [chave(estacao)]: true } });
  let trilhaAtual = "";

  return <div className="min-h-screen bg-[var(--bg)] text-[var(--text)]">
    <div className="mx-auto flex max-w-[1500px]">
      <aside className={`${navOpen ? "w-72" : "w-14"} sticky top-0 h-screen shrink-0 overflow-y-auto border-r border-[var(--border)] bg-[var(--surface)] p-2 transition-all max-md:fixed max-md:z-20 ${navOpen ? "" : "max-md:hidden"}`}>
        <button aria-expanded={navOpen} aria-label={navOpen ? "Recolher coluna de capítulos" : "Expandir coluna de capítulos"}
          onClick={() => { const v = !navOpen; setNavOpen(v); try { window.localStorage.setItem("curso-python-nav-aberta", v ? "1" : "0"); } catch { /* ignora */ } }}
          className="mb-2 w-full rounded-lg border border-[var(--border)] px-2 py-1.5 text-sm font-semibold">{navOpen ? "« Capítulos" : "☰"}</button>
        {CAPS.map((c) => { const nova = c.trilha !== trilhaAtual; trilhaAtual = c.trilha; return <div key={c.numero}>
          {navOpen && nova && <p className="mt-3 px-2 text-xs font-bold uppercase tracking-wide text-[var(--dim)]">{c.trilha}</p>}
          <button onClick={() => irCap(c.numero)} title={c.titulo}
            className={`mt-1 w-full rounded-lg px-2 py-2 text-left text-sm ${c.numero === cap.numero ? "bg-[var(--accent)] text-[var(--on-accent)]" : "hover:bg-[var(--surface2)]"}`}>
            {navOpen ? <><span className="font-semibold">{c.numero}. {c.titulo}</span>
              <span className="mt-1 block h-1.5 rounded bg-[var(--surface2)]"><span className="block h-1.5 rounded bg-[var(--green)]" style={{ width: `${pctCap(c)}%` }} /></span>
              <span className="text-xs opacity-80">{pctCap(c)}% · {c.licoes.length} aulas · {c.videos.length} vídeos</span></>
              : <span className="block text-center font-bold">{pctCap(c) === 100 ? "✓" : c.numero}</span>}
          </button></div>; })}
      </aside>
      <main className="min-w-0 flex-1 px-4 py-6 md:px-10">
        <button onClick={() => setNavOpen(true)} className="mb-3 rounded-lg border border-[var(--border)] px-3 py-1.5 text-sm font-semibold md:hidden">☰ CAPÍTULOS</button>
        <p className="text-xs font-bold uppercase tracking-wide text-[var(--dim)]">{cap.trilha} · Capítulo {cap.numero} de {CAPS.length} · {totalAulas} aulas · {totalVideos} vídeos no curso</p>
        <h1 className="mt-1 font-display text-3xl font-extrabold">{cap.titulo}</h1>
        <div className="mt-4 flex flex-wrap gap-1.5">{ESTACOES.map((e, s) => (
          <button key={e} onClick={() => setEstacao(s)}
            className={`rounded-full border px-3 py-1.5 text-sm ${s === estacao ? "bg-[var(--accent)] text-[var(--on-accent)] border-transparent" : "border-[var(--border)] bg-[var(--surface)]"}`}>
            {estado.feitos[chave(s)] ? "✓ " : `${s + 1}. `}{e}</button>))}</div>

        <section className="mt-6 space-y-4">
          {estacao === 0 && <><h2 className="text-xl font-bold">Recuperação: antes de começar</h2>
            <p>Sem olhar o conteúdo, responda mentalmente: o que você já sabe sobre <strong>{cap.titulo.toLowerCase()}</strong>? Depois confira os objetivos deste capítulo:</p>
            <ul className="list-disc space-y-1 pl-6">{cap.licoes.flatMap((l) => l.objetivos.slice(0, 2)).map((o, i) => <li key={i} dangerouslySetInnerHTML={{ __html: o }} />)}</ul></>}

          {estacao === 1 && <><h2 className="text-xl font-bold">Conceito: as aulas deste capítulo</h2>
            {cap.licoes.map((l) => <article key={l.id} className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-5">
              <h3 className="text-lg font-bold">{l.titulo}</h3>
              <p className="text-sm text-[var(--dim)]">{l.descricao} · ~{l.minutos} min</p>
              <div className="prose-sm mt-3 space-y-2 [&_code]:font-mono [&_h2]:font-bold [&_pre]:overflow-x-auto [&_pre]:rounded-lg [&_pre]:bg-[var(--surface2)] [&_pre]:p-3"
                dangerouslySetInnerHTML={{ __html: l.conteudo }} />
              {l.exemplos.map((ex, i) => <div key={i} className="mt-3"><p className="font-semibold">{ex.title}</p>
                <pre className="overflow-x-auto rounded-lg bg-[var(--surface2)] p-3 font-mono text-sm">{ex.code}</pre>
                <p className="text-sm text-[var(--dim)]">{ex.explanation}</p></div>)}
              <p className="mt-3 rounded-lg bg-[var(--amber-bg)] p-3 text-sm" dangerouslySetInnerHTML={{ __html: `<strong>Resumo:</strong> ${l.resumo}` }} />
            </article>)}</>}

          {estacao === 2 && <><h2 className="text-xl font-bold">Vídeos de referência</h2>
            {cap.videos.length === 0 && <p>Nenhum vídeo curado para este capítulo ainda — use as aulas da estação Conceito e o laboratório.</p>}
            {cap.videos.map((v) => <article key={v.id} className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4">
              <div className="aspect-video w-full overflow-hidden rounded-lg bg-black">
                <iframe className="h-full w-full" src={`https://www.youtube-nocookie.com/embed/${v.id}`} title={v.titulo}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowFullScreen loading="lazy" /></div>
              <h3 className="mt-3 font-bold">{v.titulo}</h3>
              <p className="text-sm text-[var(--dim)]">{v.canal}{v.duracao_seg ? ` · ${dur(v.duracao_seg)}` : ""}{v.idioma_status ? ` · ${v.idioma_status}` : ""} · <a className="underline" href={v.url} target="_blank" rel="noreferrer">abrir no YouTube</a></p>
              <p className="mt-2 text-sm"><strong>Conecte com o capítulo:</strong> ao assistir, anote como o vídeo trata {cap.licoes.map((l) => strip(l.conceitos[0] || l.titulo)).slice(0, 3).join(", ")} e compare com as aulas da estação Conceito. Depois faça o laboratório sem olhar a solução.</p>
            </article>)}</>}

          {estacao === 3 && <><h2 className="text-xl font-bold">Diagrama do capítulo</h2>
            <div className="flex flex-wrap items-stretch gap-2">{cap.licoes.map((l, i) => (
              <div key={l.id} className="flex items-center gap-2">
                <div className="max-w-56 rounded-xl border border-[var(--accent)] bg-[var(--surface)] p-3">
                  <p className="text-xs font-bold text-[var(--dim)]">AULA {i + 1}</p><p className="font-semibold">{l.titulo}</p>
                  <p className="mt-1 text-xs text-[var(--dim)]">{l.conceitos.slice(0, 3).map(strip).join(" · ")}</p></div>
                {i < cap.licoes.length - 1 && <span className="text-xl text-[var(--accent)]">→</span>}</div>))}
            </div><p className="text-sm text-[var(--dim)]">Fluxo das aulas originais reorganizadas neste capítulo: cada caixa alimenta a próxima.</p></>}

          {estacao === 4 && <><h2 className="text-xl font-bold">Cenário aplicado</h2>
            <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-5">
              <p>Você precisa entregar uma tarefa real usando <strong>{cap.titulo.toLowerCase()}</strong>. Antes de codar, planeje:</p>
              <ol className="mt-2 list-decimal space-y-1 pl-6">
                <li>Quais conceitos entram? ({cap.licoes.flatMap((l) => l.conceitos.slice(0, 1).map(strip)).join(", ")})</li>
                <li>Qual é a entrada, a saída esperada e um caso de borda?</li>
                <li>Como você prova que funciona? (teste, exemplo executado, saída conferida)</li></ol>
              <p className="mt-2 text-sm text-[var(--dim)]">Escreva esse plano em 3 linhas no seu caderno/editor e só então avance ao laboratório.</p></div></>}

          {estacao === 5 && <><h2 className="text-xl font-bold">Laboratório corrigido ({exercicios.length} exercícios originais)</h2>
            {exercicios.length === 0 && <p>Sem exercícios cadastrados neste capítulo; refaça os exemplos da estação Conceito alterando os valores.</p>}
            {exercicios.map((ex) => <Lab key={ex.id} ex={ex}
              codigo={estado.codigos[ex.id] ?? ex.inicial}
              setCodigo={(c) => salvar({ ...estado, codigos: { ...estado.codigos, [ex.id]: c } })}
              feito={!!estado.feitos[`ex-${ex.id}`]}
              marcar={() => salvar({ ...estado, feitos: { ...estado.feitos, [`ex-${ex.id}`]: true, [chave(5)]: true } })} />)}</>}

          {estacao === 6 && <><h2 className="text-xl font-bold">Quiz de saída</h2><Quiz cap={cap} aoAcertar={concluir} /></>}

          {estacao === 7 && <><h2 className="text-xl font-bold">Checklist de revisão</h2>
            <ul className="space-y-2">{cap.licoes.map((l) => <li key={l.id} className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
              ☐ Consigo explicar <strong>{l.titulo}</strong> e usar {l.conceitos.slice(0, 3).map(strip).join(", ")} sem consultar.</li>)}
              <li className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">☐ Fiz o laboratório e o quiz deste capítulo.</li>
              <li className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">☐ Revisão espaçada agendada: amanhã, em 7 dias e em 30 dias.</li></ul>
            {cap.numero < CAPS.length
              ? <button onClick={() => { concluir(); irCap(cap.numero + 1); }} className="rounded-lg bg-[var(--accent)] px-5 py-2 font-semibold text-[var(--on-accent)]">Concluir capítulo e ir ao próximo →</button>
              : <p className="rounded-xl bg-[var(--green-bg)] p-4 font-bold">🎉 Último capítulo: curso completo — {CAPS.length} capítulos, {totalAulas} aulas, {totalVideos} vídeos.</p>}</>}
        </section>

        <div className="mt-8 flex justify-between">
          <button disabled={estacao === 0} onClick={() => setEstacao(estacao - 1)} className="rounded-lg border border-[var(--border)] px-4 py-2 disabled:opacity-40">← Estação anterior</button>
          <button onClick={() => { concluir(); if (estacao < 7) setEstacao(estacao + 1); }} className="rounded-lg bg-[var(--accent)] px-4 py-2 font-semibold text-[var(--on-accent)]">
            {estado.feitos[chave(estacao)] ? "✓ Concluída" : "Marcar concluída"} {estacao < 7 ? "e avançar →" : ""}</button>
        </div>
      </main>
    </div>
  </div>;
}
