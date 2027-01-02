// SPDX-License-Identifier: Apache-2.0
// Moving stone along a step to the lever lines: runs 1 to 6 of PLAN.md.
// Usage: node experiments/step-transfer/study.mjs [draws | tracks | run | audit], then summary.mjs
//   draws   all 500 inputs and the values derived from them, as JSON lines, to stdout
//   tracks  lines served by rope, prying and bench, as JSON lines, to stdout (no ledger, seconds)
//   run     the ledger runs on 4 processes (`run 3` for 3), in parts of 10 draws, so it can stop and resume.
//           The last set of parts was added after the first results (`narrow`).
//   audit   ledger audit of the bench run, five draws
import fs from "node:fs";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import { audit } from "../../twin/whole/audit.js";
import { courses, random, side, simulate, value, FIXED } from "../../twin/whole/engine.js";
import { stageSeconds } from "../../twin/whole/levers.js";
import { benchWidth, feed, linesFrom, mover, served } from "../../twin/whole/track.js";
import { DESIGNS, GOOD } from "../whole-build/study.mjs";
import { draws as leverDraws, leverOpt, leverWay, FULL, N } from "../lever-lines/study.mjs";

export { N };
const here = new URL(".", import.meta.url);
export const inputs = JSON.parse(fs.readFileSync(new URL("inputs.json", here))).inputs;
export const SEED = 4502;
export const TARGET = 100; // m, the height the block goes to
// The draws of the lever-lines study, plus the new inputs from their own stream.
export function draws(n) {
  const rnd = random(SEED);
  return leverDraws(n).map(({ id, p }) => ({ id, p: { ...p, ...Object.fromEntries(inputs.map((i) => [i.id, value(i, rnd())])) } }));
}

// What the traffic rule needs, from one draw and its layout.
export function derive(id, p, cache = {}) {
  const { w } = leverWay(p, id, FULL, cache);
  const mass = courses(p).find((c) => c.z >= TARGET).coreMass, chain = w.chain(TARGET, mass);
  const rampWidth = Math.min(p.lanes * FIXED.laneWidth, side(p.handover)), sideAtHandover = side(p.handover);
  return {
    block: w.block, spacing: w.spacing, I: chain.interval, T1: stageSeconds(chain.rises[0], mass, 0, true), mass,
    rampWidth, sideAtHandover, linesAboveRamp: Math.max(1, Math.floor(rampWidth / w.spacing)),
  };
}

export const WAYS = ["rope", "pry", "bench"];
export function track(way, p, d, extra = {}) {
  const m = mover(way, p, d.mass);
  return {
    ...served({
      above: d.linesAboveRamp, room: (d.sideAtHandover - d.rampWidth) / 2, block: d.block, spacing: d.spacing,
      front: m.front, speed: m.speed, handoff: p.handoff * 60, I: d.I, T1: d.T1, bench: way === "bench", ...extra,
    }),
    ...m,
  };
}
// One step: the better of rope and prying by lines served. A tie goes to rope.
export const oneStep = (rope, pry) => (pry.lines > rope.lines ? ["pry", pry] : ["rope", rope]);

export function tracks({ id, p }) {
  const d = derive(id, p), t = Object.fromEntries(WAYS.map((w) => [w, track(w, p, d)]));
  return { id, ...Object.fromEntries(WAYS.map((w) => [w, t[w].lines])), ...(id < 20 ? { q: Object.fromEntries(WAYS.map((w) => [w, t[w].q])) } : {}) };
}

// What limits one side. "room": every line that fits is full. Else travel, handoff and the first lift are
// taken away one at a time; the one that adds most is the limit. This rule is not in the plan.
export function limit(way, p, d, t) {
  if (t.e >= t.most - 1e-6) return "room";
  const without = { travel: { speed: Infinity }, handoff: { handoff: 0 }, "first lift": { T1: 0 } };
  const gain = Object.entries(without).map(([name, change]) => [name, track(way, p, d, change).e - t.e]);
  gain.sort((a, b) => b[1] - a[1]);
  return gain[0][1] > 1e-6 ? gain[0][0] : "room";
}

// --- ledger runs -------------------------------------------------------------------------------------------

