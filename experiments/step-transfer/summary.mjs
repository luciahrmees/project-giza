// SPDX-License-Identifier: Apache-2.0
// Turns the raw runs into results.json and runs.csv.
// Usage: node experiments/step-transfer/summary.mjs [folder with the raw runs]
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { PROPOSALS } from "../../twin/whole/engine.js";
import { draws, RANGES, N, SEED, VARIANTS, WAYS } from "./study.mjs";

const here = fileURLToPath(new URL(".", import.meta.url)), raw = process.argv[2] ?? `${here}raw`;
const read = (f) => fs.readFileSync(f, "utf8").trim().split("\n").map(JSON.parse);
const parts = (prefix) => fs.readdirSync(raw).filter((f) => new RegExp(`^${prefix}-\\d+\\.jsonl$`).test(f)).sort().flatMap((f) => read(`${raw}/${f}`)).sort((a, b) => a.id - b.id);
const rows = parts("part"), laid = parts("layout"), narrow = parts("narrow");
if (rows.length !== N || laid.length !== 100 || narrow.length !== N) throw new Error(`${rows.length} and ${narrow.length} of ${N} draws and ${laid.length} of 100 layouts are done`);
rows.forEach((x, i) => Object.assign(x.added, narrow[i].added));
const table = (name) => {
  const [head, ...body] = fs.readFileSync(`${here}../lever-lines/${name}`, "utf8").trim().split("\n").map((x) => x.split(","));
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
};
const published = table("runs.csv"), other = table("variants.csv");
const years = (v) => (v === null || v === undefined || v === ">100" ? Infinity : +v);
const fullOf = new Map(published.map((r) => [`${r.proposal}|${r.draw}`, years(r.full)]));
const OTHERS = PROPOSALS.filter((k) => k !== "levers");

const q = (list, f) => { const a = [...list].sort((x, y) => x - y), i = f * (a.length - 1), lo = a[Math.floor(i)], hi = a[Math.ceil(i)]; return lo === hi || !Number.isFinite(hi) ? hi : lo + (hi - lo) * (i % 1); };
const r = (x, k = 2) => (Number.isFinite(x) ? +x.toFixed(k) : null);
const spread = (list, k = 2) => ({ p10: r(q(list, 0.1), k), p50: r(q(list, 0.5), k), p90: r(q(list, 0.9), k) });
const count = (list) => list.reduce((a, v) => ((a[v] = (a[v] ?? 0) + 1), a), {});
const total = (list) => list.reduce((a, v) => a + v, 0);

// The verdict rule of the lever-lines study, for ramp then levers with the given years in each draw.
function judge(mine) {
  const y = rows.map((x, i) => years(mine(x, i)));
  const rest = rows.map((x) => OTHERS.map((k) => fullOf.get(`${k}|${x.id}`)));
  const fastest = y.filter((v, i) => rest[i].every((o) => v < o)).length;
  const in27 = y.filter((v) => v <= 27).length, in20 = y.filter((v) => v <= 20).length;
  const othersIn27 = OTHERS.map((_, j) => rest.filter((o) => o[j] <= 27).length);
  const most = in27 > Math.max(...othersIn27), half = fastest > rows.length / 2;
  return {
    ...spread(y), in20, in27, fastest, othersMostIn27: Math.max(...othersIn27),
    verdict: half && most ? "the lead survives" : !half && !most ? "the lead is lost" : "the lead is weakened",
  };
}
const linesOf = (l) => ({ ...spread(l, 1), with8OrMore: l.filter((v) => v >= 8).length, histogram: count(l) });

// Check 1.
const controlSaved = new Map(other.map((x) => [+x.draw, years(x["over-ramp"])]));
const check1 = { compared: rows.length, mismatches: rows.filter((x) => years(x.runs.control.years) !== controlSaved.get(x.id)).length };

const names = ["control", "rope", "pry", "step", "bench", "step two faces", "bench two faces"];
const runs = Object.fromEntries(names.map((n) => [n, judge((x) => x.runs[n].years)]));
const others = Object.fromEntries(OTHERS.map((k) => {
  const y = rows.map((x) => fullOf.get(`${k}|${x.id}`));
  return [k, { ...spread(y), in20: y.filter((v) => v <= 20).length, in27: y.filter((v) => v <= 27).length }];
}));

