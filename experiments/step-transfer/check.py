"""Independent check of the step-transfer study, written from PLAN.md.

Trains are moved along one side of the step as positions in time. No event
recursion is used. With --dt 0 (default) each move is as long as the time to
the next moment anything can change, so positions are exact. With --dt S the
clock runs on a fixed grid of S seconds; moves in which nothing can change are
taken in one go, which gives the same result as taking them one by one.

  python3 check.py run DRAWS --out OUT [--quick] [--dt S] [--procs 2]
  python3 check.py compare OUT TRACKS
  python3 check.py converge DRAWS [--n 10]

q(J) is blocks per second on one side: the mean over 200 rounds after 50
warm-up rounds. Once the whole state at the start of a round repeats, the
remaining round starts are filled in from that cycle and the run stops.

compare expects JSON lines with id, served {rope, pry, bench} and, for some
draws, q {rope, pry, bench}, each a list for J = 1, 2, ... (a {J: q} object
also works, as do rope, pry and bench at top level, servedRope or qRope).
"""
import argparse
import json
import math
import sys
import time
from multiprocessing import Pool

G = 9.81
WAYS = ("rope", "pry", "bench")
MAXJ = 40
WARM, ROUNDS = 50, 200
EPS = 1e-9


def simulate(J, spacing, g, v, handoff, I, T1, bench, dt=0.0,
             place_free_after=None, info=None):
    """q(J): long-run blocks per second on one side."""
    if v <= 0:
        return 0.0
    if place_free_after is None:
        place_free_after = T1
    tol = 1e-7
    target = [(j - 0.5) * spacing for j in range(1, J + 1)]
    lift_ok = [0.0] * J          # earliest start of the next lift at a line
    place_empty = [0.0] * J      # bench: waiting place free from
    pos, line, leave = [], [], []   # trains on the step, front first
    t = 0.0
    nxt = J - 1                  # line index of the next block to enter
    seen = {}
    starts = []

    def grid(x):
        return x if not dt else math.ceil(x / dt - 1e-7) * dt

    for _ in range(50_000_000):
        # everything that happens at this instant
        new_round = False
        changed = True
        while changed:
            changed = False
            i = 0
            while i < len(pos):
                j = line[i]
                if leave[i] is None and pos[i] >= target[j] - tol:
                    pos[i] = target[j]
                    free = t + handoff
                    if bench:
                        moved = grid(max(free, place_empty[j]))
                        start = grid(max(moved, lift_ok[j]))
                        place_empty[j] = start + place_free_after
                        leave[i] = moved
                    else:
                        start = grid(max(free, lift_ok[j]))
                        leave[i] = grid(start + T1)
                    lift_ok[j] = start + I
                    changed = True
                if leave[i] is not None and leave[i] <= t + tol:
                    del pos[i], line[i], leave[i]
                    changed = True
                    continue
                i += 1
            if not pos or pos[-1] >= g - tol:
                if nxt == J - 1:
                    new_round = True
                pos.append(0.0)
                line.append(nxt)
                leave.append(None)
                nxt = nxt - 1 if nxt else J - 1
                changed = True

        if new_round:
            starts.append(t)
            key = (tuple(line),
                   tuple(round(p, 5) for p in pos),
                   tuple(-1.0 if x is None else round(x - t, 5) for x in leave),
                   tuple(round(x - t, 5) if x > t else 0.0 for x in lift_ok),
                   tuple(round(x - t, 5) if x > t else 0.0 for x in place_empty))
            n = len(starts) - 1
            if key in seen:
                # every later round start follows from the cycle
                m = seen[key]
                p, length = n - m, t - starts[m]
                if info is not None:
                    info.update(rounds=n, period=p)

                def at(k):
                    if k <= n:
                        return starts[k]
                    turns, rest = divmod(k - m, p)
                    return starts[m + rest] + turns * length
                return ROUNDS * J / (at(WARM + ROUNDS) - at(WARM))
            seen[key] = n
            if n == WARM + ROUNDS:
                if info is not None:
                    info.update(rounds=n, period=0)
                return ROUNDS * J / (t - starts[WARM])

        # who can move, and for how long until something changes
        wait = math.inf
        moving = []
        ahead_moves = True
        ahead = None
        for i in range(len(pos)):
            p = pos[i]
            if leave[i] is not None:
                ahead_moves = False
                wait = min(wait, leave[i] - t)
            else:
                stop = target[line[i]]
                if ahead is not None and not ahead_moves:
                    stop = min(stop, pos[ahead] - g)
                if stop - p > tol:
                    moving.append((i, stop))
                    wait = min(wait, (stop - p) / v)
                    ahead_moves = True
                else:
                    ahead_moves = False
            ahead = i
        if ahead_moves and pos[-1] < g - tol:
            wait = min(wait, (g - pos[-1]) / v)
        if not math.isfinite(wait):
            raise RuntimeError("step is locked")
        if dt:
            wait = max(1, math.ceil(wait / dt - 1e-7)) * dt
        t += wait
        move = v * wait
        for i, stop in moving:
            # a follower of a train that stopped during this move stops too
            if i:
                stop = min(stop, pos[i - 1] - g) if leave[i - 1] is None else stop
            pos[i] = min(pos[i] + move, stop)
    raise RuntimeError("too many moves")


