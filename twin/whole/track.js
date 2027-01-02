// SPDX-License-Identifier: Apache-2.0
// Traffic on the step and lever lines served. Pure functions. No dependencies.
// Rules: experiments/step-transfer/PLAN.md, "Traffic rule". Events are computed, not stepped in time.

const G = 9.81;
export const MAX_LINES = 40; // lines on one side at most
export const WARM = 50, ROUNDS = 200;
// q * I comes from differences of long times, so a whole number of lines is met within rounding.
const WHOLE = 1e-7;

// The three ways to move a block sideways. mass in tonnes, p holds the drawn inputs.
// front is the clear step needed ahead of the block (m), speed in m/s.
export const pullers = (p, mass) => Math.ceil((p.stepStart * p.mu * mass * 1000 * G) / p.pull);
export function mover(way, p, mass) {
  if (way === "pry") return { front: 1, speed: ((0.19 / 20) * p.pryPace) / Math.max(1, mass / 2.5), people: null };
  const n = pullers(p, mass), ranks = way === "bench" ? Math.ceil(n / 2) : n; // two abreast on a bench
  return { front: 1 + ranks * p.pitch, speed: p.speed * p.stepPace, people: n };
}
export const benchWidth = (p, block) => 2 * block + p.pass;

// Lines that fit on one side: line j is centered at (j - 1/2) * spacing and needs x + b/2 + f <= room.
export function fits(room, block, front, spacing) {
  const j = Math.floor((room - block / 2 - front) / spacing + 0.5 + 1e-9);
  return Math.max(0, Math.min(MAX_LINES, j));
}

// One side with J lines. g is the least distance between two block centres, speed in m/s (Infinity is allowed),
// handoff, I (between lifts at one line) and T1 (first lift) in seconds. bench: blocks wait beside the way.
// A block that moves freely is at x at time x / speed + delay. Its delay only steps up, so it is kept as a list
// of [position, delay]: the delay holds beyond that position. Returns blocks per second, in the long run.
export function sideFlow({ J, spacing, g, speed, handoff, I, T1, bench = false, nearFirst = false }) {
  if (!(speed > 0) || J < 1) return 0;
  const lag = g / speed, lifted = new Array(J + 1).fill(-Infinity), emptied = new Array(J + 1).fill(0);
  let ahead = [], from = 0, to = 0;
  const jumps = [];
  for (let round = 1; round <= WARM + ROUNDS; round++)
    for (let n = 0; n < J; n++) {
      const j = nearFirst ? n + 1 : J - n, stop = (j - 0.5) * spacing;
      jumps.length = 0;
      for (const a of ahead) {
        // Follow the passing times of the block ahead, g behind it, while it is still on the way: only as far as
        // g short of its stop. A block that stops less than g from the ramp head has no such stretch.
        const short = a.stop - g;
        if (short >= 0)
          for (const [x, d] of a.jumps) {
            const at = Math.max(0, x - g);
            if (at < stop) jumps.push([at, d + lag]);
          }
        // Beyond that point: wait until it is gone, off the step or into its waiting place.
        const wait = Math.max(0, short);
        if (short < stop) jumps.push([wait, a.clear - wait / speed]);
      }
      jumps.sort((u, v) => u[0] - v[0]);
      const mine = [];
      let delay = 0, start = 0;
      for (const [x, d] of jumps) {
        if (x === 0) start = Math.max(start, d);
        if (d <= delay) continue;
        delay = d;
        if (mine.length && mine[mine.length - 1][0] === x) mine[mine.length - 1][1] = d;
        else mine.push([x, d]);
      }
      const free = stop / speed + delay + handoff; // stopped at its line and freed
      let clear, lift;
      if (bench) {
        clear = Math.max(free, emptied[j]); // moves into the waiting place when that is empty
        lift = Math.max(clear, lifted[j] + I);
        emptied[j] = lift + T1;
      } else {
        lift = Math.max(free, lifted[j] + I);
        clear = lift + T1;
      }
      lifted[j] = lift;
      // Later blocks start after `start`, so older blocks that are gone by then cannot hold them.
      ahead = ahead.filter((a) => a.clear + lag > start);
      ahead.push({ stop, clear, jumps: mine });
      if (n === J - 1) {
        if (round === WARM) from = lift;
        if (round === WARM + ROUNDS) to = lift;
      }
    }
  return (ROUNDS * J) / (to - from);
}

// The most any J up to `upTo` feeds, from the list of q. A J within rounding of the best does not count as better.
export function feed(q, I, upTo = q.length) {
  let e = 0, J = 0;
  for (let n = 1; n <= Math.min(upTo, q.length); n++) if (q[n - 1] * I > e + 1e-9) [e, J] = [q[n - 1] * I, n];
  return { e, J };
}
export const linesFrom = (above, e) => Math.max(above, Math.floor(above + 2 * e + WHOLE));

// Lines served for one draw and one way. The step feeds e = max over J of q(J) * I full lines on each side.
// above: lines above the ramp. room: step on each side of the ramp head (m).
export function served({ above, room, block, spacing, front, speed, handoff, I, T1, bench = false, nearFirst = false }) {
  const most = fits(room, block, front, spacing), g = block + 1 + front, q = [];
  for (let n = 1; n <= most; n++) q.push(sideFlow({ J: n, spacing, g, speed, handoff, I, T1, bench, nearFirst }));
  const { e, J } = feed(q, I);
  return { lines: linesFrom(above, e), e, J, most, q };
}