const stepT = rows.map((x) => x.tracks[x.stepWay]);
const lines = {
  aboveRamp: linesOf(rows.map((x) => x.d.linesAboveRamp)),
  ...Object.fromEntries(WAYS.map((w) => [w, linesOf(rows.map((x) => x.tracks[w].lines))])),
  step: linesOf(stepT.map((t) => t.lines)),
};
const eachWay = (w, list) => ({
  limit: count(list.map((t) => t.limit)),
  linesFedEachSide: spread(list.map((t) => t.e)), linesUsedEachSide: spread(list.map((t) => t.J), 0), linesThatFit: spread(list.map((t) => t.most), 0),
  frontM: spread(list.map((t) => t.front), 1), speedMps: spread(list.map((t) => t.speed), 4),
  ...(w === "pry" ? {} : { pullers: spread(list.filter((t) => t.people).map((t) => t.people), 0), pullingPersonHoursPerBlock: spread(list.filter((t) => t.pullHours !== null).map((t) => t.pullHours), 3) }),
  movingMinutesPerBlock: spread(list.filter((t) => t.moveMinutes !== null).map((t) => t.moveMinutes), 1),
});
const ways = Object.fromEntries(WAYS.map((w) => [w, eachWay(w, rows.map((x) => x.tracks[w]))]));
ways.step = { ...eachWay("step", stepT), chosen: count(rows.map((x) => x.stepWay)) };
// Not a gate: sideways drift that tips a block, cm for each metre moved.
const drift = (key) => spread(rows.map((x) => [x, x.tracks[x.stepWay]]).filter(([, t]) => t.J).map(([x, t]) => (100 * x.margin) / t[key]), 2);

const benchStone = {
  widthM: spread(rows.map((x) => x.bench)),
  extraBlocks: spread(rows.map((x) => x.runs.bench.infill - x.runs.step.infill), 0),
  blocksLeftOutWithoutBench: spread(rows.map((x) => x.runs.step.infill), 0),
  extraCoreM3: spread(rows.map((x) => x.benchM3), 0),
};

// Which inputs go with the spread: rank correlation with lines served on one step, and with its years.
const rank = (a) => {
  const order = a.map((v, i) => [v, i]).sort((x, y) => x[0] - y[0]), out = new Array(a.length);
  for (let i = 0; i < order.length; ) {
    let j = i;
    while (j < order.length && order[j][0] === order[i][0]) j++;
    for (let k = i; k < j; k++) out[order[k][1]] = (i + j - 1) / 2;
    i = j;
  }
  return out;
};
const pearson = (a, b) => {
  const ma = total(a) / a.length, mb = total(b) / b.length;
  const s = (x, mx, y, my) => total(x.map((v, i) => (v - mx) * (y[i] - my)));
  return s(a, ma, b, mb) / Math.sqrt(s(a, ma, a, ma) * s(b, mb, b, mb));
};
const ps = draws(N), keys = Object.keys(ps[0].p);
const explain = (values) => {
  const y = rank(values);
  return keys.map((k) => [k, r(pearson(rank(ps.map((d) => d.p[k])), y), 3)]).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 6);
};
const inputsExplain = { linesServedOneStep: explain(stepT.map((t) => t.lines)), yearsOneStep: explain(rows.map((x) => Math.min(1000, years(x.runs.step.years)))) };

const runsOf = (key, n) => {
  const l = rows.map((x) => x[key][n].lines);
  return { lines: linesOf(l), ...judge((x) => x[key][n].years) };
};
const ADDED = Object.keys(rows[0].added);
const added = Object.fromEntries(ADDED.map((n) => [n, runsOf("added", n)]));
const variants = Object.fromEntries(Object.keys(VARIANTS).map((n) => [n, runsOf("variants", n)]));

// Run 6. Against the best straight, wrapping and edge ramp of the lever-lines study, first 100 draws.
const saved = new Map(other.map((x) => [+x.draw, x]));
const layouts = {};
for (const crew of ["drawn", 40000]) for (const way of ["step", "bench"]) for (const closeUp of [true, false]) {
  const columns = [`later-best-straight-${crew}`, ...["wrap", "edge"].map((k) => `later-best-${k}-${crew}${closeUp ? "-closeup" : ""}`)];
  const mine = laid.map((x) => years(x.layouts[`${way} ${crew}`].years)), rest = laid.map((x) => columns.map((c) => years(saved.get(x.id)[c])));
  const most = (t) => Math.max(...columns.map((_, j) => rest.filter((o) => o[j] <= t).length)), mineIn = (t) => mine.filter((v) => v <= t).length;
  const fastest = mine.filter((v, i) => rest[i].every((o) => v < o)).length, half = fastest > 50, top = mineIn(27) > most(27);
  const chosen = laid.map((x) => x.layouts[`${way} ${crew}`]);
  layouts[`${way}, people ${crew}, ${closeUp ? "teams close up" : "no closing up"}`] = {
    ...spread(mine), in20: mineIn(20), in27: mineIn(27), fastest, othersMostIn20: most(20), othersMostIn27: most(27),
    verdict: half && top ? "the lead survives" : !half && !top ? "the lead is lost" : "the lead is weakened",
    lines: spread(chosen.map((c) => c.lines), 0), mostOften: Object.entries(count(chosen.map((c) => JSON.stringify(c.design)))).sort((a, b) => b[1] - a[1])[0],
  };
}

