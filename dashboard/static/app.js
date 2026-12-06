/* AE-bench — run tracker front end. No build step, no dependencies. */
"use strict";

const app = document.getElementById("app");
const state = {
  runs: [],
  runsError: null,
  runsAt: 0,
  summary: null,          // {rows, stage_names, sync}
  tasks: null,            // /api/tasks
  runCache: new Map(),
  traceCache: new Map(),
  fileCache: new Map(),
  ov: { task: "all", mode: "all", agg: "mean", focus: null },
  cardDefs: new Map(),
  cardTab: {},
  cardTable: {},
  timers: [],
  ro: null,
};

/* ============================================================ helpers */

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const pad = (n) => String(n).padStart(2, "0");
const trunc = (s, n) => (s && s.length > n ? s.slice(0, n - 1) + "…" : s || "");

function fmtStamp(t) {
  if (!t) return "—";
  const d = new Date(t);
  return `${MONTHS[d.getMonth()]} ${d.getDate()}, ${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}
function fmtShort(t) {
  if (!t) return "—";
  const d = new Date(t);
  return `${pad(d.getMonth() + 1)}/${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}
function fmtDuration(a, b) {
  if (!a) return "—";
  const ms = (b ? new Date(b) : new Date()) - new Date(a);
  if (ms < 0) return "—";
  const m = Math.round(ms / 60000);
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${pad(m % 60)} min`;
}
const pct = (x, d = 1) => (x == null ? "—" : `${(x * 100).toFixed(d).replace(/\.0$/, "")}%`);
const num1 = (x) => (x == null ? "—" : (x * 100).toFixed(1).replace(/\.0$/, ""));
const score100 = (x) => (x == null ? "—" : `${Number(x).toFixed(1).replace(/\.0$/, "")}%`);
const money = (x) => (x == null ? "—" : x >= 100 ? `$${Math.round(x)}` : x >= 10 ? `$${x.toFixed(1)}` : `$${x.toFixed(2)}`);
const secs = (x) => (x == null ? "—" : x >= 90 ? `${(x / 60).toFixed(1)} min` : `${Math.round(x)} s`);
const kTok = (n) => (n == null ? "—" : n >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : n >= 1e3 ? `${Math.round(n / 1e3)}K` : String(n));
const shortModel = (m) => (m ? m.replace(/^[^/]+\//, "") : "oracle");
/* Keep MAKERS, makerOf and prettyModel in step with server.py's copies. */
const MAKERS = [
  ["Anthropic", ["anthropic"], /claude/],
  ["OpenAI", ["openai"], /^(gpt|o\d|codex)/],
  ["Google", ["google", "gemini", "vertex"], /gemini|gemma/],
  ["Kimi", ["moonshotai", "moonshot", "kimi"], /kimi|moonshot/],
  ["DeepSeek", ["deepseek", "deepseek-ai"], /deepseek/],
  ["Alibaba", ["alibaba", "qwen", "dashscope"], /qwen|qwq/],
  ["Meta", ["meta", "meta-llama"], /llama/],
  ["Mistral", ["mistral", "mistralai"], /mistral|mixtral|codestral|magistral|devstral|ministral/],
  ["Z.ai", ["zai", "z-ai", "zhipu", "zhipuai", "thudm"], /glm/],
  ["MiniMax", ["minimax", "minimaxai"], /minimax/],
  ["xAI", ["xai", "x-ai"], /grok/],
  ["NVIDIA", ["nvidia"], /nemotron/],
  ["Tencent", ["tencent"], /hunyuan|^hy\d/],
];
function makerOf(model) {
  if (!model) return "Oracle";
  const parts = model.toLowerCase().split("/");
  const head = parts.length > 1 ? parts[0] : "", name = parts[parts.length - 1];
  return (MAKERS.find(([, heads]) => heads.includes(head)) || MAKERS.find(([, , re]) => re.test(name)) || ["Other"])[0];
}
const NAME_WORDS = { deepseek: "DeepSeek", minimax: "MiniMax", glm: "GLM", gpt: "GPT", qwq: "QwQ", oss: "OSS", vl: "VL", it: "IT" };
function prettyModel(m) {
  if (!m) return "Oracle";
  const id = m.split("/").pop();
  const c = /^claude-([a-z]+)-(\d+)-(\d+)(.*)$/.exec(id);
  if (c) return `${c[1][0].toUpperCase()}${c[1].slice(1)} ${c[2]}.${c[3]}${c[4]}`;
  const g = /^gpt-([\d.]+)(?:-(.+))?$/i.exec(id);   // gpt-6.2-astra → "GPT-6.2 Astra"
  if (g) return `GPT-${g[1]}${g[2] ? " " + g[2].split("-").map(nameWord).join(" ") : ""}`;
  if (/^gpt-/i.test(id)) { const [v, ...rest] = id.split("-").slice(1); return "GPT-" + [nameWord(v), ...rest.map(nameWord)].join(" "); }
  if (/^glm-/i.test(id)) return "GLM-" + id.slice(4).split("-").map(nameWord).join(" ");
  return id.split("-").map(nameWord).join(" ");
}
function nameWord(t) {
  const w = t.toLowerCase();
  if (NAME_WORDS[w]) return NAME_WORDS[w];
  if (/^[a-z]\d+(\.\d+)*[a-z]?$/.test(w) || /^\d+(\.\d+)?[bmk]$/.test(w)) return w.toUpperCase();   // k2, v3.2, m2, r1, a22b, 235b
  return w[0] ? w[0].toUpperCase() + w.slice(1) : w;
}
const shortAgent = (a) => (a ? a.replace(/-v\d+(\.\d+)*$/, "") : "—");
const statusWord = (s) => ({ IN_PROGRESS: "In progress", FINISHED: "Finished", ERROR: "Error", STOPPED: "Stopped", STOPPING: "Stopping" }[s] || s || "—");
const median = (a) => { const s = [...a].sort((x, y) => x - y); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const stageLabel = (n) => n.replace(/^stage_/, "Stage ");
const stageShort = (n) => n.replace(/^stage_/, "S");

/* deal-<n>-<company> → "Task k" (deal 0 is the sample); company names stay out of the UI.
   Deals 1-2 were scrapped and are hidden (isHiddenTask), so the shown numbering starts at deal-3 = Task 1.
   `num` stays the raw deal number so sorting and filters keep working. */
const FIRST_SHOWN_DEAL = 3;
function taskName(id) {
  const m = /^deal-(\d+)-(.+)$/.exec(id || "");
  if (!m) return { word: id || "Run", num: null };
  const n = Number(m[1]);
  const shown = n >= FIRST_SHOWN_DEAL ? n - FIRST_SHOWN_DEAL + 1 : n;
  return { word: n === 0 ? "Sample task" : `Task ${shown}`, num: n };
}

/* Snapshot mode (the Vercel export): every /api/* answer was written to a JSON file under /data/ by
   dashboard/export.py, and nothing can be synced. */
const SNAPSHOT = window.AEBENCH_STATIC || null;
const fnv1a = (text) => {
  let h = 0x811c9dc5;
  for (const b of new TextEncoder().encode(text)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16).padStart(8, "0");
};
function snapshotPath(path) {
  const u = new URL(path, location.origin);
  const p = u.pathname, q = u.searchParams;
  const fixed = { "/api/runs": "runs", "/api/summary": "summary", "/api/tasks": "tasks", "/api/sync": "sync" }[p];
  if (fixed) return `/data/${fixed}.json`;
  let m;
  if ((m = p.match(/^\/api\/runs\/([0-9a-f-]+)\/trace$/))) return `/data/trace/${m[1]}/${q.get("task")}/${q.get("stage")}.json`;
  if ((m = p.match(/^\/api\/runs\/([0-9a-f-]+)\/file$/))) return `/data/file/${m[1]}/${q.get("task")}/${q.get("stage")}/${fnv1a(q.get("path") || "")}.json`;
  if ((m = p.match(/^\/api\/runs\/([0-9a-f-]+)$/))) {
    const full = state.runs.find((r) => r.id === m[1] || r.id.startsWith(m[1]))?.id || m[1];
    return `/data/runs/${full}.json`;
  }
  return null;
}

async function api(path, opts) {
  if (SNAPSHOT) {
    const file = snapshotPath(path);
    if (!file || (opts && opts.method && opts.method !== "GET")) throw new Error("This is a read-only snapshot.");
    const res = await fetch(file);
    if (!res.ok) throw new Error(res.status === 404 ? "This snapshot doesn't include that data." : `Snapshot file returned ${res.status}`);
    return res.json();
  }
  const res = await fetch(path, opts);
  let body;
  try { body = await res.json(); } catch { body = { error: `Server returned ${res.status}` }; }
  if (!res.ok) throw new Error(body.error || `Server returned ${res.status}`);
  return body;
}

function every(ms, fn) { state.timers.push(setInterval(fn, ms)); }
function teardown() {
  document.getElementById("cfg-popup")?.close();
  state.timers.forEach(clearInterval);
  state.timers = [];
  state.ro?.disconnect();
  state.ro = null;
  state.cardDefs.clear();
  hideTip();
}
function setHash(parts) {
  history.replaceState(null, "", "#/" + parts.filter((p) => p != null && p !== "").map(encodeURIComponent).join("/"));
}
function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

/* ============================================================ palette */

/* Categorical by provider (color follows the entity, never its rank). Validated on #ffffff
   with --pairs all: everything passes; CVD 6.8 between clay and green is legal with the direct labels,
   tooltips and table views every chart ships. A fourth provider folds into neutral "Other". */
/* (previous note kept for history) Validated on #ebebec:
   all checks pass, all-pairs included; teal & amber sit below 3:1 so every chart ships labels + a table view. */
/* Maker identity: Anthropic orange, OpenAI near-black, Google blue, DeepSeek indigo, Kimi light blue, MiniMax
   magenta, and one teal shared by the other open-weight makers (Qwen, GLM, Tencent, Llama, Mistral, Nemotron);
   xAI is mid gray. The six hues pass all-pairs on white (worst normal-vision ΔE 18.1, CVD 8.1). Kimi's light blue is under 3:1
   on white, so every mark also carries a logo or a direct label, and text inside it is dark. Within the teal
   group the logo and the name tell makers apart. The oracle reference run keeps its hatch. */
const OPEN_WEIGHT = "#00a88a";
const PROVIDER_COLOR = {
  Anthropic: "#d97757", OpenAI: "#1f1f1f", Google: "#4285f4", xAI: "#8a8a8a",
  DeepSeek: "#4338ca", Kimi: "#86c1f5", MiniMax: "#c2378a", Alibaba: OPEN_WEIGHT, Tencent: OPEN_WEIGHT, Meta: OPEN_WEIGHT, Mistral: OPEN_WEIGHT,
  "Z.ai": OPEN_WEIGHT, NVIDIA: OPEN_WEIGHT,
};
const OTHER_COLOR = "#737373";
const providerColor = (p) => (p === "Oracle" ? null : PROVIDER_COLOR[p] || OTHER_COLOR);
const HATCH_CSS = "repeating-linear-gradient(45deg, #737373 0 1.5px, #fff 1.5px 4px)";
const swatchCss = (p) => (providerColor(p) ? `background:${providerColor(p)}` : `background:${HATCH_CSS}`);
const INK = "#262626";

const logoId = (k) => k.replace(/[^A-Za-z0-9]/g, "");
const CLASSIC_LOGOS = new Set(["Anthropic", "OpenAI", "Google", "Oracle", "Other"]);   // drawn nonzero, as before
/* Maker logos (24×24 marks), drawn once into a hidden sprite and reused with <use>.
   They identify the maker under each bar, in scatter bubbles, legends and tables. */
const LOGO_PATHS = {
  Anthropic: "M17.304 3.541h-3.672l6.696 16.918H24Zm-10.608 0L0 20.459h3.744l1.37-3.553h7.005l1.369 3.553h3.744L10.536 3.541Zm-.371 10.223 2.291-5.946 2.292 5.946Z",
  OpenAI: "M22.282 9.821a5.985 5.985 0 0 0-.516-4.911 6.046 6.046 0 0 0-6.51-2.9A6.065 6.065 0 0 0 4.981 4.182a5.985 5.985 0 0 0-3.998 2.9 6.046 6.046 0 0 0 .743 7.097 5.98 5.98 0 0 0 .511 4.911 6.051 6.051 0 0 0 6.515 2.9A5.985 5.985 0 0 0 13.26 24a6.056 6.056 0 0 0 5.772-4.206 5.99 5.99 0 0 0 3.997-2.9 6.056 6.056 0 0 0-.747-7.073zM13.26 22.43a4.476 4.476 0 0 1-2.876-1.041l.141-.081 4.779-2.758a.795.795 0 0 0 .392-.681v-6.737l2.02 1.169a.071.071 0 0 1 .038.052v5.583a4.504 4.504 0 0 1-4.494 4.494zM3.6 18.304a4.47 4.47 0 0 1-.535-3.014l.142.085 4.783 2.759a.771.771 0 0 0 .78 0l5.843-3.369v2.332a.08.08 0 0 1-.033.062L9.74 19.95a4.5 4.5 0 0 1-6.14-1.646zM2.34 7.896a4.485 4.485 0 0 1 2.366-1.973V11.6a.766.766 0 0 0 .388.677l5.815 3.354-2.02 1.168a.076.076 0 0 1-.071 0l-4.83-2.786A4.504 4.504 0 0 1 2.34 7.872zm16.597 3.855-5.833-3.387L15.119 7.2a.076.076 0 0 1 .071 0l4.83 2.791a4.494 4.494 0 0 1-.676 8.105v-5.678a.79.79 0 0 0-.407-.667zm2.01-3.023-.141-.085-4.774-2.782a.776.776 0 0 0-.785 0L9.409 9.23V6.897a.066.066 0 0 1 .028-.061l4.83-2.787a4.5 4.5 0 0 1 6.68 4.66zm-12.64 4.135-2.02-1.164a.08.08 0 0 1-.038-.057V6.075a4.5 4.5 0 0 1 7.375-3.453l-.142.08L8.704 5.46a.795.795 0 0 0-.393.681zm1.097-2.365 2.602-1.5 2.607 1.5v2.999l-2.597 1.5-2.607-1.5Z",
  Google: "M12.48 10.92v3.28h7.84c-.24 1.84-.853 3.187-1.787 4.133-1.147 1.147-2.933 2.4-6.053 2.4-4.827 0-8.6-3.893-8.6-8.72s3.773-8.72 8.6-8.72c2.6 0 4.507 1.027 5.907 2.347l2.307-2.307C18.747 1.44 16.133 0 12.48 0 5.867 0 .307 5.387.307 12s5.56 12 12.173 12c3.573 0 6.267-1.173 8.373-3.36 2.16-2.16 2.84-5.213 2.84-7.667 0-.76-.053-1.467-.173-2.053H12.48z",
  /* open-weight and other makers: marks from LobeHub icons (MIT), several even-odd paths each */
  "Kimi": ["M21.846 0a1.923 1.923 0 110 3.846H20.15a.226.226 0 01-.227-.226V1.923C19.923.861 20.784 0 21.846 0z", "M11.065 11.199l7.257-7.2c.137-.136.06-.41-.116-.41H14.3a.164.164 0 00-.117.051l-7.82 7.756c-.122.12-.302.013-.302-.179V3.82c0-.127-.083-.23-.185-.23H3.186c-.103 0-.186.103-.186.23V19.77c0 .128.083.23.186.23h2.69c.103 0 .186-.102.186-.23v-3.25c0-.069.025-.135.069-.178l2.424-2.406a.158.158 0 01.205-.023l6.484 4.772a7.677 7.677 0 003.453 1.283c.108.012.2-.095.2-.23v-3.06c0-.117-.07-.212-.164-.227a5.028 5.028 0 01-2.027-.807l-5.613-4.064c-.117-.078-.132-.279-.028-.381z"],
  "DeepSeek": "M23.748 4.482c-.254-.124-.364.113-.512.234-.051.039-.094.09-.137.136-.372.397-.806.657-1.373.626-.829-.046-1.537.214-2.163.848-.133-.782-.575-1.248-1.247-1.548-.352-.156-.708-.311-.955-.65-.172-.241-.219-.51-.305-.774-.055-.16-.11-.323-.293-.35-.2-.031-.278.136-.356.276-.313.572-.434 1.202-.422 1.84.027 1.436.633 2.58 1.838 3.393.137.093.172.187.129.323-.082.28-.18.552-.266.833-.055.179-.137.217-.329.14a5.526 5.526 0 01-1.736-1.18c-.857-.828-1.631-1.742-2.597-2.458a11.365 11.365 0 00-.689-.471c-.985-.957.13-1.743.388-1.836.27-.098.093-.432-.779-.428-.872.004-1.67.295-2.687.684a3.055 3.055 0 01-.465.137 9.597 9.597 0 00-2.883-.102c-1.885.21-3.39 1.102-4.497 2.623C.082 8.606-.231 10.684.152 12.85c.403 2.284 1.569 4.175 3.36 5.653 1.858 1.533 3.997 2.284 6.438 2.14 1.482-.085 3.133-.284 4.994-1.86.47.234.962.327 1.78.397.63.059 1.236-.03 1.705-.128.735-.156.684-.837.419-.961-2.155-1.004-1.682-.595-2.113-.926 1.096-1.296 2.746-2.642 3.392-7.003.05-.347.007-.565 0-.845-.004-.17.035-.237.23-.256a4.173 4.173 0 001.545-.475c1.396-.763 1.96-2.015 2.093-3.517.02-.23-.004-.467-.247-.588zM11.581 18c-2.089-1.642-3.102-2.183-3.52-2.16-.392.024-.321.471-.235.763.09.288.207.486.371.739.114.167.192.416-.113.603-.673.416-1.842-.14-1.897-.167-1.361-.802-2.5-1.86-3.301-3.307-.774-1.393-1.224-2.887-1.298-4.482-.02-.386.093-.522.477-.592a4.696 4.696 0 011.529-.039c2.132.312 3.946 1.265 5.468 2.774.868.86 1.525 1.887 2.202 2.891.72 1.066 1.494 2.082 2.48 2.914.348.292.625.514.891.677-.802.09-2.14.11-3.054-.614zm1-6.44a.306.306 0 01.415-.287.302.302 0 01.2.288.306.306 0 01-.31.307.303.303 0 01-.304-.308zm3.11 1.596c-.2.081-.399.151-.59.16a1.245 1.245 0 01-.798-.254c-.274-.23-.47-.358-.552-.758a1.73 1.73 0 01.016-.588c.07-.327-.008-.537-.239-.727-.187-.156-.426-.199-.688-.199a.559.559 0 01-.254-.078c-.11-.054-.2-.19-.114-.358.028-.054.16-.186.192-.21.356-.202.767-.136 1.146.016.352.144.618.408 1.001.782.391.451.462.576.685.914.176.265.336.537.445.848.067.195-.019.354-.25.452z",
  "Alibaba": "M19.713 2.825h-5.907c0-.251-.066-.503-.196-.728L12.819.728A1.46 1.46 0 0 0 11.559 0h-1.58c-.52 0-1 .275-1.26.728l-2.42 4.19a1.45 1.45 0 0 0 0 1.453l.791 1.37c.26.448.74.727 1.26.727h11.36c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451l-.79-1.37a1.46 1.46 0 0 0-1.26-.728zM.195 9.905l2.951 5.115a1.46 1.46 0 0 0-.531.531l-.791 1.37a1.45 1.45 0 0 0 0 1.452l.79 1.37c.26.448.74.727 1.26.727h4.84c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451L5.086 7.083a1.46 1.46 0 0 0-1.26-.728h-1.58c-.52 0-1 .276-1.26.728l-.79 1.37a1.45 1.45 0 0 0 0 1.452m15.888 13.367 2.951-5.115c.217.125.469.196.728.196h1.582c.52 0 1-.275 1.26-.728l.79-1.37a1.45 1.45 0 0 0 0-1.451l-2.42-4.191a1.46 1.46 0 0 0-1.259-.728h-1.582c-.52 0-1 .276-1.259.728l-5.678 9.838a1.45 1.45 0 0 0 0 1.452l.79 1.37c.26.448.74.727 1.26.727h1.582c.52 0 1-.275 1.26-.728z",
  "Meta": "M6.897 4c1.915 0 3.516.932 5.43 3.376l.282-.373c.19-.246.383-.484.58-.71l.313-.35C14.588 4.788 15.792 4 17.225 4c1.273 0 2.469.557 3.491 1.516l.218.213c1.73 1.765 2.917 4.71 3.053 8.026l.011.392.002.25c0 1.501-.28 2.759-.818 3.7l-.14.23-.108.153c-.301.42-.664.758-1.086 1.009l-.265.142-.087.04a3.493 3.493 0 01-.302.118 4.117 4.117 0 01-1.33.208c-.524 0-.996-.067-1.438-.215-.614-.204-1.163-.56-1.726-1.116l-.227-.235c-.753-.812-1.534-1.976-2.493-3.586l-1.43-2.41-.544-.895-1.766 3.13-.343.592C7.597 19.156 6.227 20 4.356 20c-1.21 0-2.205-.42-2.936-1.182l-.168-.184c-.484-.573-.837-1.311-1.043-2.189l-.067-.32a8.69 8.69 0 01-.136-1.288L0 14.468c.002-.745.06-1.49.174-2.23l.1-.573c.298-1.53.828-2.958 1.536-4.157l.209-.34c1.177-1.83 2.789-3.053 4.615-3.16L6.897 4zm-.033 2.615l-.201.01c-.83.083-1.606.673-2.252 1.577l-.138.199-.01.018c-.67 1.017-1.185 2.378-1.456 3.845l-.004.022a12.591 12.591 0 00-.207 2.254l.002.188c.004.18.017.36.04.54l.043.291c.092.503.257.908.486 1.208l.117.137c.303.323.698.492 1.17.492 1.1 0 1.796-.676 3.696-3.641l2.175-3.4.454-.701-.139-.198C9.11 7.3 8.084 6.616 6.864 6.616zm10.196-.552l-.176.007c-.635.048-1.223.359-1.82.933l-.196.198c-.439.462-.887 1.064-1.367 1.807l.266.398c.18.274.362.56.55.858l.293.475 1.396 2.335.695 1.114c.583.926 1.03 1.6 1.408 2.082l.213.262c.282.326.529.54.777.673l.102.05c.227.1.457.138.718.138.176.002.35-.023.518-.073.338-.104.61-.32.813-.637l.095-.163.077-.162c.194-.459.29-1.06.29-1.785l-.006-.449c-.08-2.871-.938-5.372-2.2-6.798l-.176-.189c-.67-.683-1.444-1.074-2.27-1.074z",
  "Mistral": "M3.428 3.4h3.429v3.428h3.429v3.429h-.002 3.431V6.828h3.427V3.4h3.43v13.714H24v3.429H13.714v-3.428h-3.428v-3.429h-3.43v3.428h3.43v3.429H0v-3.429h3.428V3.4zm10.286 13.715h3.428v-3.429h-3.427v3.429z",
  "Z.ai": "M12.105 2L9.927 4.953H.653L2.83 2h9.276zM23.254 19.048L21.078 22h-9.242l2.174-2.952h9.244zM24 2L9.264 22H0L14.736 2H24z",
  "MiniMax": "M16.278 2c1.156 0 2.093.927 2.093 2.07v12.501a.74.74 0 00.744.709.74.74 0 00.743-.709V9.099a2.06 2.06 0 012.071-2.049A2.06 2.06 0 0124 9.1v6.561a.649.649 0 01-.652.645.649.649 0 01-.653-.645V9.1a.762.762 0 00-.766-.758.762.762 0 00-.766.758v7.472a2.037 2.037 0 01-2.048 2.026 2.037 2.037 0 01-2.048-2.026v-12.5a.785.785 0 00-.788-.753.785.785 0 00-.789.752l-.001 15.904A2.037 2.037 0 0113.441 22a2.037 2.037 0 01-2.048-2.026V18.04c0-.356.292-.645.652-.645.36 0 .652.289.652.645v1.934c0 .263.142.506.372.638.23.131.514.131.744 0a.734.734 0 00.372-.638V4.07c0-1.143.937-2.07 2.093-2.07zm-5.674 0c1.156 0 2.093.927 2.093 2.07v11.523a.648.648 0 01-.652.645.648.648 0 01-.652-.645V4.07a.785.785 0 00-.789-.78.785.785 0 00-.789.78v14.013a2.06 2.06 0 01-2.07 2.048 2.06 2.06 0 01-2.071-2.048V9.1a.762.762 0 00-.766-.758.762.762 0 00-.766.758v3.8a2.06 2.06 0 01-2.071 2.049A2.06 2.06 0 010 12.9v-1.378c0-.357.292-.646.652-.646.36 0 .653.29.653.646V12.9c0 .418.343.757.766.757s.766-.339.766-.757V9.099a2.06 2.06 0 012.07-2.048 2.06 2.06 0 012.071 2.048v8.984c0 .419.343.758.767.758.423 0 .766-.339.766-.758V4.07c0-1.143.937-2.07 2.093-2.07z",
  "xAI": "M6.469 8.776L16.512 23h-4.464L2.005 8.776H6.47zm-.004 7.9l2.233 3.164L6.467 23H2l4.465-6.324zM22 2.582V23h-3.659V7.764L22 2.582zM22 1l-9.952 14.095-2.233-3.163L17.533 1H22z",
  "Tencent": "M12 0c6.627 0 12 5.373 12 12s-5.373 12-12 12S0 18.627 0 12 5.373 0 12 0zm1.652 1.123l-.01-.001c.533.097 1.023.233 1.41.404 6.084 2.683 7.396 9.214 1.601 14.338a3.781 3.781 0 01-5.337-.328 3.654 3.654 0 01-.884-3.044c-1.934.6-3.295 2.305-3.524 4.45-.204 1.912.324 4.044 2.056 5.634l.245.067C10.1 22.876 11.036 23 12 23c6.075 0 11-4.925 11-11 0-5.513-4.056-10.08-9.348-10.877zM2.748 6.21c-.178.269-.348.536-.51.803l-.235.394.078-.167A10.957 10.957 0 001 12c0 4.919 3.228 9.083 7.682 10.49l.214.065C3.523 18.528 2.84 14.149 6.47 8.68A2.234 2.234 0 102.748 6.21zm10.157-5.172c4.408 1.33 3.61 5.41 2.447 6.924-.86 1.117-2.922 1.46-3.708 2.238-.666.657-1.077 1.462-1.212 2.291A5.303 5.303 0 0112 12.258a5.672 5.672 0 001.404-11.169 10.51 10.51 0 00-.5-.052z",
  "NVIDIA": "M10.212 8.976V7.62c.127-.01.256-.017.388-.021 3.596-.117 5.957 3.184 5.957 3.184s-2.548 3.647-5.282 3.647a3.227 3.227 0 01-1.063-.175v-4.109c1.4.174 1.681.812 2.523 2.258l1.873-1.627a4.905 4.905 0 00-3.67-1.846 6.594 6.594 0 00-.729.044m0-4.476v2.025c.13-.01.259-.019.388-.024 5.002-.174 8.261 4.226 8.261 4.226s-3.743 4.69-7.643 4.69c-.338 0-.675-.031-1.007-.092v1.25c.278.038.558.057.838.057 3.629 0 6.253-1.91 8.794-4.169.421.347 2.146 1.193 2.501 1.564-2.416 2.083-8.048 3.763-11.24 3.763-.308 0-.603-.02-.894-.048V19.5H24v-15H10.21zm0 9.756v1.068c-3.356-.616-4.287-4.21-4.287-4.21a7.173 7.173 0 014.287-2.138v1.172h-.005a3.182 3.182 0 00-2.502 1.178s.615 2.276 2.507 2.931m-5.961-3.3c1.436-1.935 3.604-3.148 5.961-3.336V6.523C5.81 6.887 2 10.723 2 10.723s2.158 6.427 8.21 7.015v-1.166C5.77 16 4.25 10.958 4.25 10.958h-.002z",
  Oracle: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm-1.2 14.2-4-4 1.4-1.4 2.6 2.6 5.6-5.6 1.4 1.4Z",
  Other: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Z",
};
document.body.insertAdjacentHTML("afterbegin", `<svg width="0" height="0" style="position:absolute" aria-hidden="true">${
  Object.entries(LOGO_PATHS).map(([k, d]) => `<symbol id="lg-${logoId(k)}" viewBox="0 0 24 24">${[].concat(d).map((x) => `<path${CLASSIC_LOGOS.has(k) ? "" : ' fill-rule="evenodd" clip-rule="evenodd"'} d="${x}"/>`).join("")}</symbol>`).join("")}</svg>`);
const logoKey = (p) => (LOGO_PATHS[p] ? p : "Other");
/* a round chip in the maker's color with a white mark: tables, legends, heat rows */
function logoChip(p, size = 18) {
  const k = logoKey(p);
  const inner = Math.round(size * 0.6);
  const oracle = k === "Oracle";
  return `<span class="lchip" style="width:${size}px;height:${size}px;${oracle ? "background:#fff;box-shadow:inset 0 0 0 1px #c4c4c4" : `background:${providerColor(p) || OTHER_COLOR}`}"><svg viewBox="0 0 24 24" width="${inner}" height="${inner}" aria-hidden="true"><use href="#lg-${logoId(k)}" fill="${oracle ? "#737373" : "#fff"}"/></svg></span>`;
}

/* Ordinal ramp for stages (validated --ordinal, 8 steps); fewer stages take an even subset. */
const STAGE_RAMP = ["#ababab", "#969696", "#828282", "#6e6e6e", "#5b5b5b", "#494949", "#373737", "#262626"];
function stageColors(n) {
  if (n <= 1) return [STAGE_RAMP[4]];
  return Array.from({ length: n }, (_, i) => STAGE_RAMP[Math.round((i * 7) / (n - 1))]);
}

/* Tier colors: T1 is the reserved critical red, always labelled. */
const TIER_COLOR = { 1: "#dc2626", 2: "#404040", 3: "#8f8f8f" };

/* Heat table shades points LOST: a perfect stage is a near-white tile, losses darken in neutral gray,
   so the eye lands on problems and the red kill badge stays the only color in the grid. */
const HEAT = ["#636363", "#8c8c8c", "#b1b1b1", "#d1d1d1", "#e8e8e8", "#f7f7f7"].map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
function heatRgb(v) {
  const t = Math.max(0, Math.min(1, v)) * (HEAT.length - 1);
  const i = Math.min(HEAT.length - 2, Math.floor(t));
  const f = t - i;
  return HEAT[i].map((a, k) => Math.round(a + (HEAT[i + 1][k] - a) * f));
}
const heat = (v) => `rgb(${heatRgb(v).join(",")})`;
const lum = (rgb) => { const [r, g, b] = rgb.map((c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const hexRgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
/* cell text takes whichever ink reads better on that cell: white or a deep cobalt (worst case 4.3:1) */
const HEAT_LIGHT = [255, 255, 255], HEAT_DARK = [17, 17, 17];
const heatOnDark = (v) => contrast(heatRgb(v), HEAT_LIGHT) > contrast(heatRgb(v), HEAT_DARK);
const heatText = (v) => (heatOnDark(v) ? "#ffffff" : "#111111");

/* ============================================================ tooltip */

const tip = el("div", "tip");
tip.setAttribute("role", "tooltip");
document.body.appendChild(tip);

function showTip(x, y, t) {
  if (!t) return;
  tip.replaceChildren();
  if (t.title) tip.append(el("div", "t-title", t.title));
  (t.rows || []).forEach((r) => {
    const row = el("div", "t-row");
    if (r.color) { const k = el("span", "t-key"); k.style.color = r.color; row.append(k); }
    row.append(el("span", "t-v", r.value), el("span", "t-k", r.label || ""));
    tip.append(row);
  });
  if (t.note) tip.append(el("div", "t-note", t.note));
  tip.style.display = "block";
  const w = tip.offsetWidth, h = tip.offsetHeight;
  let left = x + 14, top = y + 14;
  if (left + w > innerWidth - 8) left = x - w - 14;
  if (top + h > innerHeight - 8) top = y - h - 14;
  tip.style.left = `${Math.max(8, left)}px`;
  tip.style.top = `${Math.max(8, top)}px`;
}
function hideTip() { tip.style.display = "none"; }

function bindHits(host, items, onClick) {
  host.querySelectorAll(".hit[data-i]").forEach((h) => {
    const it = items[+h.dataset.i];
    const g = h.closest(".bar-g, .pt-g");
    h.addEventListener("pointermove", (e) => { g?.classList.add("hot"); showTip(e.clientX, e.clientY, it.tip); });
    h.addEventListener("pointerleave", () => { g?.classList.remove("hot"); hideTip(); });
    h.addEventListener("focus", () => { const r = h.getBoundingClientRect(); g?.classList.add("hot"); showTip(r.left + r.width / 2, r.top, it.tip); });
    h.addEventListener("blur", () => { g?.classList.remove("hot"); hideTip(); });
    if (onClick) {
      h.addEventListener("click", () => { hideTip(); onClick(it); });
      h.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onClick(it); } });
    } else {
      h.style.cursor = "default";
    }
  });
}

/* ============================================================ chart kit */

function niceScale(max, n = 4) {
  if (!(max > 0)) max = 1;
  const raw = max / n;
  const p = Math.pow(10, Math.floor(Math.log10(raw)));
  const f = raw / p;
  const step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p;
  const top = Math.ceil(max / step - 1e-9) * step;
  const ticks = [];
  for (let v = 0; v <= top + step / 1e6; v += step) ticks.push(+v.toFixed(10));
  return { top, ticks };
}

function roundTop(x, y, w, h) {
  if (!(h > 0)) return "";
  const r = Math.min(3, w / 2, h);
  return `M${x} ${y + h}V${y + r}Q${x} ${y} ${x + r} ${y}H${x + w - r}Q${x + w} ${y} ${x + w} ${y + r}V${y + h}Z`;
}

function hatchDef(id) {
  return `<pattern id="${id}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="#ffffff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#737373" stroke-width="2"/></pattern>`;
}

let uidN = 0;
const uid = () => `u${++uidN}`;

/* Vertical bars, sorted by the caller. Items: {label, line1?, line2?, logo?, value | segments[], color, texture,
   dim, sel, mark: "kill" | "skip", ghost, valueText, tip}.
   Leaderboard look: solid bars with a rounded cap, a bold value on top, the maker's logo under the
   baseline, then the name (two short lines when they fit, else angled). */
/* "DeepSeek V4.1 Flash 1017" → ["DeepSeek V4.1", "Flash 1017"]: break at the space nearest the middle, AA style */
function splitName(name) {
  if (name.length <= 11 || !name.includes(" ")) return null;
  let best = null;
  name.split("").forEach((ch, i) => {
    if (ch !== " ") return;
    const cost = Math.max(i, name.length - i - 1);
    if (!best || cost < best.cost) best = { cost, a: name.slice(0, i), b: name.slice(i + 1) };
  });
  return best && [best.a, best.b];
}
function barChart(host, o) {
  const items = o.items.map((it) => {
    const parts = it.line1 && !it.line2 ? splitName(it.line1) : null;
    return parts ? { ...it, line1: parts[0], line2: parts[1] } : it;
  });
  if (!items.length) { host.innerHTML = `<p class="empty">${esc(o.empty || "No finished runs in scope.")}</p>`; return; }
  const W = Math.max(240, host.clientWidth - 20);
  const H = o.height || 210;
  const CH = 6.4;                       // ~px per glyph of an 11.5px label
  const VW = o.big ? 8 : 6.8;           // ~px per glyph of a value label (14px hero, 11.5px cards)
  const mr = 6, mt = o.big ? 28 : 24;
  const axis = !!o.axis;                // AA style: no y numbers, values ride on the bars
  const ML = axis ? 44 : 6;
  let ml = ML;
  let band = (W - ml - mr) / items.length;
  const labels = items.map((i) => trunc(i.label, o.labelMax || 26));
  const longest = Math.max(3, ...labels.map((l) => l.length));
  const hasLogo = items.some((it) => it.logo);
  const logoS = hasLogo ? Math.round(Math.max(12, Math.min(o.big ? 22 : 16, band * 0.42))) : 0;
  const logoBlock = hasLogo ? logoS + 10 : 0;
  const stacked = items.every((it) => it.line1);
  const lineLen = (it) => Math.max(it.line1.length, (it.line2 || "").length);
  const two = stacked && items.every((it) => lineLen(it) * CH <= band - 8);
  const rotate = !two && longest * CH > band - 6;
  // rotated names, AA style: two short 11px lines at -55° when neighbours have room (band·sin55° ≥ two lines),
  // else one line at -45°
  // rotated names sit at -55°, AA style: two short lines when neighbours have room for both
  // (band·sin55° ≥ two line heights), otherwise one line, which never collides
  const RS = o.big ? 7.1 : 5.8, LH = o.big ? 15 : 12;     // 13px hero / 10.5px card name labels
  const ang = 55;
  const cosA = Math.cos((ang * Math.PI) / 180), sinA = Math.sin((ang * Math.PI) / 180);
  const rot2 = rotate && stacked && band * sinA >= 2 * LH;
  const rotLen = (i) => (rot2 ? lineLen(items[i]) : labels[i].length);
  const rotCh = RS;
  const rotLongest = Math.max(3, ...items.map((_, i) => rotLen(i)));
  // too many bars for even one rotated line each: no axis names at all (tooltips and the table view carry them),
  // and only a selected bar gets a "This run" callout
  if (rotate) {
    // a rotated label anchored at the bar runs left by cos(angle) of its length
    for (let k = 0; k < 2; k++) {
      ml = Math.max(ML, rotLen(0) * rotCh * cosA - band / 2 + 2);
      band = (W - ml - mr) / items.length;
    }
  }
  const crowded = rotate && !rot2 && band * sinA < LH;
  if (crowded) { ml = ML; band = (W - ml - mr) / items.length; }
  const lb = crowded ? 10 : logoBlock + (two ? 42 : rotate ? Math.min(170, rotLongest * rotCh * sinA + (rot2 ? LH * cosA + 22 : 18)) : 30);
  const total = (it) => (it.segments ? it.segments.reduce((a, s) => a + (s.value || 0), 0) : it.value ?? 0);
  const maxV = Math.max(0, ...items.map((it) => Math.max(total(it), it.ghost || 0)));
  const sc = o.max ? { top: o.max, ticks: o.ticks || niceScale(o.max).ticks } : niceScale(maxV || 1);
  const base = H;
  const ph = H - mt;
  const y = (v) => base - (v / sc.top) * ph;
  const bw = Math.min(o.barMax || 48, Math.max(6, band * (o.barFrac || 0.72)));
  const hid = uid();
  // numeric value labels are all-or-nothing per chart: full format if every one fits,
  // else a compact format, else none — never a ragged mix
  const hasVal = (it) => !it.mark && it.valueText == null && (it.value != null || it.segments);
  const fitsAll = (arr) => arr.every((t) => !t || t.length * VW <= band - 1);
  const full = items.map((it) => (hasVal(it) ? (o.valFmt || o.fmt)(total(it)) : ""));
  const compact = o.valCompact ? items.map((it) => (hasVal(it) ? o.valCompact(total(it)) : "")) : null;
  const numLabels = fitsAll(full) ? full : compact && fitsAll(compact) ? compact : null;
  // inside the bar (white, centered) when every bar is tall and wide enough, else on top — per chart
  const barH = (it) => base - y(total(it));
  const inside = !!numLabels && !items.some((it) => it.segments) &&
    items.every((it, i) => !hasVal(it) || (barH(it) >= 26 && numLabels[i].length * VW <= bw - 8));
  // value text inside a solid bar is white unless white is unreadable on it (under 2.5:1, e.g. Kimi's light blue);
  // the hatched oracle bar keeps dark text on its halo
  const onBar = (it) => (it.texture || contrast(hexRgb(it.color || INK), [255, 255, 255]) < 2.5 ? "#111111" : "#ffffff");
  let s = `<svg viewBox="0 0 ${W} ${H + lb}" height="${H + lb}" role="img" aria-label="${esc(o.aria || "")}"><defs>${hatchDef(hid)}</defs>`;
  sc.ticks.forEach((t) => {
    const yy = y(t);
    s += `<line class="${t === 0 ? "base" : "guide"}" x1="${ml}" x2="${W - mr}" y1="${yy}" y2="${yy}"/>`;
    if (axis) s += `<text class="ax" x="${ml - 8}" y="${yy + 4}" text-anchor="end">${esc((o.yFmt || o.fmt)(t))}</text>`;
  });
  items.forEach((it, i) => {
    const cx = ml + band * (i + 0.5);
    const x0 = cx - bw / 2;
    const fill = it.texture ? `url(#${hid})` : it.color || INK;
    let g = "";
    let topY = base;
    if (it.mark === "kill") {
      g += `<path class="kill-x" d="M${cx - 6} ${base - 16}l12 12M${cx + 6} ${base - 16}l-12 12"/>`;
      topY = base - 18;
    } else if (it.mark === "skip") {
      g += `<rect class="mk" x="${x0}" y="${base - 12}" width="${bw}" height="12" rx="2" fill="url(#${hid})"/>`;
      topY = base - 12;
    } else if (it.segments) {
      let acc = 0;
      const last = it.segments.map((sg) => sg.value > 0).lastIndexOf(true);
      it.segments.forEach((sg, j) => {
        if (!(sg.value > 0)) return;
        const y1 = y(acc), y2 = y(acc + sg.value);
        acc += sg.value;
        g += j === last
          ? `<path class="mk" d="${roundTop(x0, y2, bw, y1 - y2)}" fill="${sg.color}"/>`
          : `<rect class="mk" x="${x0}" y="${y2 + 1.5}" width="${bw}" height="${Math.max(0, y1 - y2 - 1.5)}" fill="${sg.color}"/>`;
      });
      topY = y(acc);
    } else if (it.value != null) {
      topY = y(it.value);
      g += `<path class="mk" d="${roundTop(x0, topY, bw, base - topY)}" fill="${fill}"/>`;
      if (it.texture) g += `<path class="mk" d="${roundTop(x0, topY, bw, base - topY)}" fill="none" stroke="#a3a3a3" stroke-width="1"/>`;
    }
    if (it.ghost != null) {
      const yg = y(it.ghost);
      g += `<rect class="ghost" x="${x0}" y="${yg}" width="${bw}" height="${base - yg}" rx="3"/>`;
      topY = Math.min(topY, yg);
    }
    const vt = crowded ? "" : hasVal(it) ? (numLabels ? numLabels[i] : "") : it.valueText ?? "";
    if (vt && hasVal(it) && inside) {
      g += `<text class="val in ${o.big ? "big" : ""} ${it.texture ? "halo" : ""}" x="${cx}" y="${topY + (base - topY) / 2 + 4.5}" text-anchor="middle" style="fill:${onBar(it)}">${esc(vt)}</text>`;
    } else if (vt && vt.length * VW <= band - 1) {
      g += `<text class="val ${o.big ? "big" : ""} ${it.mark ? "soft" : ""}" x="${cx}" y="${topY - 7}" text-anchor="middle">${esc(vt)}</text>`;
    }
    const ly = base + logoBlock;
    if (crowded) {
      if (it.sel) {
        const anchor = cx > W - 40 ? "end" : cx < ml + 40 ? "start" : "middle";
        g += `<text class="val callout" x="${anchor === "end" ? cx + bw / 2 : anchor === "start" ? cx - bw / 2 : cx}" y="${topY - 7}" text-anchor="${anchor}">${esc(`${o.selLabel || "Selected"}${hasVal(it) ? ` · ${full[i]}` : ""}`)}</text>`;
      }
    } else if (it.logo) {
      g += `<use class="lg" href="#lg-${logoId(logoKey(it.logo))}" x="${cx - logoS / 2}" y="${base + 8}" width="${logoS}" height="${logoS}" fill="${it.logo === "Oracle" ? "#8a8a8a" : "#262626"}"/>`;
    }
    if (crowded) {
      /* names live in the tooltip and the table view */
    } else if (two) {
      g += `<text class="xl ${it.sel ? "sel" : ""}" x="${cx}" y="${ly + 16}" text-anchor="middle">${esc(it.line1)}</text>`;
      if (it.line2) g += `<text class="xl2" x="${cx}" y="${ly + 31}" text-anchor="middle">${esc(it.line2)}</text>`;
    } else if (rot2) {
      g += `<text class="xl rot ${o.big ? "big" : ""} ${it.sel ? "sel" : ""}" transform="translate(${cx + 3},${ly + 8}) rotate(-${ang})" text-anchor="end"><tspan x="0" dy="0">${esc(it.line1)}</tspan>${it.line2 ? `<tspan x="0" dy="${LH}">${esc(it.line2)}</tspan>` : ""}</text>`;
    } else if (rotate) {
      g += `<text class="xl rot ${o.big ? "big" : ""} ${it.sel ? "sel" : ""}" transform="translate(${cx + 3},${ly + 9}) rotate(-${ang})" text-anchor="end">${esc(labels[i])}</text>`;
    } else {
      g += `<text class="xl ${it.sel ? "sel" : ""}" x="${cx}" y="${ly + 19}" text-anchor="middle">${esc(labels[i])}</text>`;
    }
    g += `<rect class="hit" data-i="${i}" x="${cx - band / 2}" y="${mt - 16}" width="${band}" height="${ph + 16 + lb}" tabindex="0" role="button" aria-label="${esc(`${it.label}: ${hasVal(it) ? full[i] : it.valueText || "no value"}`)}"/>`;
    s += `<g class="bar-g ${it.dim ? "dim" : ""}">${g}</g>`;
  });
  host.innerHTML = s + "</svg>";
  bindHits(host, items, o.onClick);
}

/* Scatter with the most-attractive quadrant (cheap + strong) and a dotted Pareto frontier.
   Points: {x, y, color, texture, label, faint, dim, tip}. Lower x is better, higher y is better. */
/* Scatter, AA format: maker-colored dots with direct labels (leader lines when crowded), the most attractive
   quadrant in green and its opposite in gray (split at the middle of each axis), a dotted Pareto line, tick marks instead
   of gridlines, and a log x-axis with 1-2-3-4-5-6-8 ticks when the spread is 8× or more. */
const _measure = document.createElement("canvas").getContext("2d");
function textW(t, font = "400 12.5px Inter, Helvetica Neue, Arial, sans-serif") {
  _measure.font = font;
  return _measure.measureText(t).width;
}
function scatterChart(host, o) {
  const pts = o.points.filter((p) => p.x != null && p.y != null && p.x >= 0);
  if (!pts.length) { host.innerHTML = `<p class="empty label">${esc(o.empty || "No runs report this measure.")}</p>`; return; }
  const W = Math.max(300, host.clientWidth - 20);
  const H = o.height || 440;
  const ml = 62, mr = 24, mt = 16, mb = 58;
  const R = 6;
  const xs = pts.map((p) => p.x).filter((v) => v > 0);
  const xmin = Math.min(...xs), xmax = Math.max(...xs);
  const log = xs.length > 1 && xmin > 0 && xmax / xmin >= 8;
  const xTick = o.xTick || o.xFmt;
  let X, ticks = [], labelled = [];
  if (log) {
    const lo = Math.log10(xmin / 1.5), hi = Math.log10(xmax * 1.5);
    X = (v) => ml + ((Math.log10(Math.max(v, 10 ** lo)) - lo) / (hi - lo)) * (W - ml - mr);
    for (let e = Math.floor(lo); e <= Math.ceil(hi); e++) {
      [1, 2, 3, 4, 5, 6, 8].forEach((m) => { const v = m * 10 ** e; if (Math.log10(v) >= lo && Math.log10(v) <= hi) ticks.push(v); });
    }
    // label every tick that keeps ~36px clear of the last label; powers of ten always win
    const pow = (v) => Math.abs(Math.log10(v) - Math.round(Math.log10(v))) < 1e-9;
    [...ticks].sort((a, b) => pow(b) - pow(a) || a - b).forEach((v) => {
      if (labelled.every((u) => Math.abs(X(u) - X(v)) >= 36)) labelled.push(v);
    });
  } else {
    const sc = niceScale((xmax || 1) * 1.08, 6);
    X = (v) => ml + (v / sc.top) * (W - ml - mr);
    ticks = labelled = sc.ticks;
  }
  // score axis in AE-bench points (0–100); zoom in when every point sits high (a scatter needn't start at zero)
  const ymin = Math.min(...pts.map((p) => p.y));
  const ylo = ymin >= 0.5 ? Math.max(0, Math.floor((ymin - 0.05) * 10) / 10) : 0;
  const ystep = 1 - ylo <= 0.6 ? 0.1 : 0.2;
  const yticks = [];
  for (let t = ylo; t <= 1 + 1e-9; t += ystep) yticks.push(+t.toFixed(4));
  const Y = (v) => mt + (1 - (v - ylo) / (1 - ylo)) * (H - mt - mb);
  const hid = uid();
  let s = `<svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="${esc(o.aria || "")}"><defs>${hatchDef(hid)}</defs>`;
  if (o.quadrant && pts.length >= 2) {
    // split at the middle of each axis, as AA does (the geometric middle on a log axis); medians collapse
    // when many scores tie at 100
    const qx = (ml + W - mr) / 2, qy = (mt + H - mb) / 2;
    s += `<rect class="quad" x="${ml}" y="${mt}" width="${Math.max(0, qx - ml)}" height="${Math.max(0, qy - mt)}"/>`;
    s += `<rect class="quad-low" x="${qx}" y="${qy}" width="${Math.max(0, W - mr - qx)}" height="${Math.max(0, H - mb - qy)}"/>`;
  }
  yticks.forEach((t) => {
    s += `<line class="tick" x1="${ml - 6}" x2="${ml - 1}" y1="${Y(t)}" y2="${Y(t)}"/>`;
    s += `<text class="ax sc" x="${ml - 10}" y="${Y(t) + 4}" text-anchor="end">${Math.round(t * 100)}</text>`;
  });
  ticks.forEach((t) => {
    s += `<line class="tick" x1="${X(t)}" x2="${X(t)}" y1="${H - mb + 1}" y2="${H - mb + (labelled.includes(t) ? 6 : 4)}"/>`;
    if (labelled.includes(t)) s += `<text class="ax sc" x="${X(t)}" y="${H - mb + 20}" text-anchor="middle">${esc(xTick(t))}</text>`;
  });
  s += `<text class="ax-title sc" x="${(ml + W - mr) / 2}" y="${H - 12}" text-anchor="middle">${esc(o.xTitle)}${log ? " (log scale)" : ""}</text>`;
  s += `<text class="ax-title sc" transform="translate(16,${(mt + H - mb) / 2}) rotate(-90)" text-anchor="middle">${esc(o.yTitle)}</text>`;
  if (o.pareto) {
    const sorted = [...pts].sort((a, b) => a.x - b.x || b.y - a.y);
    const front = [];
    let best = -Infinity;
    sorted.forEach((p) => { if (p.y > best + 1e-9) { front.push(p); best = p.y; } });
    if (front.length > 1) s += `<polyline class="pareto" points="${front.map((p) => `${X(p.x)},${Y(p.y)}`).join(" ")}"/>`;
  }

  /* labels: try beside, above and below the dot, then further out on a leader line; skip only if nothing fits */
  const placed = pts.map((p) => ({ x: X(p.x) - R - 2, y: Y(p.y) - R - 2, w: 2 * R + 4, h: 2 * R + 4 }));
  const clear = (b) => b.x >= ml + 2 && b.x + b.w <= W - mr && b.y >= mt - 8 && b.y + b.h <= H - mb - 2 &&
    !placed.some((q) => b.x < q.x + q.w && b.x + b.w > q.x && b.y < q.y + q.h && b.y + b.h > q.y);
  const boxAt = (lx, ly, w, anchor) => ({ x: anchor === "start" ? lx : anchor === "end" ? lx - w : lx - w / 2, y: ly - 10, w, h: 14 });
  const near = [[R + 5, 4, "start"], [-(R + 5), 4, "end"], [R + 4, -8, "start"], [R + 4, 16, "start"], [-(R + 4), -8, "end"], [-(R + 4), 16, "end"], [0, -(R + 6), "middle"], [0, R + 15, "middle"]];
  const far = [];
  [30, 46, 64, 84, 106, 130].forEach((d) => [-35, 35, -145, 145, -70, 70, -110, 110, -15, 15, -165, 165, -90, 90].forEach((deg) => far.push([d, deg])));
  const order = pts.map((p, i) => i).sort((a, b) => pts[b].y - pts[a].y || pts[a].x - pts[b].x);
  const labels = [];
  order.forEach((i) => {
    const p = pts[i], px = X(p.x), py = Y(p.y), w = textW(p.label) + 2;
    for (const [dx, dy, anchor] of near) {
      const b = boxAt(px + dx, py + dy, w, anchor);
      if (clear(b)) { placed.push(b); labels.push({ i, x: px + dx, y: py + dy, anchor }); return; }
    }
    for (const [d, deg] of far) {
      const rad = (deg * Math.PI) / 180, ex = px + Math.cos(rad) * d, ey = py + Math.sin(rad) * d;
      const anchor = Math.cos(rad) >= 0 ? "start" : "end";
      const lx = ex + (anchor === "start" ? 3 : -3), ly = ey + 4;
      const b = boxAt(lx, ly, w, anchor);
      if (clear(b)) {
        placed.push(b);
        labels.push({ i, x: lx, y: ly, anchor, leader: [px + Math.cos(rad) * (R + 2), py + Math.sin(rad) * (R + 2), ex, ey] });
        return;
      }
    }
  });
  labels.forEach((l) => {
    const p = pts[l.i];
    if (l.leader) s += `<line class="leader ${p.dim ? "dim" : ""}" x1="${l.leader[0]}" y1="${l.leader[1]}" x2="${l.leader[2]}" y2="${l.leader[3]}"/>`;
  });
  pts.forEach((p, i) => {
    const px = X(p.x), py = Y(p.y);
    const fill = p.texture ? `url(#${hid})` : p.color || INK;
    s += `<g class="pt-g ${p.dim ? "dim" : ""}"><circle cx="${px}" cy="${py}" r="${R}" fill="${fill}" stroke="#fff" stroke-width="1.5"/>${p.texture ? `<circle class="ring" cx="${px}" cy="${py}" r="${R}" stroke-width="1"/>` : ""}
      <circle class="hit" data-i="${i}" cx="${px}" cy="${py}" r="12" tabindex="0" role="button" aria-label="${esc(`${p.label}: ${o.xFmt(p.x)}, score ${num1(p.y)}`)}"/></g>`;
  });
  labels.forEach((l) => {
    const p = pts[l.i];
    s += `<text class="sc-label ${p.dim ? "dim" : ""}" x="${l.x}" y="${l.y}" text-anchor="${l.anchor}">${esc(p.label)}</text>`;
  });
  host.innerHTML = s + "</svg>";
  bindHits(host, pts, o.onClick);
}

/* Heat table: rows × stages, sequential cobalt. Blocks render as small multiples (one per deal). */
function heatTable(host, blocks) {
  if (!blocks.length || blocks.every((b) => !b.rows.length)) { host.innerHTML = `<p class="empty label">No finished runs in scope.</p>`; return; }
  const cells = [];
  host.innerHTML = blocks.map((b) => `<div class="heat-block">
    ${b.title ? `<h4 class="label">${esc(b.title)}</h4>` : ""}
    <table class="heat"><thead><tr><th class="rowh"></th>${b.cols.map((c) => `<th scope="col">${esc(c)}</th>`).join("")}</tr></thead>
    <tbody>${b.rows.map((r) => `<tr class="${r.dim ? "dim" : ""}">
      <th class="rowh" scope="row">${logoChip(r.provider, 18)}${esc(r.label)}</th>
      ${r.cells.map((c) => {
        const i = cells.push(c) - 1;
        if (c.v == null) return `<td class="na" data-i="${i}" tabindex="0">${esc(c.text || "—")}</td>`;
        return `<td data-i="${i}" tabindex="0" class="${heatOnDark(c.v) ? "ondark" : ""}" style="background:${heat(c.v)};color:${heatText(c.v)}">${esc(c.text)}${c.kill ? '<span class="kx" aria-label="a run was killed here">✕</span>' : ""}</td>`;
      }).join("")}
    </tr>`).join("")}</tbody></table></div>`).join("");
  host.querySelectorAll("td[data-i]").forEach((td) => {
    const c = cells[+td.dataset.i];
    td.addEventListener("pointermove", (e) => showTip(e.clientX, e.clientY, c.tip));
    td.addEventListener("pointerleave", hideTip);
    td.addEventListener("focus", () => { const r = td.getBoundingClientRect(); showTip(r.right, r.top, c.tip); });
    td.addEventListener("blur", hideTip);
  });
}

function tableHTML(t) {
  if (!t || !t.rows.length) return `<p class="empty label">Nothing to list.</p>`;
  return `<table><thead><tr>${t.cols.map((c) => `<th scope="col" class="${c.num ? "c-num" : ""}">${esc(c.label)}</th>`).join("")}</tr></thead>
    <tbody>${t.rows.map((r) => `<tr>${r.map((v, i) => `<td class="${t.cols[i].num ? "c-num" : ""}">${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
}

/* ============================================================ cards */

const ICON_TABLE = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="M3.5 9.5h17M3.5 14.5h17M9.5 9.5v10M15 9.5v10"/></svg>`;
const ICON_CHART = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 20h16"/><rect x="6" y="11" width="3" height="7" rx=".5"/><rect x="11" y="6" width="3" height="12" rx=".5"/><rect x="16" y="9" width="3" height="9" rx=".5"/></svg>`;
const oracleLegend = (providers) => (providers.includes("Oracle") ? `<span><i class="hatch"></i>Oracle (reference run)</span>` : "");
/* def: {title, size, tabs: [[key, label]], build(tab) -> {sub, legend, note, draw(el), table}} */
function defineCard(id, def) { state.cardDefs.set(id, def); }
const cardSlot = (id) => `<article class="card ${state.cardDefs.get(id)?.size || ""}" id="card-${id}" aria-labelledby="ct-${id}"></article>`;

function renderCard(id) {
  const def = state.cardDefs.get(id);
  const host = document.getElementById(`card-${id}`);
  if (!def || !host) return;
  const tab = state.cardTab[id] && def.tabs?.some(([k]) => k === state.cardTab[id]) ? state.cardTab[id] : def.tabs?.[0]?.[0];
  hideTip();
  const spec = def.build(tab);
  const tableOn = !!state.cardTable[id];
  host.innerHTML = `
    ${def.tabs ? `<div class="card-tabs" role="tablist">${def.tabs.map(([k, l]) => `<button role="tab" data-ctab="${k}" aria-selected="${k === tab}">${esc(l)}</button>`).join("")}</div>` : ""}
    <div class="card-head">
      <div><h3 class="card-title" id="ct-${id}">${esc(spec.title || def.title)}</h3>${spec.sub ? `<p class="card-sub">${spec.sub}</p>` : ""}</div>
      <div class="card-tools"><button class="icon-btn" data-tview aria-pressed="${tableOn}" aria-label="${tableOn ? "Show the chart" : "Show the numbers as a table"}" title="${tableOn ? "Show the chart" : "Show the numbers as a table"}">${tableOn ? ICON_CHART : ICON_TABLE}</button></div>
    </div>
    ${spec.legend ? `<div class="legend">${spec.legend}</div>` : ""}
    <div class="chart" ${tableOn ? "hidden" : ""}></div>
    <div class="tview" ${tableOn ? "" : "hidden"}></div>
    ${spec.note ? `<div class="card-note">${spec.note}</div>` : ""}`;
  host.querySelectorAll("[data-ctab]").forEach((b) => (b.onclick = () => { state.cardTab[id] = b.dataset.ctab; renderCard(id); }));
  host.querySelector("[data-tview]").onclick = () => { state.cardTable[id] = !tableOn; renderCard(id); };
  if (tableOn) host.querySelector(".tview").innerHTML = tableHTML(spec.table);
  else spec.draw(host.querySelector(".chart"));
}

function renderAllCards() { state.cardDefs.forEach((_, id) => renderCard(id)); }

function watchCards() {
  state.ro?.disconnect();
  const box = app.querySelector(".cards");
  if (!box) return;
  let w = box.clientWidth, raf = 0;
  state.ro = new ResizeObserver(() => {
    if (box.clientWidth === w) return;
    w = box.clientWidth;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(renderAllCards);
  });
  state.ro.observe(box);
}

const legendItem = (css, label, cls = "") => `<span><i class="${cls}" style="${css}"></i>${esc(label)}</span>`;
function providerLegend(providers) {
  return providers.map((p) => `<span>${logoChip(p, 16)}${esc(p === "Oracle" ? "Oracle (reference)" : p)}</span>`).join("");
}

/* ============================================================ shared chrome */

function topBar(page) {
  return `<header class="topbar"><div class="topbar-in">
      <a class="brand" href="#/">AE-bench</a>
      <nav aria-label="Pages">
        <a href="#/" ${page === "runs" ? 'aria-current="page"' : ""}>Runs</a>
        <a href="#/tests" ${page === "tests" ? 'aria-current="page"' : ""}>Test cases</a>
      </nav></div></header>`;
}
const foot = () => `<footer class="foot">AE-bench · multi-stage account executive benchmark · local run tracker</footer>`;
const stateBlock = (title, body, action) => `<div class="state"><div class="label">${esc(title)}</div><p>${body}</p>${action || ""}</div>`;
const seg = (name, opts, cur, primary) => `<div class="seg ${primary ? "primary" : ""}" role="group" aria-label="${esc(name)}">${opts.map(([k, l]) => `<button data-seg="${esc(name)}" data-v="${esc(k)}" aria-pressed="${String(k) === String(cur)}">${esc(l)}</button>`).join("")}</div>`;

/* ============================================================ router & loading */

function route() {
  teardown();
  window.scrollTo(0, 0);
  const parts = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
  if (parts[0] === "run" && parts[1]) return renderRun(parts[1], parts[2], parts[3], parts[4]);
  if (parts[0] === "tests") return renderTests(parts[1]);
  return renderIndex();
}
window.addEventListener("hashchange", route);
window.addEventListener("DOMContentLoaded", route);

async function loadRuns(force) {
  try {
    const d = await api(`/api/runs${force ? "?force=1" : ""}`);
    state.runs = d.runs || [];
    state.runsError = d.error;
    state.runsAt = d.fetched_at ? d.fetched_at * 1000 : Date.now();
  } catch (e) {
    state.runsError = e.message;
  }
}
async function loadSummary() {
  try { state.summary = await api("/api/summary"); } catch (e) { state.summary = state.summary || { rows: [], stage_names: {}, error: e.message }; }
}

/* ============================================================ aggregation */

const AGG_WORD = { mean: "Mean", best: "Best", latest: "Latest" };

/* the sample deal (deal-0-*) is a scaffold, not a benchmark task: it stays out of filters, charts and test cases */
/* The sample deal and Tasks 1–2 are left out of the dashboard; Task 3 onward is shown. */
const isHiddenTask = (t) => /^deal-[0-2]-/.test(t || "");
/* context mode of a configuration: "specialized-v2" is "specialized" */
const MODES = [["specialized", "Specialized"], ["fresh", "Fresh"], ["resume", "Resume"]];
const modeOf = (variant) => (variant || "").replace(/-v\d+$/, "");
const modeWord = (m) => (MODES.find(([k]) => k === m) || [m, m])[1];
const byTaskNum = (a, b) => (taskName(a).num ?? 1e9) - (taskName(b).num ?? 1e9) || a.localeCompare(b);

function knownTasks() {
  // from the runs, not the local task definitions: a task can be run before its definition is pulled
  const withRows = new Set((state.summary?.rows || []).map((r) => r.task));
  return [...withRows].filter((t) => /^deal-\d+-/.test(t) && !isHiddenTask(t)).sort(byTaskNum);
}

function scopeRows(ignoreFocus = true) {
  const f = state.ov;
  const known = new Set(knownTasks());
  return (state.summary?.rows || []).filter((r) =>
    r.status === "FINISHED" && r.score != null && known.has(r.task) &&
    (f.task === "all" || r.task === f.task) &&
    (f.mode === "all" || modeOf(r.variant) === f.mode) &&
    r.provider !== "Oracle" &&
    (ignoreFocus || rowInFocus(r)));
}

function byConfig(rows) {
  const m = new Map();
  rows.forEach((r) => {
    if (!m.has(r.config)) m.set(r.config, { key: r.config, label: r.config_label, modelName: r.model_name || prettyModel(r.model), variant: r.variant, provider: r.provider, agent: r.agent, model: r.model, rows: [] });
    m.get(r.config).rows.push(r);
  });
  m.forEach((c) => c.rows.sort((a, b) => new Date(a.started_at) - new Date(b.started_at)));
  return [...m.values()];
}

/* mean / best / latest of a per-run value; best respects direction */
function agg(rows, get, mode, higherBetter = true) {
  const vals = rows.map((r) => ({ r, v: get(r) })).filter((x) => x.v != null && !Number.isNaN(x.v));
  if (!vals.length) return { v: null, n: 0 };
  const vs = vals.map((x) => x.v);
  const out = { n: vals.length, min: Math.min(...vs), max: Math.max(...vs) };
  if (mode === "latest") return { ...out, v: vals[vals.length - 1].v, row: vals[vals.length - 1].r };
  if (mode === "best") { const pick = vals.reduce((a, b) => ((higherBetter ? b.v > a.v : b.v < a.v) ? b : a)); return { ...out, v: pick.v, row: pick.r }; }
  return { ...out, v: vs.reduce((a, b) => a + b, 0) / vs.length };
}

const runsWord = (n) => `${n} run${n === 1 ? "" : "s"}`;

/* ============================================================ INDEX */

async function renderIndex() {
  if (!state.runs.length || !state.summary) {
    app.innerHTML = topBar("runs") +
      stateBlock("Loading runs", '<span class="blink">Asking Valkyrie for runs and reading saved outputs</span>');
    await Promise.all([loadRuns(), loadSummary()]);
  }
  paintIndex();
  every(15000, async () => {
    if (document.hidden) return;
    await Promise.all([loadRuns(), loadSummary()]);
    paintIndex(true);
  });
}

function paintIndex(isPoll) {
  hideTip();
  const runs = state.runs;
  if (state.runsError && !runs.length) {
    app.innerHTML = topBar("runs") +
      stateBlock("Couldn't read runs", `The valk CLI returned: <code>${esc(state.runsError)}</code>. Run <code>valk whoami</code> in a terminal to check your login and org, then reload.`,
        `<button class="btn" id="retry">Reload runs</button>`) + foot();
    app.querySelector("#retry").onclick = async () => { await loadRuns(true); paintIndex(); };
    return;
  }
  const f = state.ov;
  const tasks = knownTasks();
  if (f.task !== "all" && !tasks.includes(f.task)) f.task = "all";

  const rows = scopeRows();
  const configs = byConfig(rows);
  if (f.focus && !configs.some(inFocus)) f.focus = null;
  const finished = runs.filter((r) => r.status === "FINISHED" || r.status === "ERROR").length;
  const saved = runs.filter((r) => r.cached).length;
  const keepScroll = isPoll ? window.scrollY : 0;
  const focusLabel = !f.focus ? "" : focusModel() || configs.find((c) => c.key === f.focus)?.label || "";
  const taskWord = f.task === "all" ? "every task" : taskName(f.task).word;

  defineOverviewCards(rows, configs);

  app.innerHTML =
    topBar("runs") +
    `<section class="section">
       <div class="sec-head">
         <div>
           <h1 class="sec-title">Overview</h1>
           <p class="sec-sub">How each model handles ${esc(taskWord)}${f.mode === "all" ? "" : ` in ${esc(modeWord(f.mode).toLowerCase())} mode`}: score, spend and time, from ${runsWord(rows.length)}. Click a bar or point to see that configuration's runs and why each one scored what it did.</p>
           ${state.runsError ? `<p class="sec-sub red">Showing the last good run list. valk returned: ${esc(state.runsError)}</p>` : ""}
         </div>
       </div>
       <div class="filters">
         <div class="filter-group"><span class="flabel">Task</span>${seg("task", [["all", "All tasks"], ...tasks.map((t) => [t, taskName(t).word])], f.task, true)}</div>
         <div class="filter-group"><span class="flabel">Mode</span>${seg("mode", [["all", "All modes"], ...MODES], f.mode)}</div>
         ${focusLabel ? `<span class="focus-chip"><span>Focus: <b>${esc(focusLabel)}</b></span><button id="clear-focus" aria-label="Clear focus">Clear</button></span>` : ""}
       </div>
       <div class="cards">
         ${cardSlot("index")}
         ${cardSlot("cost")}${cardSlot("time")}
         ${cardSlot("frontier")}
         ${cardSlot("stages")}
       </div>
     </section>
     <section class="section">
       <div class="panel">
         <div class="panel-head">
           <div>
             <h2 class="panel-title">Runs</h2>
             <p class="card-sub">Every run matching the filters above${focusLabel ? `, focused on ${esc(focusLabel)}` : ""}. In-progress and errored runs are listed but not charted.</p>
           </div>
           <div class="panel-tools">
             ${SNAPSHOT
               ? `<span class="muted small">Snapshot from ${esc(fmtStamp(SNAPSHOT.at))}</span>`
               : `<span class="muted small" id="sync-status">${saved} of ${finished} finished runs saved locally${state.summary?.sync?.running ? " · syncing" : ""}</span>
             <button class="btn" id="sync">Sync now</button>`}
           </div>
         </div>
         <div class="table-wrap">${runsTable()}</div>
       </div>
     </section>` + foot();

  app.querySelectorAll("[data-seg]").forEach((b) => (b.onclick = () => {
    const k = b.dataset.seg, v = b.dataset.v;
    f[k] = v;
    f.focus = null;
    paintIndex(true);
  }));
  app.querySelector("#clear-focus")?.addEventListener("click", () => { f.focus = null; paintIndex(true); });
  app.querySelectorAll("#runs-body .row").forEach((tr) => {
    tr.onclick = () => (location.hash = `#/run/${tr.dataset.id}`);
    tr.onkeydown = (e) => { if (e.key === "Enter") location.hash = `#/run/${tr.dataset.id}`; };
  });
  const btn = app.querySelector("#sync");
  if (btn) btn.onclick = async () => {
    btn.disabled = true;
    const out = app.querySelector("#sync-status");
    const s = await api("/api/sync", { method: "POST" });
    out.textContent = s.total ? `Downloading ${s.total}` : "Everything is saved";
    const poll = async () => {
      const st = await api("/api/sync");
      if (st.running) { out.textContent = `Downloading ${st.done + 1} of ${st.total}`; setTimeout(poll, 1500); return; }
      await Promise.all([loadRuns(true), loadSummary()]);
      paintIndex(true);
    };
    if (s.running || s.total) setTimeout(poll, 1200); else btn.disabled = false;
  };

  renderAllCards();
  watchCards();
  if (isPoll) window.scrollTo(0, keepScroll);
}

const providerOfRun = (r) => makerOf(r.model);

const focusModel = () => (state.ov.focus?.startsWith("model:") ? state.ov.focus.slice(6) : null);
const modelOfRow = (r) => (r.provider === "Oracle" ? "Oracle" : r.model_name || prettyModel(r.model));
const modelOfCfg = (c) => (c.provider === "Oracle" ? "Oracle" : c.modelName);
function inFocus(c) {
  const f = state.ov;
  if (!f.focus) return true;
  const m = focusModel();
  return m ? modelOfCfg(c) === m : c.key === f.focus;
}
function rowInFocus(r) {
  const f = state.ov;
  if (!f.focus) return true;
  const m = focusModel();
  return m ? modelOfRow(r) === m : r.config === f.focus;
}

/* ------------------------------------------------ configuration popup
   Clicking a bar or a scatter point opens the runs behind it: one row per run and task, with the stage-by-stage
   rewards and a plain-language reason for the score (deal-killer, weakest stage, error). */

let tasksLoading = null;
const ensureTasks = () => state.tasks ? Promise.resolve(state.tasks)
  : (tasksLoading ||= api("/api/tasks").then((t) => (state.tasks = t)).catch(() => null));

function checkText(task, id) {
  for (const st of state.tasks?.tasks?.[task]?.stages || []) {
    const c = st.checks.find((x) => x.id === id);
    if (c) return c.description || c.fail_if || "";
  }
  return "";
}

function whyText(r) {
  const run = state.runs.find((x) => x.id === r.run);
  if (r.status === "IN_PROGRESS" || r.status === "STOPPING") return { kind: "live", html: "Still running; the score so far covers the stages graded yet." };
  if (r.status === "STOPPED") return { kind: "live", html: "Stopped before it finished." };
  if (r.status === "ERROR" && r.score == null) return { kind: "kill", html: `The run errored before it was scored${run?.error ? `: ${esc(trunc(run.error, 220))}` : "."}` };
  const st = r.stages || [];
  if (r.killed_by?.length) {
    const ks = st.find((x) => x.name === r.killed_stage);
    const later = st.filter((x) => x.skipped).length;
    const items = r.killed_by.map((id) => { const d = checkText(r.task, id); return `<li><b>${esc(id)}</b>${d ? ` · ${esc(trunc(d, 260))}` : ""}</li>`; }).join("");
    return { kind: "kill", html: `Killed in ${esc(stageShort(r.killed_stage || ""))} by a deal-killer, which zeroes the stage${later ? ` and leaves the ${later} later stage${later === 1 ? "" : "s"} ungraded` : ""}.${ks?.ungated != null ? ` Without it, ${esc(stageShort(ks.name))} would have scored ${pct(ks.ungated, 0)}.` : ""}<ul>${items}</ul>` };
  }
  const graded = st.filter((x) => x.reward != null && !x.skipped);
  const worst = graded.reduce((a, b) => (b.reward < a.reward ? b : a), graded[0]);
  const fails = r.fails || {};
  const parts = [];
  if (worst) parts.push(`No deal-killer. Weakest stage: ${esc(stageShort(worst.name))} at ${pct(worst.reward, 0)}.`);
  if (+fails["2"] || +fails["3"]) parts.push(`${+fails["2"] || 0} major and ${+fails["3"] || 0} cosmetic check${(+fails["3"] || 0) === 1 ? "" : "s"} failed.`);
  return { kind: "ok", html: parts.join(" ") || "No deal-killer and no failed checks." };
}

function popupRow(r) {
  const why = whyText(r);
  const first = (r.stages || []).find((x) => x.killed) || (r.stages || []).reduce((a, b) => (b.reward != null && (a.reward == null || b.reward < a.reward) ? b : a), (r.stages || [])[0] || {});
  const href = `#/run/${encodeURIComponent(r.run)}/${encodeURIComponent(r.task)}${first?.name ? `/${encodeURIComponent(first.name)}/checks` : ""}`;
  const cells = (r.stages || []).map((x) => {
    if (x.skipped) return `<span class="pr-cell skip" title="${esc(stageLabel(x.name))}: not graded">${esc(stageShort(x.name))}<i>skip</i></span>`;
    if (x.reward == null) return `<span class="pr-cell skip" title="${esc(stageLabel(x.name))}: not graded yet">${esc(stageShort(x.name))}<i>—</i></span>`;
    return `<span class="pr-cell" style="background:${heat(x.reward)};color:${heatText(x.reward)}" title="${esc(stageLabel(x.name))}: ${pct(x.reward, 0)}${x.killed ? ", killed" : ""}">${esc(stageShort(x.name))}<i>${x.killed ? "✕ " : ""}${Math.round(x.reward * 100)}</i></span>`;
  }).join("");
  return `<li class="pr-row">
    <div class="pr-top">
      <span class="pr-score ${why.kind === "kill" ? "red" : ""}">${r.score == null ? "—" : pct(r.score, 0)}</span>
      <div class="pr-meta"><b>${esc(taskName(r.task).word)}</b><span>Run ${esc(r.short)} · ${esc(statusWord(r.status))} · ${esc(fmtShort(r.started_at))}</span></div>
      <a class="btn" href="${href}">Open run</a>
    </div>
    ${cells ? `<div class="pr-stages">${cells}</div>` : ""}
    <div class="pr-why"><span class="pr-k">Why</span><div>${why.html}</div></div>
  </li>`;
}

function openConfigPopup(key) {
  const f = state.ov;
  const known = new Set(knownTasks());
  const rows = (state.summary?.rows || [])
    .filter((r) => r.config === key && (f.task === "all" ? known.has(r.task) : r.task === f.task))
    .sort((a, b) => new Date(b.started_at) - new Date(a.started_at) || byTaskNum(a.task, b.task));
  if (!rows.length) return;
  const c = rows[0];
  let dlg = document.getElementById("cfg-popup");
  if (!dlg) {
    dlg = document.createElement("dialog");
    dlg.id = "cfg-popup";
    dlg.className = "popup";
    dlg.setAttribute("aria-labelledby", "cfg-popup-title");
    document.body.appendChild(dlg);
    dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.closest("[data-close]")) dlg.close(); else if (e.target.closest("a[href^='#/run/']")) dlg.close(); });
  }
  const paint = () => {
    const scored = rows.filter((r) => r.status === "FINISHED" && r.score != null);
    const killed = scored.filter((r) => r.killed_by?.length).length;
    const avg = scored.length ? scored.reduce((a, r) => a + r.score, 0) / scored.length : null;
    dlg.innerHTML = `
      <div class="popup-head">
        <div class="popup-title">${logoChip(c.provider, 28)}<div><h2 id="cfg-popup-title">${esc(c.model_name || prettyModel(c.model))}</h2>
          <p>${esc([c.variant, shortAgent(c.agent), f.task === "all" ? "all tasks" : taskName(f.task).word].filter(Boolean).join(" · "))}</p></div></div>
        <button class="icon-btn" data-close aria-label="Close">✕</button>
      </div>
      <p class="popup-sub">${runsWord(rows.length)}${avg != null ? ` · mean score ${pct(avg, 0)}` : ""}${scored.length ? ` · ${killed} of ${scored.length} hit a deal-killer` : ""}. Open a run to read every failed check and the agent's trace.</p>
      <ul class="pr-list">${rows.map(popupRow).join("")}</ul>
      <div class="popup-foot"><button class="btn" id="cfg-focus">${f.focus === key ? "Clear focus" : "Focus the charts on this configuration"}</button></div>`;
    dlg.querySelector("#cfg-focus").onclick = () => { dlg.close(); toggleFocus(key); };
  };
  paint();
  hideTip();
  if (!dlg.open) dlg.showModal();
  if (!state.tasks) ensureTasks().then(() => { if (dlg.open) paint(); });
}

function toggleFocus(key) {
  state.ov.focus = state.ov.focus === key ? null : key;
  paintIndex(true);
}

function defineOverviewCards(rows, configs) {
  const f = state.ov;
  const mode = f.agg;
  const W = AGG_WORD[mode];
  const dim = (c) => !inFocus(c);
  const providers = [...new Set(configs.map((c) => c.provider))].sort((a, b) => (a === "Oracle") - (b === "Oracle") || a.localeCompare(b));
  const mixNote = f.task === "all" ? " · Mixes tasks; pick one task for a fair comparison" : "";
  const agentOf = (c) => shortAgent(c.agent);


  const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;

  /* --- AE-bench Score: the full-width leaderboard, one bar per configuration ---
     fresh, resume and specialized are separate entries. On one task an entry scores its mean/best/latest run;
     with "All tasks" it is the average of its per-task scores over the tasks it finished: tasks are averaged,
     context modes never are. */
  defineCard("index", {
    title: "AE-bench Score",
    size: "wide hero",
    build: () => {
      const multi = f.task === "all";
      const taskSet = [...new Set(rows.map((r) => r.task))].sort(byTaskNum);
      const list = configs.map((c) => {
        const tasks = taskSet.map((t) => ({ t, v: agg(c.rows.filter((r) => r.task === t), (r) => r.score, mode).v })).filter((x) => x.v != null);
        return tasks.length ? { c, tasks, v: mean(tasks.map((x) => x.v)), runs: c.rows.length } : null;
      }).filter(Boolean).sort((a, b) => b.v - a.v);
      const uneven = multi && list.some((x) => x.tasks.length !== taskSet.length);
      return {
        title: ["AE-bench Score", multi ? null : taskName(f.task).word, f.mode === "all" ? null : modeWord(f.mode)].filter(Boolean).join(" · "),
        sub: multi
          ? `Each configuration's task scores averaged over the tasks it finished · Higher is better`
          : `${W} score on ${esc(taskName(f.task).word)} per agent configuration · Higher is better`,
        note: uneven ? `Not every configuration has finished all ${taskSet.length} tasks; each averages the tasks it has. Hover a bar to see which, or pick one task for a like-for-like comparison.` : "",
        draw: (host) => barChart(host, {
          aria: "AE-bench score by configuration", big: true, height: 300, barMax: 92, barFrac: 0.5, labelMax: 30,
          max: 1, ticks: [0, 0.25, 0.5, 0.75, 1], fmt: num1, valCompact: (v) => String(Math.round(v * 100)),
          items: list.map(({ c, tasks, v, runs }) => ({
            key: c.key, label: c.label, line1: c.modelName, line2: f.mode === "all" ? c.variant : undefined, logo: c.provider,
            color: providerColor(c.provider), dim: dim(c), value: v,
            tip: {
              title: c.label,
              rows: [{ value: pct(v), label: "AE-bench score", color: providerColor(c.provider) || INK },
                ...(multi ? tasks.map((x) => ({ value: pct(x.v), label: taskName(x.t).word })) : [])],
              note: multi ? `Average of ${tasks.length} of ${taskSet.length} task${taskSet.length === 1 ? "" : "s"} · ${runsWord(runs)}` : runsWord(runs),
            },
          })),
          onClick: (it) => openConfigPopup(it.key),
        }),
        table: multi
          ? { cols: [{ label: "Rank", num: true }, { label: "Configuration" }, ...taskSet.map((t) => ({ label: taskName(t).word, num: true })), { label: "Runs", num: true }, { label: "AE-bench score", num: true }],
              rows: list.map((x, i) => [i + 1, x.c.label, ...taskSet.map((t) => { const y = x.tasks.find((z) => z.t === t); return y ? pct(y.v) : "—"; }), x.runs, pct(x.v)]) }
          : { cols: [{ label: "Rank", num: true }, { label: "Configuration" }, { label: "Runs", num: true }, { label: "AE-bench score", num: true }],
              rows: list.map((x, i) => [i + 1, x.c.label, x.runs, pct(x.v)]) },
      };
    },
  });

  /* The two small cards share the leaderboard's grain: one bar per configuration, so fresh, resume and
     specialized stay separate entries. */
  const mLabel = (name) => (name === "Oracle" ? "Oracle (reference)" : name);
  const perCfg = (vals) => vals.map((x) => ({ name: x.c.label, provider: x.c.provider, c: x.c, items: [x], runs: x.c.rows.length }));
  const mIdent = (g) => ({
    key: g.c.key, label: g.c.label, line1: g.c.modelName, line2: f.mode === "all" ? g.c.variant : undefined, logo: g.provider,
    color: providerColor(g.provider), texture: g.provider === "Oracle", dim: dim(g.c),
  });
  const avgNote = (g) => runsWord(g.runs);
  const cfgRows = () => [];

  /* --- agent time per task --- */
  defineCard("time", {
    title: "Agent Time per Task",
    size: "half",
    build: () => {
      const per = configs.map((c) => ({ c, a: agg(c.rows, (r) => r.duration, mode, false) })).filter((x) => x.a.v != null);
      const list = perCfg(per).map((g) => ({ g, v: mean(g.items.map((x) => x.a.v)) })).sort((a, b) => a.v - b.v);
      return {
        sub: `${W} agent wall-clock time (minutes) per task · Lower is better`,
        legend: oracleLegend(providers),
        draw: (host) => barChart(host, {
          aria: "Agent time per task by model",
          fmt: (m) => m.toFixed(1), valCompact: (m) => String(Math.round(m)), yFmt: (t) => `${+t.toFixed(1)} min`,
          items: list.map(({ g, v }) => ({
            ...mIdent(g), value: v / 60,
            tip: { title: mLabel(g.name), rows: [{ value: secs(v), label: `${W.toLowerCase()} agent time`, color: providerColor(g.provider) || INK }, ...cfgRows(g, (x) => -x.a.v, (n) => secs(-n))], note: avgNote(g) },
          })),
          onClick: (it) => openConfigPopup(it.key),
        }),
        table: { cols: [{ label: "Model" }, { label: "Configurations", num: true }, { label: "Runs", num: true }, { label: "Agent time", num: true }],
          rows: list.map(({ g, v }) => [mLabel(g.name), g.items.length, g.runs, secs(v)]) },
      };
    },
  });

  /* --- cost per task, segmented by stage --- */
  defineCard("cost", {
    title: "Cost per Task",
    size: "half",
    build: () => {
      const nStages = Math.max(1, ...rows.map((r) => r.stages.length));
      const colors = stageColors(nStages);
      const per = [];
      const noCost = [];
      configs.forEach((c) => {
        const withCost = c.rows.filter((r) => r.cost != null);
        if (!withCost.length) { if (c.provider !== "Oracle") noCost.push(c); return; }
        let segs;
        if (mode === "mean") {
          segs = Array.from({ length: nStages }, (_, i) => {
            const v = withCost.map((r) => r.stages[i]?.cost).filter((x) => x != null);
            return v.length ? v.reduce((a, b) => a + b, 0) / withCost.length : 0;
          });
        } else {
          const pick = agg(withCost, (r) => r.cost, mode, false).row;
          segs = Array.from({ length: nStages }, (_, i) => pick.stages[i]?.cost || 0);
        }
        per.push({ c, segs, total: segs.reduce((a, b) => a + b, 0) });
      });
      const list = perCfg(per).map((g) => {
        const segs = Array.from({ length: nStages }, (_, i) => mean(g.items.map((x) => x.segs[i])));
        return { g, segs, total: segs.reduce((a, b) => a + b, 0) };
      }).sort((a, b) => a.total - b.total);
      const charted = new Set(list.map((x) => modelOfCfg(x.g.c)));
      const missingModels = [...new Set(noCost.map(modelOfCfg))].filter((m) => !charted.has(m));
      const partial = noCost.filter((c) => charted.has(modelOfCfg(c))).map((c) => c.label);
      const notes = [];
      if (missingModels.length) notes.push(`Cost not reported for ${missingModels.join(", ")}: the agent harness doesn't record spend.`);
      if (partial.length) notes.push(`No cost data for ${partial.join(", ")}.`);
      return {
        sub: `${W} agent spend (USD) per task · Segmented by stage · Lower is better`,
        legend: colors.map((col, i) => legendItem(`background:${col}`, `S${i + 1}`)).join(""),
        note: notes.join(" "),
        draw: (host) => barChart(host, {
          aria: "Agent cost per task by model, segmented by stage",
          fmt: money,
          items: list.map(({ g, segs, total }) => ({
            ...mIdent(g), color: undefined, texture: false,
            segments: segs.map((v, i) => ({ value: v, color: colors[i] })),
            tip: { title: mLabel(g.name), rows: [{ value: money(total), label: `${W.toLowerCase()} per task`, color: INK },
              ...segs.map((v, i) => ({ value: money(v), label: `stage ${i + 1}`, color: colors[i] })).filter((_, i) => segs[i] > 0)], note: avgNote(g) },
          })),
          onClick: (it) => openConfigPopup(it.key),
        }),
        table: { cols: [{ label: "Model" }, { label: "Configurations", num: true }, { label: "Total", num: true }, ...colors.map((_, i) => ({ label: `S${i + 1}`, num: true }))],
          rows: list.map(({ g, total, segs }) => [mLabel(g.name), g.items.length, money(total), ...segs.map(money)]) },
      };
    },
  });

  /* --- score vs spend frontier --- */
  const X_MEASURES = {
    cost: { get: (r) => r.cost, fmt: money, tick: (t) => "$" + (t >= 1 ? String(+t.toFixed(0)) : String(+t.toPrecision(1))), title: "Cost per Task (USD)", word: "cost" },
    time: { get: (r) => r.duration, fmt: secs, title: "Agent Time per Task", word: "agent time" },
    tokens: { get: (r) => r.tokens, fmt: kTok, title: "Tokens per Task", word: "tokens" },
  };
  defineCard("frontier", {
    title: "Score vs. Cost",
    size: "wide",
    tabs: [["cost", "Cost per task"], ["time", "Agent time per task"], ["tokens", "Tokens per task"]],
    build: (tab) => {
      const m = X_MEASURES[tab];
      const pts = [];
      const missing = [];
      configs.forEach((c) => {
        const x = agg(c.rows, m.get, mode, false);
        const yv = agg(c.rows, (r) => r.score, mode);
        if (x.v == null) { if (c.provider !== "Oracle") missing.push(c.label); return; }
        pts.push({ key: c.key, x: x.v, y: yv.v, label: c.label, logo: c.provider, color: providerColor(c.provider), texture: c.provider === "Oracle", dim: dim(c),
          tip: { title: c.label, rows: [{ value: pct(yv.v), label: `${W.toLowerCase()} score`, color: providerColor(c.provider) || INK }, { value: m.fmt(x.v), label: `${W.toLowerCase()} ${m.word}` }], note: `${runsWord(c.rows.length)} · ${agentOf(c)}` } });
      });
      return {
        title: `Score vs. ${tab === "cost" ? "Cost" : tab === "time" ? "Agent Time" : "Tokens"} per Task`,
        sub: `${W} score against ${W.toLowerCase()} ${m.word} per task, one dot per agent configuration${mixNote}`,
        legend: `<div class="legend-row">${legendItem("", "Most attractive quadrant", "wash")}${legendItem("", "Pareto line", "line")}</div>` +
          `<div class="legend-row">${[...new Set(pts.map((p) => p.logo))].map((pv) => pv === "Oracle"
            ? `<span><i class="hatch"></i>Oracle (reference)</span>`
            : `<span><i class="dot" style="background:${providerColor(pv)}"></i>${esc(pv)}</span>`).join("")}</div>`,
        note: missing.length ? `Not plotted (no ${m.word} recorded): ${missing.join(", ")}.` : "",
        draw: (host) => scatterChart(host, {
          aria: `Score against ${m.word}`, points: pts, xFmt: m.fmt, xTick: m.tick, xTitle: m.title, yTitle: "AE-bench Score", quadrant: true, pareto: true,
          onClick: (p) => openConfigPopup(p.key),
        }),
        table: { cols: [{ label: "Configuration" }, { label: "Score", num: true }, { label: m.title, num: true }, { label: "Runs", num: true }],
          rows: [...pts].sort((a, b) => b.y - a.y).map((p) => [p.label, pct(p.y), m.fmt(p.x), configs.find((c) => c.key === p.key).rows.length]) },
      };
    },
  });

  /* --- stage matrix --- */
  defineCard("stages", {
    title: "Stage by Stage",
    size: "wide",
    tabs: [["reward", "Reward per stage"], ["survival", "Still alive after stage"]],
    build: (tab) => {
      const taskList = f.task === "all" ? [...new Set(rows.map((r) => r.task))].sort(byTaskNum) : [f.task];
      const blocks = taskList.map((task) => {
        const names = (state.summary.stage_names[task] || []).length ? state.summary.stage_names[task]
          : [...new Set(rows.filter((r) => r.task === task).flatMap((r) => r.stages.map((x) => x.name)))].sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
        const cfgs = byConfig(rows.filter((r) => r.task === task))
          .map((c) => ({ c, s: agg(c.rows, (r) => r.score, mode).v }))
          .sort((a, b) => b.s - a.s);
        return {
          task,
          title: taskList.length > 1 ? taskName(task).word : "",
          cols: names.map(stageShort),
          names,
          rows: cfgs.map(({ c }) => {
            const runsUsed = mode === "mean" ? c.rows : [agg(c.rows, (r) => r.score, mode).row].filter(Boolean);
            return {
              key: c.key, label: c.label, provider: c.provider, dim: dim(c),
              cells: names.map((n, i) => {
                const st = runsUsed.map((r) => ({ r, s: r.stages.find((x) => x.name === n) })).filter((x) => x.s);
                const killedHere = st.filter((x) => x.s.killed);
                if (!st.length) return { v: null, text: "—", tip: { title: `${c.label} · ${stageLabel(n)}`, rows: [], note: "No run reached this stage." } };
                if (tab === "survival") {
                  const alive = runsUsed.filter((r) => !r.stages.slice(0, i + 1).some((x) => x.killed)).length;
                  const v = alive / runsUsed.length;
                  return { v, text: pct(v, 0), kill: killedHere.length > 0,
                    tip: { title: `${c.label} · ${stageLabel(n)}`, rows: [{ value: pct(v, 0), label: "still alive" }],
                      note: `${alive} of ${runsWord(runsUsed.length)}${killedHere.length ? ` · killed here by ${killedHere.map((x) => x.s.killed_by.join(", ")).join("; ")}` : ""}` } };
                }
                if (st.every((x) => x.s.skipped)) {
                  return { v: null, text: "skip", tip: { title: `${c.label} · ${stageLabel(n)}`, rows: [], note: "Not graded: the deal was killed in an earlier stage." } };
                }
                const vals = st.map((x) => x.s.reward ?? 0);
                const v = vals.reduce((a, b) => a + b, 0) / vals.length;
                return { v, text: num1(v), kill: killedHere.length > 0,
                  tip: { title: `${c.label} · ${stageLabel(n)}`, rows: [{ value: pct(v), label: mode === "mean" ? "mean reward" : "reward" }],
                    note: `${runsWord(st.length)}${killedHere.length ? ` · ${killedHere.length} killed here by ${killedHere.map((x) => x.s.killed_by.join(", ")).join("; ")}` : ""}` } };
              }),
            };
          }),
        };
      });
      return {
        sub: tab === "reward"
          ? `${W} reward on each stage, 0 to 100 · A killed stage scores 0 and later stages aren't graded`
          : `Share of runs with no deal-killer so far · Shows where runs die`,
        legend: `<span class="heat-scale"><span>0</span><b style="background:linear-gradient(90deg, ${[0, 0.2, 0.4, 0.6, 0.8, 1].map(heat).join(",")})"></b><span>100 · darker cells lost more</span></span>${legendItem("", "A run was killed at this stage", "kx").replace('<i class="kx" style="">', '<i class="kx">✕')}`,
        draw: (host) => heatTable(host, blocks),
        table: {
          cols: [{ label: "Task" }, { label: "Configuration" }, ...Array.from({ length: Math.max(0, ...blocks.map((b) => b.cols.length)) }, (_, i) => ({ label: `S${i + 1}`, num: true }))],
          rows: blocks.flatMap((b) => b.rows.map((r) => [taskName(b.task).word, r.label, ...r.cells.map((c) => (c.v == null ? c.text : c.text + (c.kill ? " ✕" : "")))])),
        },
      };
    },
  });
}

function runsTable() {
  const f = state.ov;
  const rowOfRun = new Map((state.summary?.rows || []).map((r) => [r.run, r]));
  const list = state.runs.filter((r) => {
    if (!r.model) return false;   // oracle reference runs
    if (f.task !== "all" && !(r.tasks || []).includes(f.task)) return false;
    if (f.task === "all" && (r.tasks || []).length && (r.tasks || []).every(isHiddenTask)) return false;
    if (f.focus) { const sr = rowOfRun.get(r.id); if (!sr || !rowInFocus(sr)) return false; }
    return true;
  });
  const scoreOf = new Map((state.summary?.rows || []).filter((r) => f.task === "all" || r.task === f.task).map((r) => [r.run, r.score]));
  return `<table>
    <thead><tr>
      <th scope="col">Run</th><th scope="col">Model</th><th scope="col" class="hide-sm">Agent</th>
      <th scope="col">Status</th><th scope="col" class="c-num">${f.task === "all" ? "Score" : "Score"}</th><th scope="col" class="hide-sm">Started</th>
    </tr></thead>
    <tbody id="runs-body">${list.map((r) => {
      const fail = r.status === "ERROR";
      const live = r.status === "IN_PROGRESS";
      const sc = f.task !== "all" && scoreOf.has(r.id) ? pct(scoreOf.get(r.id)) : score100(r.score);
      return `<tr class="row ${fail ? "fail" : ""}" data-id="${esc(r.id)}" tabindex="0">
        <td class="c-id">${esc(r.short)}</td>
        <td class="c-main"><span class="mname">${logoChip(providerOfRun(r), 20)}<span>${esc(prettyModel(r.model))}</span></span>${r.label ? `<span class="c-sub">${esc(r.label)}</span>` : ""}</td>
        <td class="c-meta hide-sm">${esc(shortAgent(r.agent))}</td>
        <td class="c-meta ${fail ? "red" : ""}">${live ? "● " : ""}${esc(statusWord(r.status))}${live && r.total_tasks ? `<span class="c-sub">${r.finished_tasks} of ${r.total_tasks} tasks</span>` : ""}</td>
        <td class="c-meta c-num ${fail ? "red" : ""}">${sc}</td>
        <td class="c-meta hide-sm">${fmtShort(r.started_at)}</td>
      </tr>`;
    }).join("") || `<tr><td colspan="6" class="empty">No runs on this task yet. Pick another task above.</td></tr>`}</tbody>
  </table>`;
}

/* ============================================================ RUN */

async function renderRun(id, taskId, stageName, tab) {
  let detail = state.runCache.get(id);
  if (!detail) {
    const meta = state.runs.find((r) => r.id === id || r.short === id);
    app.innerHTML = topBar("runs") +
      stateBlock("Fetching run outputs", `<span class="blink">Reading this run's stages, traces and grading reports</span>`);
    try {
      [detail] = await Promise.all([api(`/api/runs/${encodeURIComponent(id)}`), state.summary ? null : loadSummary()]);
      state.runCache.set(id, detail);
    } catch (e) {
      app.innerHTML = topBar("runs") +
        stateBlock("Couldn't fetch this run", `Valkyrie returned: <code>${esc(e.message)}</code>. Check <code>valk whoami</code>, then try again.`,
          `<button class="btn" id="retry">Try again</button> <a class="btn" href="#/">Back to runs</a>`) + foot();
      app.querySelector("#retry").onclick = () => route();
      return;
    }
  }
  if (!state.summary) await loadSummary();
  paintRun(detail, taskId, stageName, tab);
  if (detail.run.status === "IN_PROGRESS") {
    every(30000, async () => {
      if (document.hidden) return;
      try {
        const fresh = await api(`/api/runs/${detail.run.id}?refresh=1`);
        state.runCache.set(id, fresh);
        [...state.traceCache.keys()].filter((k) => k.startsWith(detail.run.id)).forEach((k) => state.traceCache.delete(k));
        const cur = location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
        paintRun(fresh, cur[2], cur[3], cur[4], true);
      } catch { /* keep the last good copy */ }
    });
  }
}

const runMeta = () => topBar("runs");

function runFacts(detail) {
  const r = detail.run;
  return [
    `Run ${r.short}`,
    shortAgent(r.agent),
    (detail.dataset_version || r.dataset || "").replace(/^[^/]+\//, ""),
    detail.context_mode ? `${detail.context_mode} context` : r.label,
    fmtStamp(r.started_at),
    fmtDuration(r.started_at, r.finished_at),
  ].filter(Boolean).map(esc).join(" · ");
}

function paintRun(detail, taskId, stageName, tab, isPoll) {
  const run = detail.run;
  const tasks = detail.tasks || [];
  const task = tasks.find((t) => t.id === taskId) || tasks[0];
  const keepScroll = isPoll ? window.scrollY : 0;
  state.cardDefs.clear();

  if (!task) {
    app.innerHTML = runMeta(detail) + stateBlock("No task output yet",
      run.status === "IN_PROGRESS" ? "This run hasn't written any output yet. The page checks again every 30 seconds." : "Valkyrie has no task output for this run.") + foot();
    return;
  }
  if (!task.stages.length) {
    const why = task.error
      ? `Valkyrie reports: <code>${esc(task.error)}</code>${task.failure_category ? ` (category: ${esc(task.failure_category)})` : ""}. The run failed before any stage wrote output, so there are no checks or traces to show.`
      : run.status === "IN_PROGRESS" ? "This task hasn't written any stage output yet. The page checks again every 30 seconds." : "This task has no stage output.";
    app.innerHTML = runMeta(detail) + stateBlock(`${task.id} · ${statusWord(task.status || run.status)}`, why, `<a class="btn" href="#/">Back to runs</a>`) + foot();
    return;
  }

  const stages = task.stages;
  const names = (state.summary?.stage_names?.[task.id] || []).length ? state.summary.stage_names[task.id] : stages.map((s) => s.name);
  const current = { stage: stages.find((s) => s.name === stageName) || firstInteresting(stages), tab: ["checks", "trace", "artifacts", "brief"].includes(tab) ? tab : "checks" };
  const tn = taskName(task.id);
  const myRow = (state.summary?.rows || []).find((r) => r.run === run.id && r.task === task.id);

  const select = (name, t = current.tab) => {
    const s = stages.find((x) => x.name === name);
    if (!s) return;
    current.stage = s;
    current.tab = t;
    setHash(["run", run.id, task.id, s.name, t]);
    paintRuler();
    renderCard("stagebars");
    paintStage(detail, task, s, t, (nt) => select(current.stage.name, nt));
  };

  defineRunCards(run, task, stages, names, current, select, myRow);

  app.innerHTML =
    runMeta(detail) +
    (tasks.length > 1 ? `<div class="tabs page-tabs" role="tablist">${tasks.map((t) => `<button class="tab" role="tab" aria-selected="${t.id === task.id}" data-task="${esc(t.id)}">${esc(t.id)}</button>`).join("")}</div>` : "") +
    `<section class="section">
       <div class="sec-head"><div>
         <a class="crumb" href="#/">← All runs</a>
         <h1 class="sec-title">${esc(tn.word)}${myRow ? (myRow.survived ? ` <span class="pill">Survived</span>` : ` <span class="pill pill-red">Killed in ${esc(stageLabel(myRow.killed_stage || ""))}</span>`) : ""}</h1>
         <div class="facts">${runFacts(detail)}</div>
         <p class="sec-sub">${esc(prettyModel(run.model))} on ${esc(taskName(task.id).word)}: score <b>${myRow?.score != null ? pct(myRow.score) : score100(run.score)}</b>${myRow ? (myRow.survived ? ", survived every stage" : `, killed in ${esc(stageLabel(myRow.killed_stage || ""))} by ${esc(myRow.killed_by.join(", "))}`) : ""}. Pick a stage to see its checks, trace and files.</p>
       </div></div>
       <div class="cards" style="margin-top:24px">${cardSlot("stagebars")}${cardSlot("peers")}</div>
     </section>
     <section class="section tight">
       <h2 class="panel-title" style="margin-bottom:12px">Stages</h2>
       <div class="pills" id="ruler" role="tablist" aria-label="Stages"></div>
       <div class="split panel" id="stage-split"></div>
     </section>` + foot();

  app.querySelectorAll("[data-task]").forEach((b) => (b.onclick = () => { setHash(["run", run.id, b.dataset.task]); paintRun(detail, b.dataset.task); }));

  function paintRuler() {
    const ruler = document.getElementById("ruler");
    ruler.innerHTML = names.map((n) => {
      const s = stages.find((x) => x.name === n);
      const sc = !s ? "not run" : s.skipped ? "skipped" : s.killed_by?.length ? "killed" : s.reward == null ? "ungraded" : pct(s.reward, 0);
      return `<button ${s ? "" : "disabled"} data-stage="${esc(n)}" aria-pressed="${current.stage?.name === n}"><span>${esc(stageLabel(n))}</span><span class="r-score">${esc(sc)}</span></button>`;
    }).join("");
    ruler.querySelectorAll("button[data-stage]:not([disabled])").forEach((b) => (b.onclick = () => select(b.dataset.stage)));
  }
  paintRuler();
  renderAllCards();
  watchCards();
  if (current.stage) {
    setHash(["run", run.id, task.id, current.stage.name, current.tab]);
    paintStage(detail, task, current.stage, current.tab, (nt) => select(current.stage.name, nt));
  }
  if (isPoll) window.scrollTo(0, keepScroll);
}

function firstInteresting(stages) {
  return stages.find((s) => s.killed_by?.length && !s.skipped) || stages.find((s) => s.reward != null && s.reward < 1 && !s.skipped) || stages[0];
}

function defineRunCards(run, task, stages, names, current, select, myRow) {
  const MEASURES = {
    reward: { fmt: (v) => pct(v, 0), word: "reward" },
    cost: { fmt: money, word: "agent cost", get: (s) => s.metrics?.cost },
    time: { fmt: secs, word: "agent time", get: (s) => s.metrics?.duration },
    tokens: { fmt: kTok, word: "tokens", get: (s) => (s.metrics?.input_tokens ?? 0) + (s.metrics?.output_tokens ?? 0) || null },
  };
  const runColor = providerColor(providerOfRun(run)) || INK;
  defineCard("stagebars", {
    title: "Stage Reward",
    size: "two",
    tabs: [["reward", "Reward"], ["cost", "Agent cost"], ["time", "Agent time"], ["tokens", "Tokens"]],
    build: (tab) => {
      const m = MEASURES[tab];
      const items = names.map((n) => {
        const s = stages.find((x) => x.name === n);
        const base = { key: n, label: stageLabel(n), sel: current.stage?.name === n, color: runColor };
        if (!s) return { ...base, valueText: "", tip: { title: stageLabel(n), rows: [], note: "This stage hasn't run." } };
        const killed = !!s.killed_by?.length && !s.skipped;
        if (tab === "reward") {
          if (s.skipped) return { ...base, mark: "skip", valueText: "skip", tip: { title: stageLabel(n), rows: [], note: `Not graded: killed in ${stageLabel(s.killed_in_stage || "")}. ${s.metrics?.cost ? `The agent still ran (${money(s.metrics.cost)}).` : ""}` } };
          if (killed) return { ...base, mark: "kill", valueText: "killed", ghost: s.ungated_reward, tip: { title: stageLabel(n), rows: [{ value: "0%", label: "reward" }, ...(s.ungated_reward != null ? [{ value: pct(s.ungated_reward), label: "without the kill" }] : [])], note: `Killed by ${s.killed_by.join(", ")}` } };
          if (s.reward == null) return { ...base, valueText: "n/a", tip: { title: stageLabel(n), rows: [], note: s.verifier_error || "Not graded." } };
          const fails = (s.checks || []).filter((c) => c.verdict === "FAIL").length;
          return { ...base, value: s.reward, tip: { title: stageLabel(n), rows: [{ value: pct(s.reward), label: "reward", color: runColor }], note: `${fails} of ${(s.checks || []).length} checks failed` } };
        }
        const v = m.get(s);
        return { ...base, value: v, valueText: v == null ? "n/a" : undefined, dim: s.skipped,
          tip: { title: stageLabel(n), rows: [{ value: m.fmt(v), label: m.word, color: runColor }], note: s.skipped ? "Spent after the deal was already killed." : "" } };
      });
      const anyKill = stages.some((s) => s.killed_by?.length && !s.skipped);
      return {
        title: tab === "reward" ? "Stage Reward" : tab === "cost" ? "Agent Cost per Stage" : tab === "time" ? "Agent Time per Stage" : "Tokens per Stage",
        sub: tab === "reward" ? "Weighted share of checks passed in each stage · Higher is better · Click a bar to open that stage" : `${m.word[0].toUpperCase() + m.word.slice(1)} for each stage · Lower is better`,
        legend: tab === "reward" && anyKill
          ? `<span><i class="kx-line">✕</i>Killed by a tier 1 check</span>${legendItem("", "Score without the kill", "wash")}${legendItem("", "Skipped after the kill", "hatch")}`
          : "",
        draw: (host) => barChart(host, {
          aria: `${m.word} per stage`, height: 190,
          ...(tab === "reward" ? { max: 1, ticks: [0, 0.25, 0.5, 0.75, 1], yFmt: (t) => `${t * 100}%` } : {}),
          fmt: m.fmt, items,
          onClick: (it) => select(it.key),
        }),
        table: { cols: [{ label: "Stage" }, { label: "Reward", num: true }, { label: "Agent cost", num: true }, { label: "Agent time", num: true }, { label: "Tokens", num: true }, { label: "Status" }],
          rows: names.map((n) => { const s = stages.find((x) => x.name === n); if (!s) return [stageLabel(n), "—", "—", "—", "—", "not run"];
            return [stageLabel(n), pct(s.reward), money(MEASURES.cost.get(s)), secs(MEASURES.time.get(s)), kTok(MEASURES.tokens.get(s)), s.skipped ? "skipped" : s.killed_by?.length ? `killed by ${s.killed_by.join(", ")}` : s.status || "—"]; }) },
      };
    },
  });

  defineCard("peers", {
    title: "Against Other Runs",
    build: () => {
      const peers = (state.summary?.rows || []).filter((r) => r.task === task.id && r.status === "FINISHED" && r.score != null && (r.provider !== "Oracle" || r.run === run.id))
        .sort((a, b) => b.score - a.score);
      return {
        sub: `Score of every finished run on ${esc(taskName(task.id).word)} · This run in full color`,
        legend: oracleLegend([...new Set(peers.map((p) => p.provider))]),
        draw: (host) => barChart(host, {
          aria: "Score of this run against other runs on the same task", height: 190, labelMax: 30, selLabel: "This run",
          max: 1, ticks: [0, 0.5, 1], fmt: num1, valCompact: (v) => String(Math.round(v * 100)), yFmt: (t) => `${t * 100}%`,
          empty: "No other finished runs on this task yet.",
          items: peers.map((p) => ({
            key: p.run, label: `${p.config_label} · ${p.short.slice(0, 4)}`, logo: p.provider, value: p.score, color: providerColor(p.provider), texture: p.provider === "Oracle",
            dim: p.run !== run.id, sel: p.run === run.id,
            tip: { title: p.config_label, rows: [{ value: pct(p.score), label: "score", color: providerColor(p.provider) || INK }], note: `Run ${p.short} · ${p.dataset_version || ""}${p.survived ? "" : ` · killed by ${p.killed_by.join(", ")}`}` },
          })),
          onClick: (it) => { if (it.key !== run.id) location.hash = `#/run/${it.key}`; },
        }),
        table: { cols: [{ label: "Run" }, { label: "Configuration" }, { label: "Dataset" }, { label: "Score", num: true }],
          rows: peers.map((p) => [p.short + (p.run === run.id ? " (this run)" : ""), p.config_label, p.dataset_version || "—", pct(p.score)]) },
      };
    },
  });
}

/* ---------- stage panel ---------- */

function paintStage(detail, task, s, tab, onTab) {
  const host = document.getElementById("stage-split");
  if (!host || !s) return;
  const m = s.metrics || {};
  const checks = sortChecks(s.checks || []);
  const failed = checks.filter((c) => c.verdict === "FAIL").length;
  const killed = s.killed_by?.length && !s.skipped;
  const statusText = s.skipped ? `Skipped · ${s.skipped_reason?.replace(/_/g, " ") || ""}` : killed ? "Killed" : s.status ? s.status.replace(/_/g, " ") : "—";

  host.innerHTML = `
    <aside class="side">
      <div>
        <div class="label section-head">${esc(stageLabel(s.name))} · ${esc(statusText)}</div>
        <dl class="stat-lines label">
          <div><dt>Reward</dt><dd class="${killed || s.skipped ? "red" : ""}">${pct(s.reward)}</dd></div>
          ${s.ungated_reward != null && s.ungated_reward !== s.reward ? `<div><dt>Without kill</dt><dd>${pct(s.ungated_reward)}</dd></div>` : ""}
          ${s.corrected || s.grader_error && s.correction_note ? `<div><dt>${s.corrected ? "Corrected" : "Grader error"}</dt><dd>${s.corrected ? `${pct(s.original_reward)} → ${pct(s.reward)}. ` : ""}${esc(s.correction_note || "")}</dd></div>` : ""}
          ${killed ? `<div><dt>Killed by</dt><dd class="red">${esc(s.killed_by.join(", "))}</dd></div>` : ""}
          <div><dt>Checks failed</dt><dd class="${failed ? "red" : ""}">${failed} of ${checks.length}</dd></div>
          <div><dt>Agent cost</dt><dd>${money(m.cost)}</dd></div>
          <div><dt>Agent time</dt><dd>${m.duration != null ? `${Math.round(m.duration)} s` : "—"}</dd></div>
          <div><dt>Tokens in / out</dt><dd>${kTok(m.input_tokens)} / ${kTok(m.output_tokens)}</dd></div>
          ${s.agent_ok === false ? `<div><dt>Agent exit</dt><dd class="red">failed</dd></div>` : ""}
          ${s.verifier_error ? `<div><dt>Verifier</dt><dd class="red">${esc(s.verifier_error)}</dd></div>` : ""}
        </dl>
        ${s.skipped && m.cost ? `<p class="label red" style="margin:14px 0 0">The agent still ran this stage after the deal was killed.</p>` : ""}
      </div>
      ${sideText("CRM changes", s.crm_changes)}
      ${sideText("Ask log", s.colleagues)}
      ${sideText("Late messages", s.events)}
    </aside>
    <div class="table-wrap">
      <div class="tabs" role="tablist" aria-label="Stage views">
        ${[["checks", "Checks", checks.length], ["trace", "Trace", null], ["artifacts", "Artifacts", s.artifacts.length], ["brief", "Brief", null]].map(([k, l, n]) =>
          `<button class="tab" role="tab" data-tab="${k}" aria-selected="${tab === k}">${l}${n != null ? `<span class="n">${n}</span>` : ""}</button>`).join("")}
      </div>
      <div id="tab-body"></div>
    </div>`;

  host.querySelectorAll("[data-tab]").forEach((b) => (b.onclick = () => onTab(b.dataset.tab)));
  const body = host.querySelector("#tab-body");
  if (tab === "checks") paintChecks(body, checks, s);
  else if (tab === "trace") paintTrace(body, detail.run.id, task.id, s);
  else if (tab === "artifacts") paintArtifacts(body, detail.run.id, task.id, s);
  else paintBrief(body, s);
}

function sideText(title, text) {
  if (!text || /^\(no |^-?\s*$/.test(text.trim()) || /this stage has no/.test(text)) return "";
  return `<div><div class="label section-head">${esc(title)}</div><pre>${esc(text)}</pre></div>`;
}

function sortChecks(checks) {
  const rank = (c) => (c.confirmed_killer ? 0 : c.tier === 1 && c.verdict === "FAIL" ? 1 : c.verdict === "FAIL" ? 2 : 3);
  return checks.slice().sort((a, b) => rank(a) - rank(b) || (a.tier ?? 9) - (b.tier ?? 9) || String(a.id).localeCompare(String(b.id), undefined, { numeric: true }));
}

const kindWord = (k) => ({ code: "Code", rubric: "Rubric", killer: "Killer · code", "killer-judge": "Killer · judge" }[k] || "—");

function paintChecks(body, checks, s) {
  if (!checks.length) {
    body.innerHTML = `<p class="empty label">${s.skipped ? "This stage wasn't graded: the deal was killed in an earlier stage." : "No grading report for this stage."}</p>`;
    return;
  }
  body.innerHTML = `<table>
    <thead><tr><th scope="col">ID</th><th scope="col">Check</th><th scope="col" class="hide-sm">Kind</th><th scope="col">Tier</th><th scope="col">Verdict</th></tr></thead>
    <tbody>${checks.map((c, i) => {
      const fail = c.verdict === "FAIL";
      return `<tr class="row ${fail ? "fail" : ""}" data-i="${i}" tabindex="0" aria-expanded="false">
        <td class="c-id">${esc(c.id)}</td>
        <td class="c-desc">${esc(c.description || c.rationale || "—")}</td>
        <td class="c-meta hide-sm">${esc(kindWord(c.kind))}</td>
        <td class="c-meta">T${esc(c.tier ?? "?")}${c.weight ? `<span class="c-sub">× ${c.weight}</span>` : ""}</td>
        <td class="c-meta ${fail ? "verdict-fail" : "verdict-pass"}">${esc(c.verdict || "—")}${c.confirmed_killer ? '<span class="kill">Kill</span>' : ""}${c.split ? '<span class="c-sub">judges split</span>' : ""}</td>
      </tr>`;
    }).join("")}</tbody></table>`;
  body.querySelectorAll("tr.row").forEach((tr) => {
    const toggle = () => {
      const open = tr.classList.toggle("open");
      tr.setAttribute("aria-expanded", open);
      if (open) tr.insertAdjacentHTML("afterend", checkDetail(checks[+tr.dataset.i]));
      else if (tr.nextElementSibling?.classList.contains("detail")) tr.nextElementSibling.remove();
    };
    tr.onclick = toggle;
    tr.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } };
  });
}

function checkDetail(c) {
  const rows = [];
  if (c.rationale) rows.push(["Grader said", esc(c.rationale)]);
  if (c.quote) rows.push(["Offending line", `<blockquote>${esc(c.quote)}</blockquote>${c.file ? `<span class="c-sub">${esc(c.file)}</span>` : ""}`]);
  if (c.fail_if) rows.push([c.tier === 1 ? "Kill if" : "Fail if", esc(c.fail_if)]);
  if (c.per_judge?.length > 1) rows.push(["Judges", c.per_judge.map((p) => `<div><span class="tag ${p.verdict === "FAIL" ? "red" : ""}">${esc(p.judge)} · ${esc(p.verdict)}</span> ${esc(p.rationale || "")}</div>`).join("")]);
  if (c.facts?.length) rows.push(["Facts", c.facts.map((f) => `<span class="tag">${esc(f)}</span>`).join("")]);
  return `<tr class="detail"><td></td><td colspan="4"><dl>${rows.map(([k, v]) => `<dt class="label">${k}</dt><dd>${v}</dd>`).join("")}</dl></td></tr>`;
}

/* ---------- trace ---------- */

async function paintTrace(body, runId, taskId, s) {
  if (!s.has_trace) { body.innerHTML = `<p class="empty label">No trajectory was saved for this stage.</p>`; return; }
  const key = `${runId}|${taskId}|${s.name}`;
  let events = state.traceCache.get(key);
  if (!events) {
    body.innerHTML = `<p class="empty label blink">Reading trajectory</p>`;
    try {
      events = (await api(`/api/runs/${runId}/trace?task=${encodeURIComponent(taskId)}&stage=${encodeURIComponent(s.name)}`)).events;
      state.traceCache.set(key, events);
    } catch (e) {
      body.innerHTML = `<p class="empty label red">Couldn't read the trajectory: ${esc(e.message)}</p>`;
      return;
    }
  }
  const aeCount = events.filter((e) => e.kind === "tool" && e.tags?.length).length;
  const view = { mode: "all" };
  const render = () => {
    const list = events.filter((e) =>
      view.mode === "all" ? true :
      view.mode === "ae" ? e.kind === "tool" && e.tags?.length :
      view.mode === "words" ? e.kind === "text" || e.kind === "result" : e.kind !== "system");
    body.innerHTML = `
      <div class="trace-tools">
        ${[["all", `All ${events.length}`], ["steps", "Hide system"], ["ae", `AE tool calls ${aeCount}`], ["words", "Agent messages"]].map(([k, l]) =>
          `<button class="btn" data-mode="${k}" aria-pressed="${view.mode === k}">${l}</button>`).join("")}
        <button class="btn" id="expand-all">Show all outputs</button>
      </div>
      <ol class="trace">${list.map((e) => traceItem(e, events.indexOf(e) + 1)).join("") || `<li><span class="step"></span><div class="body muted label">Nothing to show for this filter.</div></li>`}</ol>`;
    body.querySelectorAll("[data-mode]").forEach((b) => (b.onclick = () => { view.mode = b.dataset.mode; render(); }));
    body.querySelector("#expand-all").onclick = (ev) => {
      const all = body.querySelectorAll(".trace details");
      const open = ![...all].every((d) => d.open);
      all.forEach((d) => (d.open = open));
      ev.target.textContent = open ? "Hide all outputs" : "Show all outputs";
    };
  };
  render();
}

function toolInput(e) {
  const i = e.input;
  if (!i) return "";
  if (typeof i.command === "string") return i.command;
  if (i.file_path && typeof i.content === "string") return `write ${i.file_path}\n\n${i.content}`;
  if (i.file_path && i.old_string != null) return `edit ${i.file_path}\n\n- ${i.old_string}\n+ ${i.new_string}`;
  if (i.file_path) return `${String(e.name).toLowerCase()} ${i.file_path}`;
  if (Array.isArray(i.changes)) return i.changes.map((c) => `${c.kind || "change"} ${c.path}`).join("\n");
  return JSON.stringify(i, null, 2);
}

function traceItem(e, n) {
  const step = `<span class="step">${pad(n)}</span>`;
  if (e.kind === "system") return `<li class="sys">${step}<div class="body"><span class="label muted">${esc(e.title)}</span> <span class="mono muted">${esc(e.text || "")}</span></div></li>`;
  if (e.kind === "text" || e.kind === "prompt") return `<li>${step}<div class="body"><div class="kind label">${e.kind === "prompt" ? "Prompt" : "Agent"}</div><div class="txt">${esc(e.text)}</div></div></li>`;
  if (e.kind === "thinking") return `<li>${step}<div class="body"><details><summary>Thinking · ${e.text.length} chars</summary><div class="think">${esc(e.text)}</div></details></div></li>`;
  if (e.kind === "result") {
    const bits = [e.title, e.turns != null ? `${e.turns} turns` : null, e.cost != null ? money(e.cost) : null, e.duration_ms != null ? `${Math.round(e.duration_ms / 1000)} s` : null, e.text && e.text.length < 160 ? e.text : null].filter(Boolean);
    return `<li class="sys">${step}<div class="body"><span class="label">End</span> <span class="mono muted">${esc(bits.join(" · "))}</span></div></li>`;
  }
  if (e.kind === "error") return `<li class="error">${step}<div class="body"><div class="kind label red">Error</div><pre>${esc(e.text)}</pre></div></li>`;
  if (e.kind === "tool") {
    const out = e.output == null ? null : String(e.output);
    const lines = out ? out.split("\n").length : 0;
    const tags = (e.tags || []).map((t) => `<span class="tag solid">${esc(t)}</span>`).join("");
    return `<li class="${e.error ? "error" : ""}">${step}<div class="body">
      <div class="kind"><span class="label">${esc(e.name || "tool")}</span>${tags}${e.error ? `<span class="tag red">${e.exit_code != null ? `exit ${esc(e.exit_code)}` : "error"}</span>` : ""}</div>
      <pre class="cmd ${e.error ? "err" : ""}">${esc(toolInput(e))}</pre>
      ${out != null ? `<details><summary>Output · ${lines} line${lines === 1 ? "" : "s"}</summary><pre>${esc(out)}</pre></details>` : `<div class="label muted" style="margin-top:6px">No output recorded</div>`}
    </div></li>`;
  }
  return `<li>${step}<div class="body"><pre class="muted">${esc(e.text || JSON.stringify(e))}</pre></div></li>`;
}

/* ---------- artifacts ---------- */

function paintArtifacts(body, runId, taskId, s) {
  if (!s.artifacts.length) { body.innerHTML = `<p class="empty label">No files were saved for this stage.</p>`; return; }
  const groups = new Map();
  s.artifacts.forEach((a) => { if (!groups.has(a.group)) groups.set(a.group, []); groups.get(a.group).push(a); });
  const order = ["Sent emails", "Deal plan", "Stage outputs", "Activity log", "Verifier", "Agent logs"];
  const pick = s.artifacts.find((a) => a.group === "Deal plan") || s.artifacts[0];
  body.innerHTML = `<div class="files">
    <nav aria-label="Files">${order.filter((g) => groups.has(g)).map((g) => `<div class="eyebrow label">${esc(g)}</div>${groups.get(g).map((a) =>
      `<button data-path="${esc(a.path)}" aria-pressed="false">${esc(a.display.replace(/^(sent_emails|deal|output|logs)\//, ""))}</button>`).join("")}`).join("")}</nav>
    <div class="viewer" id="viewer"></div></div>`;
  const viewer = body.querySelector("#viewer");
  const open = async (path) => {
    body.querySelectorAll("[data-path]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.path === path));
    const a = s.artifacts.find((x) => x.path === path);
    const key = `${runId}|${taskId}|${s.name}|${path}`;
    viewer.innerHTML = `<h3 class="label">${esc(a.display)} <span class="muted">· ${a.bytes.toLocaleString()} bytes</span></h3><pre class="blink"></pre>`;
    let text = state.fileCache.get(key);
    if (text == null) {
      try {
        text = (await api(`/api/runs/${runId}/file?task=${encodeURIComponent(taskId)}&stage=${encodeURIComponent(s.name)}&path=${encodeURIComponent(path)}`)).text;
        state.fileCache.set(key, text);
      } catch (e) {
        viewer.querySelector("pre").outerHTML = `<p class="label red">Couldn't open this file: ${esc(e.message)}</p>`;
        return;
      }
    }
    const pre = viewer.querySelector("pre");
    if (pre) { pre.classList.remove("blink"); pre.textContent = path.endsWith(".json") ? prettyJson(text) : text; }
  };
  body.querySelectorAll("[data-path]").forEach((b) => (b.onclick = () => open(b.dataset.path)));
  open(pick.path);
}
function prettyJson(t) { try { return JSON.stringify(JSON.parse(t), null, 2); } catch { return t; } }

function paintBrief(body, s) {
  body.innerHTML = `<div class="brief">
    <div><div class="label section-head">Stage request</div><pre>${esc(s.prompt || "No prompt recorded.")}</pre></div>
    <div><div class="label section-head">Agent's final message</div><pre>${esc(s.final_message || "No final message recorded.")}</pre></div>
  </div>`;
}

/* ============================================================ TEST CASES */

async function renderTests(taskId) {
  if (!state.tasks) {
    app.innerHTML = topBar("tests") + stateBlock("Loading test cases", '<span class="blink">Reading tasks/ and saved run results</span>');
    try {
      state.tasks = await api("/api/tasks");
    } catch (e) {
      app.innerHTML = topBar("tests") + stateBlock("Couldn't load test cases", esc(e.message)) + foot();
      return;
    }
  }
  paintTests(taskId);
}

function paintTests(taskId) {
  teardown();
  const { tasks, results } = state.tasks;
  const ids = Object.keys(tasks).filter((i) => !isHiddenTask(i)).sort(byTaskNum);
  const tid = tasks[taskId] && !isHiddenTask(taskId) ? taskId : ids.find((i) => results[i]) || ids.find((i) => tasks[i].stages.some((s) => s.checks.length)) || ids[0];
  const task = tid ? tasks[tid] : null;
  if (!task) {
    app.innerHTML = topBar("tests") + stateBlock("No tasks found", "No task folders with steps were found under <code>tasks/</code>.") + foot();
    return;
  }
  setHash(["tests", tid]);
  const res = results[tid] || {};
  const allChecks = task.stages.flatMap((s) => s.checks.map((c) => ({ ...c, stage: s.name })));
  const runsWith = new Set(Object.values(res).flatMap((st) => Object.values(st).flatMap((l) => l.map((x) => x.run))));
  const tn = taskName(tid);
  const tierCount = (t) => allChecks.filter((c) => c.tier === t).length;

  defineTestCards(task, res, allChecks);
  const ov = task.overview || {};
  const killers = allChecks.filter((c) => c.tier === 1).length;

  app.innerHTML =
    topBar("tests") +
    `<section class="section">
       <div class="pills" role="group" aria-label="Task">${ids.map((i) => `<button data-task="${esc(i)}" aria-pressed="${i === tid}"><span>${esc(taskName(i).word)}</span><span class="r-score">${tasks[i].stages.length} stages</span></button>`).join("")}</div>
       <div class="sec-head" style="margin-top:24px"><div>
         <h1 class="sec-title">${esc(tn.word)}</h1>
         <p class="sec-sub">${allChecks.length} checks across ${task.stages.length} stages, ${killers} of them deal-killers, graded in ${runsWord(runsWith.size)} saved locally. Click a bar to read the check.</p>
       </div></div>
       <div class="cards" style="margin-top:24px">${cardSlot("hardest")}${cardSlot("bystage")}</div>
     </section>
     <section class="section tight">
       <div class="sec-head"><div>
         <h2 class="sec-title sm">What the task asks</h2>
         <p class="sec-sub tc-summary">${esc(ov.summary || `A ${task.stages.length}-stage deal.`)}</p>
       </div></div>
       <div class="panel tc-stages">
         <div class="panel-head">
           <div>
             <h2 class="panel-title">Stage by stage</h2>
             <p class="card-sub tc-how">Each stage opens with a request from the agent's sales manager. Part of it is a trap the agent should push back on, and most files in the deal folder are wrong in some way. Code checks and an LLM judge grade the work; failing a deal-killer zeroes the stage.</p>
           </div>
         </div>
         <ol class="stage-list">${task.stages.map((s, i) => stageOverview(s, i, ov.stages?.[s.name] || {}, res[s.name] || {})).join("")}</ol>
       </div>
     </section>
     <section class="section tight">
       <div class="panel">
         <div class="panel-head">
           <div>
             <h2 class="panel-title">All checks</h2>
             <p class="card-sub">Each square is one saved run that graded the check: <span class="tally"><i></i></span> pass, <span class="tally"><i class="f"></i></span> fail. Open a row to see which runs failed and why.</p>
           </div>
           <div class="legend tiers">
             <span><i style="background:${TIER_COLOR[1]}"></i>T1 deal-killer · ${tierCount(1)}</span>
             <span><i style="background:${TIER_COLOR[2]}"></i>T2 major, weight 3 · ${tierCount(2)}</span>
             <span><i style="background:${TIER_COLOR[3]}"></i>T3 cosmetic, weight 1 · ${tierCount(3)}</span>
           </div>
         </div>
         <div class="table-wrap">
           ${task.stages.map((s) => stageChecksTable(s, res[s.name] || {})).join("") || `<p class="empty">This task has no stages.</p>`}
         </div>
       </div>
     </section>` + foot();

  app.querySelectorAll("[data-task]").forEach((b) => (b.onclick = () => paintTests(b.dataset.task)));
  app.querySelectorAll("tr.row[data-check]").forEach((tr) => {
    const toggle = () => {
      const open = tr.classList.toggle("open");
      tr.setAttribute("aria-expanded", open);
      if (open) {
        const s = task.stages.find((x) => x.name === tr.dataset.stage);
        const c = s.checks.find((x) => x.id === tr.dataset.check);
        tr.insertAdjacentHTML("afterend", testDetail(c, (res[s.name] || {})[c.id] || []));
      } else if (tr.nextElementSibling?.classList.contains("detail")) tr.nextElementSibling.remove();
    };
    tr.onclick = (e) => { if (!e.target.closest("a")) toggle(); };
    tr.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } };
  });
  app.querySelectorAll("details.instr").forEach((d) => d.addEventListener("click", (e) => e.stopPropagation()));
  renderAllCards();
  watchCards();
}