const round = (x, k = 3) => (Number.isFinite(x) ? +x.toFixed(k) : null);
// Ramp then levers with all lever rules and a cap on the lines. The lines stand on the face with the ramp.
// flags.oneFace false gives the published upper limit of two faces instead.
export function capRun(id, p, cap, { bench = 0, oneFace = true, log = false, maxYears, extraHours } = {}, cache = {}) {
  const levers = leverOpt(id, { ...FULL, cap, oneFace, ...(bench ? { bench } : {}), ...(extraHours ? { extraHours } : {}) }, cache);
  return simulate("levers", p, { seed: 4500 + id, levers, log, ...(maxYears ? { maxYears } : {}) });
}

// Volume of the stones set back for the bench, m3.
export function benchVolume(id, p, bench, cache) {
  const of = (b) => {
    const { cs, way } = leverWay(p, id, { ...FULL, ...(b ? { bench: b } : {}) }, cache);
    return cs.reduce((a, c) => {
      if (c.z < way.limit - 1e-9) return a;
      return a + Math.round(c.core * way.rules.omitted(c)[0]) * c.coreVolume;
    }, 0);
  };
  return of(bench) - of(0);
}

// Each new input, and the two lever inputs that set the room, at both ends of its range.
const LEVER_INPUTS = { margin: [0.05, 0.15], reach: [1, 3] };
// The handoff has its own two runs.
export const RANGES = { ...Object.fromEntries(inputs.filter((i) => i.id !== "handoff").map((i) => [i.id, [i.low, i.high]])), ...LEVER_INPUTS };
// The end of each new input that moves more stone: less starting pull, faster, less handoff, less room.
export const BEST = { stepStart: 1.0, stepPace: 1.0, pryPace: 1.5, handoff: 1, pitch: 0.7, pass: 0.4 };
export const WORST = { stepStart: 1.5, stepPace: 0.5, pryPace: 0.5, handoff: 5, pitch: 1.2, pass: 1.2 };
export const VARIANTS = {
  ...Object.fromEntries(Object.entries(RANGES).flatMap(([k, [low, high]]) => [[`${k} low`, { [k]: low }], [`${k} high`, { [k]: high }]])),
  "all new best": BEST,
  "all new worst": WORST,
};

export function jobs({ id, p }) {
  const cache = {}, d = derive(id, p, cache), memo = new Map();
  const ledger = (cap, opt = {}, q = p, key = "") => {
    const k = `${cap}|${opt.bench ?? 0}|${opt.oneFace ?? true}|${key}`;
    if (!memo.has(k)) {
      const r = capRun(id, q, cap, opt, cache);
      memo.set(k, { years: round(r.years), last: round(r.lastStone), infill: r.infill, days: r.onLines.days, full: r.onLines.full, held: r.onLines.held });
    }
    return memo.get(k);
  };
  const t = Object.fromEntries(WAYS.map((w) => [w, track(w, p, d)]));
  const [stepWay, step] = oneStep(t.rope, t.pry), bench = benchWidth(p, d.block);
  // Run 1. The published run with lines only above the ramp.
  const c = simulate("levers", p, { seed: 4500 + id, levers: leverOpt(id, { ...FULL, overRamp: true }, cache) });
  const detail = Object.fromEntries(WAYS.map((w) => {
    const x = t[w];
    const far = x.J ? (x.J - 0.5) * d.spacing : null, meanX = x.J ? (x.J / 2) * d.spacing : null;
    return [w, {
      lines: x.lines, e: round(x.e, 4), J: x.J, most: x.most, front: round(x.front), speed: round(x.speed, 5),
      people: x.people, limit: limit(w, p, d, x), near: x.J ? round(d.spacing / 2) : null, far: round(far),
      pullHours: x.J && x.people ? round((x.people * meanX) / x.speed / 3600, 4) : null,
      moveMinutes: x.J ? round(meanX / x.speed / 60) : null,
    }];
  }));
  const runs = {
    control: { years: round(c.years), last: round(c.lastStone) },
    rope: ledger(t.rope.lines),
    pry: ledger(t.pry.lines),
    step: ledger(step.lines),
    bench: ledger(t.bench.lines, { bench }),
    // The published upper limit of two faces, in place of one face at each height.
    "step two faces": ledger(step.lines, { oneFace: false }),
    "bench two faces": ledger(t.bench.lines, { bench, oneFace: false }),
  };
  // Added after the first results: the other order of sending, no blocking during the first lift, and the
  // handoff fixed at the ends of its range. The first has the bench too.
  const later = (extra, q = p) => oneStep(track("rope", q, d, extra), track("pry", q, d, extra))[1].lines;
  const with_ = (lines, opt) => ({ lines, ...ledger(lines, opt) });
  const added = {
    "near line first": with_(later({ nearFirst: true })),
    "near line first, bench": with_(track("bench", p, d, { nearFirst: true }).lines, { bench }),
    "no blocking in the first lift": with_(later({ T1: 0 })),
    "handoff 1 min": with_(later({}, { ...p, handoff: 1 })),
    "handoff 5 min": with_(later({}, { ...p, handoff: 5 })),
  };
  // Added: single inputs at the ends of their ranges.
  const variants = {};
  for (const [name, change] of Object.entries(VARIANTS)) {
    const q = { ...p, ...change }, moves = Object.keys(change).some((k) => k in LEVER_INPUTS);
    const dq = moves ? derive(id, q, cache) : d;
    const lines = oneStep(track("rope", q, dq), track("pry", q, dq))[1].lines;
    variants[name] = { lines, ...ledger(lines, {}, moves ? q : p, moves ? name : "") };
  }
  return {
    id, d: Object.fromEntries(Object.entries(d).map(([k, v]) => [k, round(v, 5)])), stepWay, bench: round(bench), margin: round(p.margin, 4),
    benchM3: round(benchVolume(id, p, bench, cache), 1), tracks: detail, runs, added, variants,
  };
}