ALIASES = {"b": ("b", "block", "blockSide"), "m": ("m", "mass"),
           "T1": ("T1", "t1", "firstLift"), "I": ("I", "interval"),
           "above": ("linesAboveRamp", "above"),
           "side": ("sideAtHandover", "side"), "rampWidth": ("rampWidth",)}


def flatten(raw):
    d = {}
    for k in ("p", "inputs", "derived"):
        if isinstance(raw.get(k), dict):
            d.update(raw[k])
    d.update({k: v for k, v in raw.items() if not isinstance(v, dict)})
    for name, keys in ALIASES.items():
        for k in keys:
            if k in d:
                d[name] = d[k]
                break
    return d


def verify(d):
    """Recompute what can be recomputed and fail on a mismatch."""
    def close(a, b, what):
        if abs(a - b) > 1e-6 * max(1.0, abs(b)):
            raise AssertionError(f"draw {d.get('id')}: {what} {a} != {b}")
    if "footprint" in d:
        close(d["b"], math.sqrt(d["footprint"]), "block side")
    if "reach" in d and "spacing" in d:
        close(d["spacing"], d["b"] + 2 * d["reach"], "spacing")
        close(d["above"], math.floor(d["rampWidth"] / d["spacing"]), "lines above")
    if "handover" in d:       # base 230.3 m, height 146.6 m
        close(d["side"], 230.3 * (1 - d["handover"] / 146.6), "side")
    if not d["rampWidth"] < d["side"]:
        raise AssertionError(f"draw {d.get('id')}: no room")


def way_rules(d, way):
    """Clear step ahead (f), speed and whether it is a bench."""
    n = math.ceil(d["stepStart"] * d["mu"] * d["m"] * 1000 * G / d["pull"] - EPS)
    haul = d["speed"] * d["stepPace"]
    if way == "rope":
        return 1 + n * d["pitch"], haul, False
    if way == "pry":
        return 1.0, 0.19 / 20 * d["pryPace"] / max(1.0, d["m"] / 2.5), False
    return 1 + math.ceil(n / 2) * d["pitch"], haul, True


def lines_that_fit(spacing, b, f, room):
    n = math.floor((room - b / 2 - f) / spacing + 0.5 + EPS)
    return max(0, min(MAXJ, n))


def serve(d, way, dt=0.0, place_at_start=False, info=None):
    d = d if "side" in d else flatten(d)
    f, v, bench = way_rules(d, way)
    b = d["b"]
    spacing = d.get("spacing", b + 2 * d.get("reach", 0))
    room = (d["side"] - d["rampWidth"]) / 2
    J = lines_that_fit(spacing, b, f, room)
    handoff = d["handoff"] * 60
    q = []
    for j in range(1, J + 1):
        q.append(simulate(j, spacing, b + 1 + f, v, handoff, d["I"], d["T1"],
                          bench, dt, 0.0 if place_at_start else None, info))
    e = max(q, default=0.0) * d["I"]
    above = d["above"]
    served = max(above, math.floor(above + 2 * e + 1e-7))
    return {"served": served, "q": q, "e": e}


def run_draw(job):
    index, raw, dt, place_at_start = job
    d = flatten(raw)
    verify(d)
    out = {"id": d["id"], "served": {}, "e": {}, "above": d["above"]}
    if index < 20:
        out["q"] = {}
    for way in WAYS:
        r = serve(d, way, dt, place_at_start)
        out["served"][way] = r["served"]
        out["e"][way] = r["e"]
        if index < 20:
            out["q"][way] = r["q"]
    return out


def read_lines(path):
    with open(path) as fh:
        return [json.loads(x) for x in fh if x.strip()]


def summary(rows):
    def dist(values):
        s = sorted(values)
        n = len(s)
        counts = {}
        for x in s:
            counts[x] = counts.get(x, 0) + 1
        return (f"min {s[0]} p10 {s[n // 10]} median {s[n // 2]} "
                f"p90 {s[9 * n // 10]} max {s[-1]}; 8 or more "
                f"{sum(x >= 8 for x in s)}/{n} ({100 * sum(x >= 8 for x in s) / n:.1f}%)\n"
                f"    counts {counts}")
    print("above  ", dist([r["above"] for r in rows]))
    for way in WAYS:
        print(f"{way:7}", dist([r["served"][way] for r in rows]))
    print("onestep", dist([max(r["served"]["rope"], r["served"]["pry"]) for r in rows]))


