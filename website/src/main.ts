import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Model {
  name: string;
  gem_avg: number;
  runs: number[];
  margin_vs_gem_line: number;
  run_sd: number;
  within_run_spread: boolean;
  under_paper_line: boolean;
  under_gem_line: boolean;
}
interface Lines { paper: number; gem_closed_form: number; gem_simulated: number; all_closed_form: number; all_unhittable_golds: number }

const PREFS_KEY = "intentgrasp-gem-random-line-prefs";
const EXPORT_CLAIMS = ["C1", "C2", "C6", "C7", "C13"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let wired = false;

const fmt = (v: number) => v.toFixed(2);
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined) n.textContent = text;
  return n;
};

function bubble(label: string, filled: boolean, hatched: boolean): HTMLElement {
  const b = el("span", "bubble");
  b.append(el("span", `dot${filled ? " filled" : ""}${hatched ? " hatched" : ""}`), document.createTextNode(label));
  return b;
}

function renderRow(target: HTMLElement, m: Model, lines: Lines): void {
  target.replaceChildren();
  target.append(el("h3", "row-name", m.name));
  const bubbles = el("div", "bubbles");
  bubbles.append(bubble(`under ${lines.paper} (paper)`, m.under_paper_line, false), bubble(`under ${fmt(lines.gem_closed_form)} (Gem Set)`, m.under_gem_line, m.within_run_spread));
  target.append(bubbles);
  const dl = el("dl", "pair-list figures");
  const facts: [string, string][] = [
    ["Gem Set average", `${fmt(m.gem_avg)}%`],
    ["Gap to the Gem Set line", `${m.margin_vs_gem_line > 0 ? "+" : ""}${fmt(m.margin_vs_gem_line)} points`],
    ["Run-to-run SD", `${fmt(m.run_sd)} points`],
    ["Four runs", m.runs.map(fmt).join(", ")],
  ];
  for (const [k, v] of facts) dl.append(el("dt", undefined, k), el("dd", undefined, v));
  target.append(dl);
  const verdict = m.within_run_spread
    ? "The gap is smaller than the run-to-run SD: within run-to-run spread, not a firm finding."
    : m.under_gem_line
      ? "Under both lines by more than the run-to-run SD."
      : "Above both lines.";
  target.append(el("p", "verdict", verdict));
}

const SVG = "http://www.w3.org/2000/svg";
function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const n = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  if (text) n.textContent = text;
  return n;
}

function renderChart(lines: Lines): SVGGElement[] {
  const svg = document.querySelector<SVGSVGElement>("#chart")!;
  const x = (v: number) => 40 + ((v - 15) / 2) * 640;
  svg.append(svgEl("line", { x1: 40, x2: 680, y1: 120, y2: 120, class: "rule" }));
  for (let t = 15; t <= 17; t += 0.5) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: 114, y2: 126, class: "tick" }));
    svg.append(svgEl("text", { x: x(t), y: 150, class: "tick-label", "text-anchor": "middle" }, t.toFixed(1)));
  }
  svg.append(svgEl("text", { x: 360, y: 180, class: "axis-label", "text-anchor": "middle" }, "F1, percent"));
  const marks: [number, string, string, number][] = [
    [lines.all_unhittable_golds, "All Set, unhittable golds", "all", 26],
    [lines.all_closed_form, "All Set", "all", 52],
    [lines.paper, "paper's line", "paper", 78],
    [lines.gem_simulated, "Gem simulated", "gem", 52],
    [lines.gem_closed_form, "Gem Set", "gem", 78],
  ];
  return marks.map(([v, name, kind, y], i) => {
    const g = svgEl("g", { class: `mark ${kind}` }) as SVGGElement;
    const anchor = i >= 3 ? "end" : "start";
    const dx = i >= 3 ? -6 : 6;
    g.append(svgEl("line", { x1: x(v), x2: x(v), y1: y + 4, y2: 120, class: "stem" }));
    g.append(svgEl("circle", { cx: x(v), cy: 120, r: 6, class: "pip" }));
    g.append(svgEl("text", { x: x(v) + dx, y, "text-anchor": anchor, class: "mark-label" }, `${name} ${kind === "paper" ? String(v) : fmt(v)}`));
    svg.append(g);
    return g;
  });
}

const EXAMPLE = "GPT-5.4";