// Run 6. The best of the lever-lines layouts for one step and for the bench, with the lines served of each layout.
export function layouts({ id, p }) {
  const cache = {}, out = {};
  for (const crew of ["drawn", 40000]) for (const way of ["step", "bench"]) {
    let best = null, design = null, lines = 0;
    for (const dsg of DESIGNS.levers) {
      const q = { ...p, ...GOOD, ...dsg, people: crew === "drawn" ? p.people : crew }, d = derive(id, q, cache);
      const t = way === "step" ? oneStep(track("rope", q, d), track("pry", q, d))[1] : track("bench", q, d);
      const r = capRun(id, q, t.lines, way === "bench" ? { bench: benchWidth(q, d.block) } : {}, cache);
      if (!best || r.years < best.years) [best, design, lines] = [r, dsg, t.lines];
    }
    out[`${way} ${crew}`] = { years: round(best.years), lines, design };
  }
  return { id, layouts: out };
}

// --- added after the first results: the face narrows with height, and lift times change with it -------------

export const PRY_CREW = 8;
// Lines served at each height z. face: only lines whose block still fits on the face at z. lifts: I, T1 and the
// mass of the block are those of the course at z, not of the course at 100 m.
export function heightCaps(id, p, cache = {}) {
  const { cs, way, w } = leverWay(p, id, FULL, cache), d = derive(id, p, cache), memo = new Map();
  const first = w.first, above = d.linesAboveRamp;
  const fixed = Object.fromEntries(WAYS.map((k) => [k, track(k, p, d)]));
  const fitsFace = (z) => Math.max(0, Math.floor(((side(z) - d.rampWidth) / 2 - d.block / 2) / d.spacing + 0.5 + 1e-9));
  const course = (z) => {
    // No lift reaches the first course above the handover, so it takes the times of the next one.
    const i = Math.max(first + 1, cs.findIndex((c) => c.z >= z - 1e-9));
    if (!memo.has(i)) {
      const c = cs[i], chain = w.chain(c.z, c.coreMass);
      const own = { ...d, mass: c.coreMass, I: chain.interval, T1: stageSeconds(chain.rises[0], c.coreMass, 0, true) };
      memo.set(i, { I: own.I, ...Object.fromEntries(WAYS.map((k) => [k, track(k, p, own)])) });
    }
    return memo.get(i);
  };
  const cap = (ways, face, lifts) => {
    const seen = new Map();
    return (z) => {
      if (!seen.has(z)) {
        const at = lifts ? course(z) : { I: d.I, ...fixed }, upTo = face ? fitsFace(z) : Infinity;
        seen.set(z, Math.max(...ways.map((k) => linesFrom(above, feed(at[k].q, at.I, upTo).e))));
      }
      return seen.get(z);
    };
  };
  const step = ["rope", "pry"];
  return {
    d, fixed, way,
    "narrowing face": cap(step, true, false),
    "lift times at each height": cap(step, false, true),
    "face and lift times": cap(step, true, true),
    "face and lift times, bench": cap(["bench"], true, true),
  };
}