def cmd_run(a):
    draws = read_lines(a.draws)
    if a.quick:
        draws = draws[:20]
    jobs = [(i, d, a.dt, a.place_at_start) for i, d in enumerate(draws)]
    t0 = time.time()
    with Pool(min(2, a.procs)) as pool:
        rows = pool.map(run_draw, jobs, chunksize=1)
    with open(a.out, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    summary(rows)
    print(f"{len(rows)} draws in {time.time() - t0:.1f} s, wrote {a.out}")


def pick(row, name, way):
    v = row.get(name)
    if isinstance(v, dict) and way in v:
        return v[way]
    aliases = {"pry": ("pry", "prying"), "rope": ("rope",), "bench": ("bench",)}
    for w in aliases[way]:
        if isinstance(v, dict) and w in v:
            return v[w]
        for k in (name + w.capitalize(), f"{name}_{w}"):
            if k in row:
                return row[k]
        if isinstance(row.get(w), dict) and name in row[w]:
            return row[w][name]
        if name == "served" and isinstance(row.get(w), int):
            return row[w]
    return None


def as_list(q):
    if isinstance(q, dict):
        return [q[k] for k in sorted(q, key=int)]
    if q and isinstance(q[0], dict):
        return [x["q"] for x in sorted(q, key=lambda x: x["J"])]
    return q


def compare(mine, theirs):
    other = {r["id"]: r for r in theirs}
    ok = True
    for way in WAYS:
        n = same = far = missing = qn = qbad = 0
        worst = 0.0
        for r in mine:
            o = other.get(r["id"])
            s = None if o is None else pick(o, "served", way)
            if s is None:
                missing += 1
                continue
            n += 1
            diff = abs(r["served"][way] - s)
            same += diff == 0
            far += diff > 1
            if "q" in r:
                a, b = r["q"][way], as_list(pick(o, "q", way))
                if b is None:
                    continue
                qn += 1
                if len(a) != len(b):
                    qbad += 1
                    print(f"  {way} draw {r['id']}: q has {len(a)} vs {len(b)} values")
                    continue
                for x, y in zip(a, b):
                    rel = abs(x - y) / max(abs(x), abs(y), 1e-30)
                    worst = max(worst, rel)
                    qbad += rel > 0.01
        share = same / n if n else 0.0
        need_q = min(20, len(mine))
        good = n and not missing and share >= 0.98 and not far and not qbad and qn >= need_q
        ok = ok and bool(good)
        print(f"{way}: served same {same}/{n} ({100 * share:.2f}%), off by >1 {far}, "
              f"missing {missing}, q draws {qn}, q beyond 1% {qbad}, "
              f"worst q {100 * worst:.3f}% -> {'pass' if good else 'FAIL'}")
    return ok


def cmd_converge(a):
    draws = [flatten(d) for d in read_lines(a.draws)[:a.n]]
    exact = [{w: serve(d, w) for w in WAYS} for d in draws]
    for dt in (2.0, 1.0, 0.25):
        worst, changed, t0 = 0.0, 0, time.time()
        for d, ref in zip(draws, exact):
            for w in WAYS:
                r = serve(d, w, dt)
                changed += r["served"] != ref[w]["served"]
                for x, y in zip(r["q"], ref[w]["q"]):
                    worst = max(worst, abs(x - y) / y)
        print(f"dt {dt} s: worst q difference from exact {100 * worst:.3f}%, "
              f"served counts changed {changed}/{3 * len(draws)}, {time.time() - t0:.0f} s")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("draws")
    r.add_argument("--out", required=True)
    r.add_argument("--quick", action="store_true", help="first 20 draws")
    r.add_argument("--dt", type=float, default=0.0)
    r.add_argument("--procs", type=int, default=2)
    r.add_argument("--place-at-start", action="store_true",
                   help="bench waiting place is free when the lift starts, not when it ends")
    c = sub.add_parser("compare")
    c.add_argument("mine")
    c.add_argument("tracks")
    k = sub.add_parser("converge")
    k.add_argument("draws")
    k.add_argument("--n", type=int, default=10)
    a = p.parse_args(argv)
    if a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "converge":
        cmd_converge(a)
    else:
        sys.exit(0 if compare(read_lines(a.mine), read_lines(a.tracks)) else 1)


if __name__ == "__main__":
    main()
