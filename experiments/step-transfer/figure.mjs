// SPDX-License-Identifier: Apache-2.0
// Draws img/result.svg from results.json. Deterministic.
// Usage: node experiments/step-transfer/figure.mjs
import fs from "node:fs";

const here = new URL(".", import.meta.url);
const res = JSON.parse(fs.readFileSync(new URL("results.json", here)));
const INK = "#1f2328", SOFT = "#4d545d", STONE = "#e4d6b4", JOINT = "#8f7a4d", BLOCK = "#b98a2e", BAD = "#a8321f", GOOD = "#1f6f4a", BLUE = "#245a8d";
const W = 1200;
const f = (v) => +v.toFixed(1);
const text = (x, y, s, { size = 18, fill = INK, anchor = "start", bold = false } = {}) =>
  `<text x="${f(x)}" y="${f(y)}" font-size="${size}" fill="${fill}" text-anchor="${anchor}"${bold ? ' font-weight="bold"' : ""}>${s}</text>`;
const rect = (x, y, w, h, fill, extra = "") => `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${fill}" ${extra}/>`;
const line = (x1, y1, x2, y2, stroke = INK, extra = 'stroke-width="1.5"') => `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${stroke}" ${extra}/>`;
const dim = (x1, x2, y, label) => line(x1, y, x2, y) + line(x1, y - 6, x1, y + 6) + line(x2, y - 6, x2, y + 6) + text((x1 + x2) / 2, y + 22, label, { size: 16, anchor: "middle" });

const b = res.derived.block.p50, spacing = res.derived.spacing.p50, margin = 0.1, pitch = 0.95;
const rope = res.ways.rope, bench = res.ways.bench, n = Math.round(rope.pullers.p50);
let out = "";

// The block is as high as its course: mass / (density x footprint).
const height = res.room.blockHeightM.p50, stepDepth = b / 2 + margin;

// A. Cross-section of the face: a block fills the step.
{
  const M = 118, edge = 150, floor = 282, depth = (b / 2 + margin) * M, rise = (depth / M) * (146.6 / 115.15) * M;
  const wall = edge + depth;
  out += text(24, 36, "A. A block fills the step", { size: 22, bold: true });
  out += text(24, 62, "Cut through the face, to scale. Middle block size.", { size: 16, fill: SOFT });
  const pts = [[edge - depth, floor + rise + 20], [edge - depth, floor + rise], [edge, floor + rise], [edge, floor], [wall, floor], [wall, floor - rise], [wall + depth, floor - rise], [wall + depth, floor + rise + 20]];
  out += `<polygon points="${pts.map((p) => p.map(f).join()).join(" ")}" fill="${STONE}" stroke="${JOINT}" stroke-width="2"/>`;
  out += rect(wall - b * M, floor - height * M, b * M, height * M, BLOCK, `stroke="${INK}" stroke-width="2"`);
  // A puller ahead on the step, seen end on: 1.7 m tall.
  const px = edge + depth * 0.62, top = floor - 1.7 * M;
  out += `<g stroke="${BLUE}" stroke-width="5" fill="none" stroke-linecap="round"><circle cx="${f(px)}" cy="${f(top + 14)}" r="13" fill="#ffffff"/>` +
    `<path d="M${f(px)} ${f(top + 27)}V${f(floor - height * M)}M${f(px - 22)} ${f(top + 62)}L${f(px)} ${f(top + 42)}L${f(px + 22)} ${f(top + 62)}"/></g>`;
  out += line(px, floor - height * M, px, floor, BLUE, 'stroke-width="5" stroke-dasharray="7 6"');
  out += text(px + 30, top + 20, "puller ahead,", { size: 16, fill: BLUE }) + text(px + 30, top + 40, `one of ${n}`, { size: 16, fill: BLUE });
  out += text(edge - 10, floor + 24, `block ${b.toFixed(1)} m wide,`, { size: 16, anchor: "end" }) + text(edge - 10, floor + 46, `${height.toFixed(2)} m high`, { size: 16, anchor: "end" });
  out += dim(edge, wall, floor + rise + 38, `step ${(depth / M).toFixed(2)} m`);
  out += text(24, floor + rise + 92, "No room to pass: blocks keep their order,", { size: 16 }) + text(24, floor + rise + 114, "and a block at its line holds up the next.", { size: 16 });
}