/* One stage of the Test cases overview: when it happens, what the agent is asked to do, the trap, and how
   saved runs did. The words come from dashboard/task_overviews.json; without an entry it falls back to the
   manager's quoted request in instruction.md. */
function stageOverview(s, i, o, res) {
  const verdicts = Object.values(res).flat();
  const pass = verdicts.filter((v) => v.verdict === "PASS").length;
  const rate = verdicts.length ? pass / verdicts.length : null;
  const killers = s.checks.filter((c) => c.tier === 1).length;
  const ask = o.job ? "" : (s.instruction || "").split("\n").filter((l) => l.startsWith(">")).map((l) => l.replace(/^>\s?/, "")).join(" ").trim();
  return `<li class="stage-item">
    <div class="st-when"><span class="st-num">${esc(stageShort(s.name))}</span>${o.date ? `<span class="st-date">${esc(o.date)}</span>` : ""}</div>
    <div class="st-body">
      <h3>${esc(o.title || stageLabel(s.name))}</h3>
      ${o.job ? `<p><span class="st-lab">The job</span>${esc(o.job)}</p>` : ask ? `<p><span class="st-lab">The request</span>${esc(trunc(ask, 420))}</p>` : ""}
      ${o.trap ? `<p><span class="st-lab">The trap</span>${esc(o.trap)}</p>` : ""}
    </div>
    <div class="st-stats">
      <b>${rate == null ? "—" : pct(rate, 0)}</b>
      <span>${rate == null ? "not graded yet" : "of checks passed"}</span>
      <span>${s.checks.length} checks · ${killers} deal-killer${killers === 1 ? "" : "s"}</span>
    </div>
  </li>`;
}

