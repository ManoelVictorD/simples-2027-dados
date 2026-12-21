// console-check.mjs — A39: console do navegador totalmente silencioso.
// Auditoria quíntupla 14/12/2026: este repo só tinha grep textual de
// "console." no CI — sem leitura real. Abre o dashboard (docs/, servido
// localmente) no Chrome/Chromium headless via CDP (sem dependências:
// WebSocket nativo do Node 24), captura TODAS as mensagens do console
// (console API, exceções não tratadas e entradas do Log do navegador —
// erros de rede/CSP incluídos) no carregamento + interação básica
// (salário mínimo, ano, filtro do calendário, valores do acerto) e
// FALHA (exit 1) se houver qualquer mensagem ou se os KPIs não
// preencherem. Exit 0 só com 0 mensagens e página montada.
// Uso: node scripts/console-check.mjs [url]
// Binário: CHROME_PATH ou google-chrome/chromium do ambiente.
import { spawn, execSync } from "node:child_process";

const url = process.argv[2] || "http://127.0.0.1:4173/";
const settleMs = 5000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    try {
      const p = execSync(`command -v ${name}`, { encoding: "utf8" }).trim();
      if (p) return p;
    } catch { /* próximo */ }
  }
  throw new Error("nenhum Chrome/Chromium encontrado (defina CHROME_PATH)");
}

const port = 9333;
const proc = spawn(findChrome(), [
  "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--no-first-run",
  `--remote-debugging-port=${port}`, "about:blank",
], { stdio: "ignore" });

try {
  let wsUrl = null;
  for (let i = 0; i < 150 && !wsUrl; i += 1) {
    try {
      // Justificativa do nosemgrep na linha seguinte: endpoint CDP do Chrome headless lançado por este script, só em loopback (127.0.0.1), sem tráfego de rede; TLS não se aplica ao CDP local.
      const res = await fetch(`http://127.0.0.1:${port}/json/list`); // nosemgrep: typescript.react.security.react-insecure-request.react-insecure-request
      const j = await res.json();
      wsUrl = j[0]?.webSocketDebuggerUrl || null;
    } catch { /* aguardando o navegador subir */ }
    if (!wsUrl) await sleep(200);
  }
  if (!wsUrl) throw new Error("CDP não respondeu");

  const msgs = [];
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === "Runtime.consoleAPICalled") {
      msgs.push(`console.${m.params.type}: ${(m.params.args || []).map((a) => a.value ?? a.description ?? "").join(" ")}`);
    }
    if (m.method === "Runtime.exceptionThrown") {
      msgs.push(`exception: ${m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || ""}`);
    }
    if (m.method === "Log.entryAdded") {
      msgs.push(`log.${m.params.entry.level}: ${m.params.entry.text}`);
    }
  };
  const send = (method, params = {}) =>
    new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });

  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  await send("Page.navigate", { url });
  await sleep(settleMs);
  // Interação básica nos controles reais (A39 cobre interação, não só load).
  await send("Runtime.evaluate", {
    expression: `(() => {
      const set = (id, v, ev) => { const el = document.getElementById(id);
        if (el) { el.value = v; el.dispatchEvent(new Event(ev, { bubbles: true })); } };
      set("salario-minimo", "1700", "input");
      set("recebido", "60000", "input");
      set("a-receber", "130000", "input");
      const ano = document.getElementById("ano-das");
      if (ano && ano.options.length > 1) { ano.selectedIndex = 1;
        ano.dispatchEvent(new Event("change", { bubbles: true })); }
      const filtro = document.getElementById("filtro-tipo");
      if (filtro && filtro.options.length > 1) { filtro.selectedIndex = 1;
        filtro.dispatchEvent(new Event("change", { bubbles: true })); }
      return "interagiu";
    })()`,
    returnByValue: true,
  });
  await sleep(1500);
  const probe = await send("Runtime.evaluate", {
    expression: `location.href + " | " + document.readyState + " | " + document.title +
      " | kpi=" + (document.getElementById("kpi-das2026")?.textContent || "") +
      " | linhas=" + document.querySelectorAll("#tabela-das tbody tr").length`,
    returnByValue: true,
  });
  const state = probe.result?.result?.value || "";
  // Sem injecao de log (CodeQL js/log-injection #3, onda H3 19/12/2026):
  // valor vindo da pagina tem CR/LF APAGADOS (replace /\n|\r/g por vazio,
  // forma canonica reconhecida) como ultima operacao antes do log, alem
  // de U+2028/U+2029; nenhuma quebra forja linha nova no log do CI.
  console.log(
    `console-check: ${String(state).slice(0, 300).replace(/[\u2028\u2029]/g, "").replace(/\n|\r/g, "")}`,
  );
  console.log(`console-check: ${msgs.length} mensagem(ns) no console`);
  for (const m of msgs) {
    console.log(`  ${String(m).slice(0, 300).replace(/[\u2028\u2029]/g, "").replace(/\n|\r/g, "")}`);
  }
  ws.close();
  const montou = state.startsWith(url) && !state.includes("kpi=—") && !state.endsWith("linhas=0");
  if (!montou || msgs.length > 0) process.exit(1);
} finally {
  proc.kill();
}
