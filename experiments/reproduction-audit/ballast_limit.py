# SPDX-License-Identifier: Apache-2.0
"""Does the human-ballast verdict hold under the 200 N limit used elsewhere?

Imports human_ballast.py and changes nothing in it. Two rules are added one at
a time, to both sides of the comparison alike:
  limit  nobody pulls more than 200 N, so crews grow until they can (T-005);
  climb  80 W must also lift each person's own body, for haulers and for riders
         who climb back (T-012 charges 629 s for this).
A third switch, full, gives the partial family the boarding time, the 0.35 m/s
lift speed and the empty-car return that the script already charges to pure
riding. It works against ballast.
Standard library only, deterministic. Run: python3 ballast_limit.py [--svg]
"""
import math
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "human-ballast"))
import human_ballast as hb  # noqa: E402

LIMIT_N, POWER_W = 200, 80
NOMINAL = {"mu": .20, "post": .08, "load_min": 5, "board_min": 4,
           "unload_min": 3, "alight_min": 3, "climb_ms": .5}
RULES = {"as published": (None, False), "limit": (LIMIT_N, False),
         "limit and climb": (LIMIT_N, True)}
ASSIST, SETS = range(0, 59, 2), (1, 2, 3)


def crew_for(force, limit):
    """At least the published 48, who also load and unload."""
    return max(hb.HAUL_CREW, math.ceil(force / limit)) if limit else hb.HAUL_CREW


def haul_minutes(force, crew, climb):
    """Time up the face; with climb, power also lifts the crew itself."""
    own = crew * hb.RIDER_KG * hb.G * hb.SN if climb else 0
    return hb.SLOPE / min(.65, crew * POWER_W / (force + own)) / 60


def walking(s, limit=None, climb=False):
    """Stones per worker-hour, people, newtons per person."""
    force = hb.PAYLOAD * hb.G * (hb.SN + s["mu"] * hb.CS)
    crew = crew_for(force, limit)
    cycle = s["load_min"] + haul_minutes(force, crew, climb) + \
        s["unload_min"] + hb.SLOPE / 60
    return 60 / cycle / crew, crew, force / crew


def partial(s, assist, sets, limit=None, climb=False, full=False):
    """Same family as hb.simulate('partial'), with the crew no longer fixed."""
    net = hb.need_n(s["mu"], s["post"]) - \
        (assist * hb.RIDER_KG + hb.CAR_KG) * hb.per_kg(s["mu"])
    crew = crew_for(net, limit)
    haul = haul_minutes(net, crew, climb) if net > 0 else hb.SLOPE / .35 / 60
    back = hb.RIDER_KG * hb.G * hb.H / POWER_W / 60 if climb else \
        hb.SLOPE / s["climb_ms"] / 60
    crew_cycle = s["load_min"] + haul + s["unload_min"] + hb.SLOPE / 60
    rider_cycle = haul + s["alight_min"] + back
    if full:
        haul = max(haul, hb.SLOPE / .35 / 60)
        crew_cycle = max(s["load_min"], s["board_min"]) + 1.7 * haul + \
            max(s["unload_min"], s["alight_min"])
        rider_cycle = s["board_min"] + haul + s["alight_min"] + back
    people = crew + assist * sets
    return 60 / max(crew_cycle, rider_cycle / sets) / people, people, net / crew


def riding(s, climb=False):
    """Best of the published pure-riding family for one lane."""
    s = dict(s)
    if climb:
        s["climb_ms"] = hb.SLOPE / (hb.RIDER_KG * hb.G * hb.H / POWER_W)
    best = 0
    for riders in (60, 65, 70):
        for pool in (1, 1.5, 2, 3):
            stones, people = hb.simulate("riders", [1, riders, .35, 2, pool, 0], s)
            best = max(best, stones / people / 8)
    return best


def best_partial(s, limit=None, climb=False, full=False):
    return max((partial(s, a, k, limit, climb, full) + (a, k)
                for a in ASSIST for k in SETS), key=lambda r: r[0])