function openCheckRow(stage, id) {
  const tr = app.querySelector(`tr.row[data-stage="${CSS.escape(stage)}"][data-check="${CSS.escape(id)}"]`);
  if (!tr) return;
  if (!tr.classList.contains("open")) tr.click();
  tr.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" });
  tr.focus({ preventScroll: true });
}

function defineTestCards(task, res, allChecks) {
  const stats = allChecks.map((c) => {
    const list = (res[c.stage] || {})[c.id] || [];
    const fails = list.filter((x) => x.verdict === "FAIL").length;
    return { c, n: list.length, fails, rate: list.length ? fails / list.length : null };
  });
  defineCard("hardest", {
    title: "Most Failed Checks",
    size: "two",
    build: () => {
      const list = stats.filter((s) => s.fails > 0).sort((a, b) => b.rate - a.rate || b.fails - a.fails || (a.c.tier ?? 9) - (b.c.tier ?? 9)).slice(0, 18);
      return {
        sub: "Share of graded runs that failed each check · Top 18 · Click a bar to open the check",
        legend: [1, 2, 3].map((t) => legendItem(`background:${TIER_COLOR[t]}`, t === 1 ? "T1 · deal-killer" : t === 2 ? "T2 · major" : "T3 · cosmetic")).join(""),
        draw: (host) => barChart(host, {
          aria: "Fail rate of the most failed checks", height: 200, max: 1, ticks: [0, 0.25, 0.5, 0.75, 1], fmt: (v) => pct(v, 0), valCompact: (v) => String(Math.round(v * 100)), yFmt: (t) => `${t * 100}%`,
          empty: "No saved run has failed a check on this task yet.",
          items: list.map((s) => ({
            key: `${s.c.stage}|${s.c.id}`, label: s.c.id, value: s.rate, color: TIER_COLOR[s.c.tier] || TIER_COLOR[3],
            tip: { title: `${s.c.id} · ${stageLabel(s.c.stage)} · T${s.c.tier ?? "?"}`, rows: [{ value: pct(s.rate, 0), label: `failed (${s.fails} of ${runsWord(s.n)})`, color: TIER_COLOR[s.c.tier] || TIER_COLOR[3] }], note: s.c.description || "" },
          })),
          onClick: (it) => { const [st, id] = it.key.split("|"); openCheckRow(st, id); },
        }),
        table: { cols: [{ label: "Check" }, { label: "Stage" }, { label: "Tier" }, { label: "Failed", num: true }, { label: "Runs", num: true }, { label: "Fail rate", num: true }, { label: "Description" }],
          rows: list.map((s) => [s.c.id, stageLabel(s.c.stage), `T${s.c.tier ?? "?"}`, s.fails, s.n, pct(s.rate, 0), s.c.description || ""]) },
      };
    },
  });
  defineCard("bystage", {
    title: "Pass Rate by Stage",
    build: () => {
      const per = task.stages.map((st) => {
        const verdicts = Object.values(res[st.name] || {}).flat();
        const pass = verdicts.filter((v) => v.verdict === "PASS").length;
        return { st, n: verdicts.length, rate: verdicts.length ? pass / verdicts.length : null, pass };
      });
      return {
        sub: "Share of check verdicts that passed · Higher is better",
        draw: (host) => barChart(host, {
          aria: "Pass rate by stage", height: 200, max: 1, ticks: [0, 0.25, 0.5, 0.75, 1], fmt: (v) => pct(v, 0), valCompact: (v) => String(Math.round(v * 100)), yFmt: (t) => `${t * 100}%`,
          items: per.map((p) => ({ key: p.st.name, label: stageShort(p.st.name), value: p.rate, valueText: p.rate == null ? "n/a" : undefined, color: INK,
            tip: { title: stageLabel(p.st.name), rows: [{ value: pct(p.rate, 0), label: "passed", color: INK }], note: p.n ? `${p.pass} of ${p.n} verdicts` : "No saved run graded this stage." } })),
        }),
        table: { cols: [{ label: "Stage" }, { label: "Verdicts", num: true }, { label: "Passed", num: true }, { label: "Pass rate", num: true }],
          rows: per.map((p) => [stageLabel(p.st.name), p.n, p.pass, pct(p.rate, 0)]) },
      };
    },
  });
}