function renderExample(m: Model, lines: Lines): void {
  const body = document.querySelector<HTMLElement>("#example-body")!;
  const gap = lines.paper - m.gem_avg;
  body.replaceChildren(
    el("h3", "row-name", m.name),
    el("p", undefined, `Gem Set average over the paper's four answer-order runs: ${fmt(m.gem_avg)}%. That is ${fmt(gap)} points under the paper's ${lines.paper}% line, more than its run-to-run SD of ${fmt(m.run_sd)}. It is also under the Gem Set line our study computes, further down the page.`),
  );
  const bubbles = el("div", "bubbles");
  bubbles.setAttribute("aria-hidden", "true");
  bubbles.append(bubble(`under ${lines.paper} (paper)`, m.under_paper_line, false), bubble("under the Gem Set line", m.under_gem_line, false));
  body.append(bubbles);
}

function render(data: StudyData): void {
  const lines = data.lines as Lines;
  const models = data.models as Model[];
  const byName = new Map(models.map((m) => [m.name, m]));
  const example = byName.get(EXAMPLE);
  if (example) renderExample(example, lines);
  const prefs = readPrefs(PREFS_KEY, { a: EXAMPLE, b: "Gemini-3-Flash" });
  const a = document.querySelector<HTMLSelectElement>("#model-a")!;
  const b = document.querySelector<HTMLSelectElement>("#model-b")!;
  for (const sel of [a, b]) sel.replaceChildren(...models.map((m) => new Option(m.name, m.name)));
  a.value = byName.has(prefs.a) ? prefs.a : EXAMPLE;
  b.value = byName.has(prefs.b) ? prefs.b : "Gemini-3-Flash";
  const rowA = document.querySelector<HTMLElement>("#row-a")!;
  const rowB = document.querySelector<HTMLElement>("#row-b")!;
  const update = () => {
    renderRow(rowA, byName.get(a.value)!, lines);
    renderRow(rowB, byName.get(b.value)!, lines);
    writePrefs(PREFS_KEY, { a: a.value, b: b.value });
  };
  update();

  const claimsList = document.querySelector<HTMLOListElement>("#claims")!;
  claimsList.replaceChildren(...data.claims.map((c) => {
    const li = el("li", undefined, `${c.id}: ${c.text} `);
    li.append(el("span", "label", String((c as { label?: string }).label ?? "")));
    return li;
  }));

  const svg = document.querySelector<SVGSVGElement>("#chart")!;
  svg.querySelectorAll("line, g, text:not(title):not(desc)").forEach((n) => n.remove());
  const marks = renderChart(lines);
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const names = ["All Set with unhittable golds", "All Set", "the paper's line", "Gem Set simulated", "Gem Set closed form"];
  const playback = new Playback(marks.length, 900, (i) => {
    marks.forEach((m, j) => m.classList.toggle("faded", j > i));
    state.textContent = `Line ${i + 1} of ${marks.length}: ${names[i]}`;
  }, (s) => {
    play.disabled = s === "playing";
    pause.disabled = s !== "playing";
    if (s === "paused") state.textContent = `${state.textContent?.split(" (")[0]} (paused)`;
    if (s === "done") state.textContent = "Showing all lines";
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; };
  syncMotion();

  if (!wired) {
    wired = true;
    a.addEventListener("change", update);
    b.addEventListener("change", update);
    reducedMotion.addEventListener("change", syncMotion);
    play.addEventListener("click", () => { playback.reset(); playback.play(); });
    pause.addEventListener("click", () => playback.pause());
    document.querySelector("#export")!.addEventListener("click", () => {
      const rows = [byName.get(a.value)!, byName.get(b.value)!].filter((m, i, all) => all.findIndex((n) => n.name === m.name) === i);
      downloadJson(`intentgrasp-gem-line-${a.value}-vs-${b.value}.json`, {
        lines,
        rows: rows.map(({ name, gem_avg, margin_vs_gem_line, run_sd, within_run_spread, under_paper_line, under_gem_line }) =>
          ({ name, gem_avg, margin_vs_gem_line, run_sd, within_run_spread, under_paper_line, under_gem_line })),
        source: "Gem Set averages from the paper's Tables 8 and 9; lines from results/primary-1/primary.json",
      }, data, EXPORT_CLAIMS);
    });
  }
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.models) || typeof data.lines !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