// B. Histogram of lines served on one step.
{
  const X = 520, Y0 = 400, Y1 = 110, hist = res.lines.step.histogram, keys = Object.keys(hist).map(Number);
  const lo = Math.min(...keys), hi = Math.max(...keys), slot = 620 / (hi - lo + 1), top = Math.ceil(Math.max(...Object.values(hist)) / 20) * 20;
  const y = (v) => Y0 - (v / top) * (Y0 - Y1);
  out += text(X - 40, 36, "B. Lines served by one step", { size: 22, bold: true });
  out += text(X - 40, 62, `${res.draws} sets of inputs. ${res.lines.step.with8OrMore} reach 8 lines or more.`, { size: 16, fill: SOFT });
  for (let v = 0; v <= top; v += 20) out += line(X, y(v), X + 620, y(v), "#e1e3e6", 'stroke-width="1"') + text(X - 8, y(v) + 5, v, { size: 15, fill: SOFT, anchor: "end" });
  for (let k = lo; k <= hi; k++) {
    const v = hist[k] ?? 0, x = X + (k - lo) * slot;
    out += rect(x + 3, y(v), slot - 6, Y0 - y(v), k >= 8 ? GOOD : BAD) + text(x + slot / 2, Y0 + 22, k, { size: 16, anchor: "middle" });
  }
  const at = X + (8 - lo) * slot;
  out += line(at, Y1 - 20, at, Y0, INK, 'stroke-width="2.5" stroke-dasharray="7 5"');
  out += text(at + 10, Y1 - 10, "8 lines: fewest tested", { size: 16 }) + text(at + 10, Y1 + 12, "that keep the lead", { size: 16 });
  out += text(X + 310, Y0 + 50, "lines served (sets on the left scale)", { size: 16, anchor: "middle" });
}

// C. Plan view of the three ways, to scale along the step.
{
  const M = 17, X = 150, LEN = 56, DOWN = 40;
  out += `<g transform="translate(0 ${DOWN})">`;
  out += text(24, 506, "C. Seen from above, to scale: two blocks in a row, middle values", { size: 22, bold: true });
  out += text(24, 532, "Numbered marks are lever lines. A step is half a block deep and a little more, so blocks overhang its edge.", { size: 16, fill: SOFT });
  const block = (x, y) => rect(X + (x - b / 2) * M, y, b * M, b * M, BLOCK, `stroke="${INK}" stroke-width="1.5"`);
  const row = (y, name, say, depth, front, draw) => {
    out += text(24, y + 18, name, { size: 19, bold: true }) + say.map((s, i) => text(24, y + 40 + i * 19, s, { size: 15, fill: SOFT })).join("");
    const top = y;
    out += rect(X, top, LEN * M, depth * M, STONE, `stroke="${JOINT}"`) + rect(X - 10, top - 4, 10, depth * M + 8, SOFT);
    out += line(X, top, X + LEN * M, top, INK, 'stroke-width="3"');
    out += text(X + LEN * M + 8, top, "wall side", { size: 14, fill: SOFT }) + text(X + LEN * M + 8, top + depth * M + 13, "open edge", { size: 14, fill: SOFT });
    for (let j = 1; (j - 0.5) * spacing < LEN - 1; j++) {
      const x = X + (j - 0.5) * spacing * M;
      out += line(x, top - 8, x, top, INK, 'stroke-width="3"') + text(x, top - 12, j, { size: 14, anchor: "middle" });
    }
    draw(top, front);
  };
  const g = (front) => b + 1 + front;
  const dots = (from, count, y) => Array.from({ length: count }, (_, i) => `<circle cx="${f(X + (from + (i + 1) * pitch) * M)}" cy="${f(y)}" r="4.5" fill="${BLUE}"/>`).join("");
  const front = rope.frontM.p50;
  // Rope: one block at line 5, the next held g behind.
  {
    const a = 5.5 * spacing, held = a - g(front);
    row(584, "Rope", [`${n} people`, "in single file"], stepDepth, front, (top) => {
      for (const x of [held, a]) {
        out += block(x, top) + line(X + (x + b / 2) * M, top + (b * M) / 2, X + (x + b / 2 + front - 1) * M, top + (b * M) / 2, BLUE, 'stroke-width="1.5"') + dots(x + b / 2, n, top + (b * M) / 2);
      }
      out += dim(X + held * M, X + a * M, top + b * M + 16, `at least ${g(front).toFixed(0)} m between blocks`);
    });
  }
  row(704, "Prying", ["crew at", "the block"], stepDepth, 1, (top) => {
    const a = 5.5 * spacing;
    for (const x of [a - g(1), a]) {
      out += block(x, top);
      for (const dx of [-b / 2 - 0.45, b / 2 + 0.45]) out += `<circle cx="${f(X + (x + dx) * M)}" cy="${f(top + (b * M) / 2)}" r="4.5" fill="${BLUE}"/>`;
    }
    out += dim(X + (a - g(1)) * M, X + a * M, top + b * M + 16, `${g(1).toFixed(1)} m`);
  });
  const wide = res.benchStone.widthM.p50, bf = bench.frontM.p50;
  row(826, "Bench", ["two abreast;", "waits inside"], wide, bf, (top) => {
    const a = 4.5 * spacing, lane = top + (wide - b) * M, held = a - g(bf);
    for (const j of [1, 5, 7]) out += block((j - 0.5) * spacing, top + 2);
    for (const x of [held, a + 2.2 * spacing]) {
      out += block(x, lane);
      const half = Math.ceil(n / 2);
      for (const dy of [0.32, 0.72]) out += dots(x + b / 2, Math.min(half, Math.floor((LEN - x - b / 2) / pitch)), lane + dy * b * M);
    }
    out += text(X + LEN * M, top + wide * M + 24, `${wide.toFixed(1)} m wide: pullers pass the waiting blocks`, { size: 16, anchor: "end" });
  });
  out += text(X - 14, 955, "ramp head at the left end", { size: 15, fill: SOFT });
  out += dim(X + 40.5 * M, X + 50.5 * M, 945, "10 m") + "</g>";
}