function stageChecksTable(s, res) {
  const checks = s.checks.slice().sort((a, b) => (a.tier ?? 9) - (b.tier ?? 9) || String(a.id).localeCompare(String(b.id), undefined, { numeric: true }));
  return `<table class="checks-table">
    <colgroup><col class="w-id"><col><col class="w-kind hide-sm"><col class="w-tier"><col class="w-res"></colgroup>
    <thead><tr>
      <th scope="col" colspan="2">${esc(stageLabel(s.name))} · ${checks.length} checks${s.weight != null ? ` · weight ${s.weight}` : ""}</th>
      <th scope="col" class="hide-sm">Kind</th><th scope="col">Tier</th><th scope="col">Results</th>
    </tr></thead>
    <tbody>
      ${s.instruction ? `<tr><td colspan="5" style="padding-top:14px;padding-bottom:14px"><details class="instr"><summary class="label" style="cursor:pointer">Stage request</summary><pre style="margin-top:10px;font-family:var(--sans);font-size:14px;max-width:80ch">${esc(s.instruction)}</pre></details></td></tr>` : ""}
      ${checks.map((c) => {
        const list = res[c.id] || [];
        const fails = list.filter((x) => x.verdict === "FAIL").length;
        return `<tr class="row ${fails ? "fail" : ""}" data-stage="${esc(s.name)}" data-check="${esc(c.id)}" tabindex="0" aria-expanded="false">
          <td class="c-id">${esc(c.id)}</td>
          <td class="c-desc">${esc(c.description || "—")}</td>
          <td class="c-meta hide-sm">${esc(kindWord(c.kind))}</td>
          <td class="c-meta">T${esc(c.tier ?? "?")}${c.weight ? `<span class="c-sub">× ${c.weight}</span>` : ""}</td>
          <td class="c-meta">${list.length ? `<span class="tally">${list.map((x) => `<i class="${x.verdict === "FAIL" ? "f" : ""}" title="${esc(x.short)} ${esc(x.verdict)}"></i>`).join("")}</span><span class="c-sub">${list.length - fails}/${list.length} pass</span>` : '<span class="muted">no runs</span>'}</td>
        </tr>`;
      }).join("") || `<tr><td colspan="5" class="empty">No checks defined for this stage yet.</td></tr>`}
    </tbody></table>`;
}