const audits = fs.existsSync(`${raw}/audit.jsonl`) ? read(`${raw}/audit.jsonl`) : [];
const stepLines = rows.map((x) => x.tracks[x.stepWay].lines);
const room = {
  // Lever crews stand at the lines above the ramp and at the lines used on each side.
  placesOneStep: spread(narrow.map((x) => x.places), 0),
  blockHeightM: spread(narrow.map((x) => x.blockHeight), 3),
  twiceTheRoom: {
    lines: linesOf(narrow.map((x) => x.twiceTheRoom)),
    setsGaining: narrow.filter((x, i) => x.twiceTheRoom > stepLines[i]).length,
    mostLinesGained: Math.max(...narrow.map((x, i) => x.twiceTheRoom - stepLines[i])),
    middleLinesGained: r(q(narrow.map((x, i) => x.twiceTheRoom - stepLines[i]), 0.5), 1),
  },
  movingCrewPersonHoursPerBlock: spread(narrow.map((x) => x.added["moving crew charged"].hours), 2),
};
const check5 = { ledgers: audits.length, postings: total(audits.map((a) => a.postings)), problems: total(audits.map((a) => a.problems.length)), notFullyPlaced: audits.filter((a) => !a.allPlaced).length };

const derived = Object.fromEntries(Object.keys(rows[0].d).map((k) => [k, spread(rows.map((x) => x.d[k]), 2)]));
const shareOfLineDays = Object.fromEntries(["rope", "pry", "step", "bench"].map((n) => [n, {
  linesFull: r(total(rows.map((x) => x.runs[n].full)) / total(rows.map((x) => x.runs[n].days)), 3),
}]));

const results = {
  draws: rows.length, newSeed: SEED, verdict: runs.step, runs, otherWays: others, lines, derived, ways,
  driftThatTipsCmPerM: { nearestLine: drift("near"), farthestLineUsed: drift("far") },
  benchStone, room, shareOfLiftingDaysLinesRanOut: shareOfLineDays, inputsExplain,
  addedAfterTheFirstResults: added, singleInputsAtTheEnds: variants, rangesVaried: RANGES,
  bestLayoutFirst100: layouts, check1, check5,
};
const sorted = (v) => (Array.isArray(v) ? v.map(sorted) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sorted(v[k])])) : v);
fs.writeFileSync(`${here}results.json`, JSON.stringify(sorted(results), null, 1) + "\n");

const y = (v) => v ?? ">100";
const slug = (n) => n.replaceAll(",", "").replaceAll(" ", "_");
const out = [["draw,lines_above_ramp,lines_rope,lines_pry,lines_bench,lines_step,step_way,limit_step,years_control,years_rope,years_pry,years_step,years_bench,years_step_two_faces,years_bench_two_faces,extra_blocks_bench,years_best_other",
  ...ADDED.flatMap((n) => [`lines_${slug(n)}`, `years_${slug(n)}`])].join()];
for (const x of rows) out.push([x.id, x.d.linesAboveRamp, ...WAYS.map((w) => x.tracks[w].lines), x.tracks[x.stepWay].lines, x.stepWay, x.tracks[x.stepWay].limit,
  ...names.map((n) => y(x.runs[n].years)), x.runs.bench.infill - x.runs.step.infill, y(r(Math.min(...OTHERS.map((k) => fullOf.get(`${k}|${x.id}`))), 3)), ...ADDED.flatMap((n) => [x.added[n].lines, y(x.added[n].years)])].join());
fs.writeFileSync(`${here}runs.csv`, out.join("\n") + "\n");
console.log(JSON.stringify(Object.fromEntries(Object.entries({ ...runs, ...added }).map(([k, v]) => [k, `${v.in27} in 27, fastest ${v.fastest}, ${v.verdict}`]))), JSON.stringify(check1));