def table():
    """One row per rule. The design is chosen at nominal values, then fixed."""
    rows, scenarios = [], hb.lhs(300, 99)
    for name, (limit, climb) in RULES.items():
        w, crew, newtons = walking(NOMINAL, limit, climb)
        row = {"rule": name, "walking": w, "crew": crew, "newtons": newtons,
               "riding": riding(NOMINAL, climb)}
        for full in (False, True):
            p, people, _, assist, sets = best_partial(NOMINAL, limit, climb, full)
            key = "full" if full else "partial"
            row[key] = p
            row[key + "_design"] = f"{people} people, {assist} riding x {sets}"
            row[key + "_wins"] = sum(
                partial(s, assist, sets, limit, climb, full)[0] >
                walking(s, limit, climb)[0] for s in scenarios)
        rows.append(row)
    return rows


def curves(limits=range(200, 481, 10)):
    """Stones per worker-hour against the pull allowed per person."""
    ride = riding(NOMINAL)
    return [(n, walking(NOMINAL, n)[0], best_partial(NOMINAL, n)[0],
             best_partial(NOMINAL, n, full=True)[0], ride) for n in limits]


def svg():
    rows = curves()
    x = lambda n: 46 + (n - 200) / 280 * 300            # noqa: E731
    y = lambda v: 292 - v / .08 * 210                    # noqa: E731
    style = (("Walking down", "#b4501e", 1, "", (305, -14)),
             ("Some ride", "#1f5f8b", 2, "", (90, -9)),
             ("Some ride, full lift cycle", "#1f5f8b", 3, "5 4", (262, 16)),
             ("Everyone rides", "#555", 4, "2 4", (262, -8)))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 340" '
           'font-family="system-ui,sans-serif" font-size="12" role="img" aria-labelledby="t d">',
           '<title id="t">Stones per worker-hour against the pull allowed per person</title>',
           '<desc id="d">Walking down falls below partial riding once each person may '
           'pull less than about 310 newtons, or 255 with the full lift cycle.</desc>',
           '<rect width="360" height="340" fill="#fff"/>',
           '<text x="10" y="20" font-size="14" font-weight="600">Who wins depends on how hard people pull</text>',
           '<text x="10" y="38" fill="#444">Stones per worker-hour, nominal inputs</text>']
    for v in (0, .02, .04, .06, .08):
        out.append(f'<path d="M46 {y(v):.1f}H346" stroke="#ddd"/>'
                   f'<text x="40" y="{y(v) + 4:.1f}" text-anchor="end" fill="#444">{v:.2f}</text>')
    for n, label in ((200, "200 N, used"), (465, "465 N, used")):
        anchor = "start" if n == 200 else "end"
        out.append(f'<path d="M{x(n):.1f} 66V292" stroke="#999" stroke-dasharray="2 3"/>'
                   f'<text x="{x(n) + (3 if n == 200 else -3):.1f}" y="62" text-anchor="{anchor}" '
                   f'fill="#444">{label} {"elsewhere" if n == 200 else "here"}</text>')
    for name, colour, k, dash, (lx, dy) in style:
        points = " ".join(f"{x(r[0]):.1f},{y(r[k]):.1f}" for r in rows)
        near = min(rows, key=lambda r: abs(x(r[0]) - lx + 40))
        out.append(f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="2.5"'
                   + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
                   f'<text x="{min(lx, 346)}" y="{y(near[k]) + dy:.1f}" text-anchor="{"end" if lx > 300 else "middle"}" '
                   f'fill="{colour}">{name}</text>')
    for n in (200, 300, 400):
        out.append(f'<text x="{x(n):.1f}" y="309" text-anchor="middle" fill="#444">{n}</text>')
    out.append('<text x="196" y="328" text-anchor="middle" fill="#444">Most each person may pull, N</text></svg>')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if "--svg" in sys.argv:
        Path(__file__).with_name("ballast-limit.svg").write_text(svg(), encoding="utf-8")
    for r in table():
        print(f"{r['rule']}: walking {r['walking']:.4f} ({r['crew']} people, "
              f"{r['newtons']:.0f} N each), pure riding {r['riding']:.4f}")
        for key in ("partial", "full"):
            print(f"  {key}: {r[key]:.4f} ({r[key + '_design']}), "
                  f"ahead in {r[key + '_wins']} of 300 scenarios")