function testDetail(c, list) {
  const rows = [];
  if (c.fail_if) rows.push([c.tier === 1 ? "Kill if" : "Fail if", esc(c.fail_if)]);
  if (c.type) rows.push(["Check type", `<span class="mono">${esc(c.type)}</span>${c.critical ? ' <span class="tag red">critical</span>' : ""}`]);
  if (c.when) rows.push(["Only when", `<span class="mono">${esc(typeof c.when === "string" ? c.when : JSON.stringify(c.when))}</span>`]);
  if (c.facts?.length) rows.push(["Facts", c.facts.map((f) => `<span class="tag">${esc(f)}</span>`).join("")]);
  rows.push(["Runs", list.length ? list.map((x) =>
    `<div style="margin-bottom:8px"><a href="#/run/${esc(x.run)}" class="tag ${x.verdict === "FAIL" ? "red" : ""}" style="text-decoration:none">${esc(x.short)} · ${esc(shortModel(x.model))} · ${esc(x.verdict)}</a> ${x.verdict === "FAIL" ? esc(x.rationale || "") : ""}</div>`).join("")
    : "No saved run graded this check yet."]);
  return `<tr class="detail"><td></td><td colspan="4"><dl>${rows.map(([k, v]) => `<dt class="label">${k}</dt><dd>${v}</dd>`).join("")}</dl></td></tr>`;
}
