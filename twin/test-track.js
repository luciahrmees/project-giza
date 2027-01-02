// Moving stone along a step: checks 3 and 4 of experiments/step-transfer/PLAN.md, and the control on a few draws.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { simulate } from "./whole/engine.js";
import { fits, mover, served, sideFlow } from "./whole/track.js";
import { capRun, derive, draws, track, WAYS } from "../experiments/step-transfer/study.mjs";
import { leverOpt, leverWay, FULL } from "../experiments/lever-lines/study.mjs";

const near = (a, b, tol = 1e-6) => assert.ok(Math.abs(a - b) <= tol, `${a} is not ${b}`);

// Check 3. No travel, no handoff and no first lift: a side feeds as many lines as it has.
const free = { above: 3, room: 60, block: 1.3, spacing: 4.5, front: 10, speed: Infinity, handoff: 0, I: 900, T1: 0 };
for (const bench of [false, true]) {
  const x = served({ ...free, bench });
  assert.equal(x.most, fits(free.room, free.block, free.front, free.spacing));
  assert.ok(x.most > 5);
  near(x.e, x.most);
  assert.equal(x.lines, 3 + 2 * x.most);
}
// One line: 1/q is the larger of I and the time for one block to clear and the next to arrive.
// The next one waits g behind the block at its line, or at the ramp head if that is nearer.
for (const [spacing, g] of [[6, 2], [6, 13]])
  for (const I of [10, 1000]) {
    const speed = 0.1, handoff = 60, T1 = 200;
    const cycle = Math.min(g, spacing / 2) / speed + handoff + T1;
    near(1 / sideFlow({ J: 1, spacing, g, speed, handoff, I, T1 }), Math.max(I, cycle));
  }
// On a bench the next block can move in when the first lift at the line is over.
near(1 / sideFlow({ J: 1, spacing: 6, g: 2, speed: 0.1, handoff: 60, I: 10, T1: 200, bench: true }), 200);

// On a bench, a block gone into the waiting place holds nobody. Here it stops 3 m from the ramp head and the
// next would be 13 m behind it: the next still starts when it has gone, not when a train would have moved on.
near(1 / sideFlow({ J: 1, spacing: 6, g: 13, speed: 0.1, handoff: 60, I: 10, T1: 10, bench: true }), 30 + 60);
// The same in a full case, draw 4 with seven lines on a bench. The first comparison with check.py failed here.
{
  const { id, p } = draws(5)[4];
  near(7 / track("bench", p, derive(id, p)).q[6], 1051.785, 0.01);
}

// Check 4. Speed zero feeds no extra line. A longer first lift never feeds more, nor does a wider spacing.
for (const { id, p } of draws(4)) {
  const d = derive(id, p);
  const room = (d.sideAtHandover - d.rampWidth) / 2;
  for (const way of WAYS) {
    const m = mover(way, p, d.mass), base = { above: d.linesAboveRamp, room, block: d.block, spacing: d.spacing,
      front: m.front, speed: m.speed, handoff: p.handoff * 60, I: d.I, T1: d.T1, bench: way === "bench" };
    assert.equal(served({ ...base, speed: 0 }).lines, d.linesAboveRamp);
    const now = served(base);
    if (way !== "bench") for (const times of [1.5, 3]) assert.ok(served({ ...base, T1: times * d.T1 }).lines <= now.lines);
    for (const more of [0.5, 2]) {
      const spacing = d.spacing + more;
      assert.ok(served({ ...base, spacing, above: Math.max(1, Math.floor(d.rampWidth / spacing)) }).lines <= now.lines);
    }
  }
}

// Check 1, a few draws. Lines only above the ramp repeats the published column over-ramp, also as a cap.
{
  const table = (name) => {
    const [head, ...rows] = readFileSync(new URL(`../experiments/lever-lines/${name}`, import.meta.url), "utf8").trim().split("\n").map((x) => x.split(","));
    return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
  };
  const over = table("variants.csv"), runs = table("runs.csv");
  const year = (r) => (Number.isFinite(r.years) ? +r.years.toFixed(3) : ">100");
  const saved = (v) => (v === ">100" ? v : +v);
  for (const { id, p } of draws(2)) {
    const cache = {}, d = derive(id, p, cache);
    const control = simulate("levers", p, { seed: 4500 + id, levers: leverOpt(id, { ...FULL, overRamp: true }, cache) });
    assert.equal(year(control), saved(over.find((r) => +r.draw === id)["over-ramp"]), `control ${id}`);
    const capped = capRun(id, p, d.linesAboveRamp, {}, cache);
    assert.equal(capped.years, control.years);
    assert.equal(capped.lastStone, control.lastStone);
    // A cap given as a function of height, and no extra hours, is the same run.
    const asked = capRun(id, p, () => d.linesAboveRamp, { extraHours: () => 0 }, cache);
    assert.deepEqual([asked.years, asked.lastStone], [control.years, control.lastStone]);

    // Without bench and oneFace, and with a bench of zero, nothing changes by a bit.
    const full = simulate("levers", p, { seed: 4500 + id, levers: leverOpt(id, FULL, cache) });
    const off = simulate("levers", p, { seed: 4500 + id, levers: leverOpt(id, { ...FULL, bench: 0, oneFace: false }, cache) });
    assert.equal(year(full), saved(runs.find((r) => +r.draw === id && r.proposal === "levers").full));
    assert.deepEqual([off.years, off.lastStone, off.infill, off.blocks], [full.years, full.lastStone, full.infill, full.blocks]);
  }
}

// The bench sets back one face: more stones are left out, never more than a course holds.
{
  const { id, p } = draws(1)[0], cache = {};
  const a = leverWay(p, id, FULL, cache), b = leverWay(p, id, { ...FULL, bench: 3.5 }, cache), far = leverWay(p, id, { ...FULL, bench: 1e6 }, cache);
  // Each call makes its own courses, so each set of rules gets its own.
  const shares = (x) => x.cs.slice(x.w.first).map((c) => x.w.omitted(c));
  const [none, some, all] = [shares(a), shares(b), shares(far)];
  assert.ok(some.every((v, i) => v[0] >= none[i][0] && v[1] === none[i][1]));
  assert.ok(some.some((v, i) => v[0] > none[i][0]));
  assert.ok(all.every((v) => v[0] <= 1));
  for (const z of [60, 120, 145]) {
    const one = leverWay(p, id, { ...FULL, oneFace: true }, cache).w.lines(z);
    assert.equal(one, Math.max(1, Math.floor((230.3 * (1 - z / 146.6)) / a.w.spacing)));
  }
  // The same draw gives the same tracks.
  const d = derive(id, p, cache);
  assert.deepEqual(track("rope", p, d).q, track("rope", p, d).q);
}
console.log("step transfer: checks 3 and 4, the control and the default-off identity pass");