// D. Sets finished in 27 years.
{
  const X = 420, top = 1100, h = 40, x = (v) => X + (v / 180) * 700;
  out += text(24, 1064, `D. Sets of ${res.draws} finished within 27 years`, { size: 22, bold: true });
  const other = res.runs.step.othersMostIn27;
  const bars = [
    ["Lines only above the ramp", res.runs.control.in27, SOFT],
    ["+ step, rope", res.runs.rope.in27, BLUE],
    ["+ step, prying", res.runs.pry.in27, BLUE],
    ["+ one step, better of the two", res.runs.step.in27, res.runs.step.verdict === "the lead survives" ? GOOD : BAD],
    ["+ bench, with its stone set back", res.runs.bench.in27, BLUE],
    ["Best other way up", other, INK],
  ];
  bars.forEach(([name, v, colour], i) => {
    const y = top + i * h;
    out += text(X - 14, y + 22, name, { size: 18, anchor: "end", bold: name.startsWith("+ one") });
    out += rect(X, y + 4, x(v) - X, h - 12, colour) + text(x(v) + 10, y + 22, v, { size: 18, bold: true });
  });
  out += line(x(other), top - 8, x(other), top + bars.length * h - 6, INK, 'stroke-width="1.5" stroke-dasharray="5 4"');
  out += text(x(other) + 8, top - 10, `best other way, ${other}`, { size: 15 });
  const foot = top + bars.length * h;
  out += text(24, foot + 30, "Too close to call.", { size: 22, bold: true, fill: BAD });
  out += text(24, foot + 58, `By the plan's rule the lead survives (quickest in ${res.runs.step.fastest} of ${res.draws} sets; it needs more than ${res.draws / 2}). It is weakened when the`, { size: 18 });
  out += text(24, foot + 82, "narrowing face and lift times at each height are counted, when one line fewer is served, when the", { size: 18 });
  out += text(24, foot + 106, "nearest line is fed first, when prying runs at half pace, or when each line needs more room.", { size: 18 });
  out += text(24, foot + 134, "Simulated, under assumed inputs.", { size: 16, fill: SOFT });
}

const H = 1510;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="Helvetica, Arial, sans-serif" role="img" aria-label="A block fills the step. One step serves a middle of ${res.lines.step.p50} lever lines; ${res.lines.step.with8OrMore} of ${res.draws} sets reach 8. With one step, ${res.runs.step.in27} sets finish in 27 years, against ${res.runs.step.othersMostIn27} for the best other way.">
<rect width="${W}" height="${H}" fill="#ffffff"/>
${out}
</svg>
`;
fs.mkdirSync(new URL("img", here), { recursive: true });
fs.writeFileSync(new URL("img/result.svg", here), svg);