export function narrow({ id, p }) {
  const cache = {}, h = heightCaps(id, p, cache), { d, fixed } = h;
  const bench = benchWidth(p, d.block), [stepWay, step] = oneStep(fixed.rope, fixed.pry);
  const ledger = (cap, opt = {}) => {
    const r = capRun(id, p, cap, opt, cache);
    return { years: round(r.years), last: round(r.lastStone) };
  };
  const added = {};
  for (const name of ["narrowing face", "lift times at each height", "face and lift times", "face and lift times, bench"]) {
    const cap = h[name], lines = cap(cs100(p));
    added[name] = { lines, ...ledger(cap, name.endsWith("bench") ? { bench } : {}) };
  }
  const fewer = Math.max(d.linesAboveRamp, step.lines - 1);
  added["one line fewer"] = { lines: fewer, ...ledger(fewer) };
  // A crew moves each block that goes along the step: 8 to pry, or the pullers. The middle line is J/2 spacings out.
  const crew = stepWay === "pry" ? PRY_CREW : step.people, share = 1 - d.linesAboveRamp / step.lines;
  const hours = step.J ? (share * crew * (step.J / 2) * d.spacing) / step.speed / 3600 : 0;
  added["moving crew charged"] = { lines: step.lines, hours: round(hours, 4), ...ledger(step.lines, { extraHours: () => hours }) };
  // Twice the room on each side of the ramp head, lines only.
  const wide = { ...d, sideAtHandover: 2 * d.sideAtHandover - d.rampWidth };
  return {
    id, added, places: d.linesAboveRamp + 2 * step.J, blockHeight: round(d.mass / (p.density * p.footprint), 4),
    twiceTheRoom: oneStep(track("rope", p, wide), track("pry", p, wide))[1].lines,
  };
}
// The height of the course the block of the plan goes to, for reporting lines at that height.
const cs100 = (p) => courses(p).find((c) => c.z >= TARGET).z;

export function audits(n = 5) {
  return draws(n).map(({ id, p }) => {
    const cache = {}, d = derive(id, p, cache), t = track("bench", p, d);
    // No limit of 100 years here, so that every stone can be placed.
    const r = capRun(id, p, t.lines, { bench: benchWidth(p, d.block), log: true, maxYears: 1000 }, cache);
    const done = Number.isFinite(r.years), a = audit(r.log, done ? { blocks: r.blocks, fill: r.fill } : null);
    return { id, lines: t.lines, years: round(r.years), allPlaced: done && r.blocks.every((v, k) => r.placed[k] === v), postings: a.postings, problems: a.problems };
  });
}

const raw = () => process.env.OUT ?? fileURLToPath(new URL("raw", here));
const lines = (rows) => rows.map((r) => JSON.stringify(r)).join("\n") + "\n";
const SIZE = 10;

async function main(cmd = "run", a, b) {
  if (cmd === "draws") return process.stdout.write(lines(draws(N).map(({ id, p }) => ({ id, p, ...derive(id, p) }))));
  if (cmd === "tracks") return process.stdout.write(lines(draws(N).map(tracks)));
  fs.mkdirSync(raw(), { recursive: true });
  if (cmd === "audit") {
    const rows = audits();
    fs.writeFileSync(`${raw()}/audit.jsonl`, lines(rows));
    return console.log(`${rows.length} ledgers, ${rows.reduce((s, r) => s + r.postings, 0)} postings, ${rows.reduce((s, r) => s + r.problems.length, 0)} problems, ${rows.filter((r) => !r.allPlaced).length} not fully placed`);
  }
  if (cmd === "worker") {
    const all = draws(N);
    for (const [prefix, work, count] of [["part", jobs, N], ["layout", layouts, 100], ["narrow", narrow, N]])
      for (let part = +a; part < Math.ceil(count / SIZE); part += +b) {
        const file = `${raw()}/${prefix}-${String(part).padStart(2, "0")}.jsonl`;
        if (fs.existsSync(file)) continue;
        fs.writeFileSync(`${file}.tmp`, lines(all.slice(part * SIZE, (part + 1) * SIZE).map(work)));
        fs.renameSync(`${file}.tmp`, file);
        console.log(`${prefix} ${part} done`);
      }
    return;
  }
  if (cmd !== "run") throw new Error(`unknown command ${cmd}`);
  const workers = +(a ?? 4), me = fileURLToPath(import.meta.url);
  await Promise.all(Array.from({ length: workers }, (_, i) => new Promise((ok, no) =>
    spawn(process.execPath, [me, "worker", i, workers], { stdio: "inherit" }).on("exit", (code) => (code ? no(new Error(`worker ${i} failed`)) : ok())))));
}
if (process.argv[1] === fileURLToPath(import.meta.url)) await main(...process.argv.slice(2));
