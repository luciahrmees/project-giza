# SPDX-License-Identifier: Apache-2.0
"""What the audit runs and which numbers it compares.

A number is a tuple (file, quote, where).
  quote  text that must stand in the file. Numbers in [[double brackets]] are
         compared with the output, each to half a unit in its last digit.
  where  how to find them in the output: a regular expression with one group per
         number, or a function of the output object defined in audit.py.
Mutations are (file, old text, new text). Each must make the check fail.
"""
REG = "experiments/registry.md"
GC, CLOCK, LANE = ("experiments/gc/README.md",
                   "experiments/construction-clock/README.md",
                   "experiments/lane-tools/README.md")
BALLAST, BED = ("experiments/human-ballast/README.md",
                "experiments/bedrock-makespan/README.md")
PY = "python3 experiments/reproduction-audit/probes.py "
PROBE = "node experiments/reproduction-audit/probes.mjs "
F = r"(-?[\d.]+(?:e[-+]\d+)?)"


def keys(*names):
    """Values from the JSON object printed by the last command."""
    return lambda o: [o.json[n] for n in names]


def cells(path, column, *filters):
    """One value per filter, read from a CSV written by the experiment."""
    return lambda o: [o.cell(path, column, **f) for f in filters]


def scaled(pattern, *factors):
    return lambda o: [v * f for v, f in zip(o.find(pattern), factors)]


CREWS = "experiments/construction-clock/"
TOOLS = "experiments/lane-tools/"


def crews(policy, *counts, **more):
    return cells(CREWS + "extensions.csv", "delivered",
                 *(dict(test="crews", policy=policy, crews=c, **more) for c in counts))


def stress(column="median", **f):
    return cells(CREWS + "stress.csv", column, f)


def lane(stress_name, *designs, reset="2"):
    want = [{"design": d, "stress": stress_name} for d in designs]
    for w in want:
        if "8 crews" not in w["design"]:
            w["reset_min"] = reset
    return cells(TOOLS + "results.csv", "median", *want)


def people(reset):
    return cells(TOOLS + "workforce.csv", "people",
                 *(dict(design=d, reset_min=reset) for d in
                   ("drums, 20 cm radius", "levers, 20 cm radius", "Hodges lever")))


C8, DRUM, LEVER = "8 crews, alternating", "drums, 20 cm radius", "levers, 20 cm radius"

# Registry entries without a row, and why.
NOT_COVERED = {
    "Cinema 01": "an illustrated synthesis with no computed result",
    "Reproduction audit": "this audit",
    "Muon ramp search": "downloads a published figure and takes about 16 CPU minutes; compared by hand",
}

EXPERIMENTS = [
    dict(id="EXP-001", heading="EXP-001", cpu=0.1,
         run=["python3 experiment.py"],
         numbers=[
             ("docs/04-lift.md", "b²H/3 ≈ [[2.592]] million m³", scaled(r"'volume_m3': " + F, 1e-6)),
             ("docs/04-lift.md", "MgH/4 ≈ **[[2.121]] TJ**", r"'energy_TJ': " + F),
             ("docs/04-lift.md", "that is **[[9.82]] kW**", r"'power_kW': " + F)],
         mutations=[("experiment.py", "146.6", "147.0")]),
    dict(id="EXP-003B", heading="EXP-003B", cpu=0.2,
         run=["node test_interior.cjs"],
         numbers=[
             (REG, "including [[38,070]] equal-density rays", F + " rays passed"),
             ("docs/13-synthetic.md", "| Delivered volume | 2,591,795 m³ | [[2,123,456]] m³ |", r"built: " + F),
             ("docs/13-synthetic.md", "| Ideal vertical work | [[2.143]] TJ | [[2.061]] TJ |",
              lambda o: o.find(r"reference: " + F) + o.find(r"work: " + F)),
             ("docs/13-synthetic.md", "The volume falls by **[[18.07]]%**", r"share: " + F)],
         mutations=[("web/interior.js", "H=146.6", "H=146.7")]),
    dict(id="CAM-002", heading="CAM-002 / CAM-003 and EXP-004A", cpu=1.8,
         run=["cd twin && node sweep.js hill", PROBE + "hill"],
         numbers=[
             ("docs/15-twin.md", "Of [[1,811,565]] cases, [[1,166,622]] fit",
              lambda o: o.find(r"total: " + F) + o.find(r"valid: " + F)),
             ("docs/15-twin.md", "[[14.5]] m high, with the full base width and [[90]]% summit width. "
              "Its volume fraction was [[26.8]]%", keys("height", "ratio", "share_pct"))],
         mutations=[("twin/model.js", "H = 146.6", "H = 146.0")]),
    dict(id="CAM-003", heading="CAM-002 / CAM-003 and EXP-004A", cpu=0.2,
         run=["cd twin && node sweep.js haul", PROBE + "haul"],
         numbers=[
             ("docs/16-beams.md", "[[6,804]] deterministic combinations", r"total: " + F),
             *[("docs/16-beams.md", f"| {row} |", keys(f"kN_{g}", f"crew_{g}", f"MJ_{g}")) for g, row in (
                 (5, "[[129.4]] kN | [[647]] | [[126.5]] MJ"), (10, "[[154.7]] kN | [[774]] | [[75.9]] MJ"),
                 (15, "[[179.3]] kN | [[897]] | [[59.0]] MJ"), (20, "[[203.2]] kN | [[1,017]] | [[50.6]] MJ"))]],
         known=[
             ("docs/16-beams.md", f"| {g}% | [[{run}]] m |", keys(f"run_{g}"),
              "text used a roof level of 48.83 m, the code now gives 48.84 m")
             for g, run in ((5, "976.6"), (10, "488.3"), (15, "325.5"))] + [
             ("docs/16-beams.md", f"MJ | [[{fill}]] m³ |", keys(f"fill_{g}"), "same roof level")
             for g, fill in ((5, "274,887"), (10, "131,825"), (15, "84,138"), (20, "60,294"))],
         mutations=[("twin/analysis.js", "9810", "9800")]),
    dict(id="EXP-004A", heading="CAM-002 / CAM-003 and EXP-004A", cpu=0.1,
         run=[PROBE + "haul"],
         numbers=[("docs/16-beams.md", "gives **[[50.82]] t**", keys("t_1p5")),
                  ("docs/16-beams.md", "it gives **[[67.76]] t**", keys("t_2"))],
         mutations=[("twin/model.js", "inch((n + s) / 2)", "inch((n + s) / 2.01)")]),
    dict(id="EXP-005", heading="EXP-005 ·", cpu=0.1,
         run=["node twin/shaft-test.js"],
         numbers=[
             ("docs/21-shaft-blocks.md", "| Projected lengths | [[1.92]]–[[4.38]] m |",
              lambda o: o.find(r" 19:" + F) + o.find(r" 23:" + F)),
             ("docs/21-shaft-blocks.md", "in the comparison zone | [[0.986]] m |", r"max: " + F)],
         mutations=[("twin/shaft-study.js", "230.3 /", "231.3 /")]),
    dict(id="EXP-005B–E", heading="EXP-005B–E", cpu=0.1,
         run=["node twin/module-test.js"],
         numbers=[(REG, "[[62]] selected spans across four CAD profiles", F + r" spans"),
                  ("docs/22-shaft-installation.md", "[[12,462]] registration cases", F + " course comparisons")],
         mutations=[("twin/module-results.json", '"length": 2.147148368815832', '"length": 2.157148368815832')]),
    dict(id="KCB-001", heading="KCB-001 · T-001 and T-002", cpu=0.2,
         run=["python3 -m unittest competition.test_screen", "python3 -m competition.assemble"],
         numbers=[(REG, "T-002 evaluates [[16]] AI submissions at [[3]] resistance levels",
                   lambda o: [o.find(F + " T002 cases")[0] / 6, 3])],
         mutations=[("competition/KCB-001.json", '"g":9.81', '"g":9.80')]),
    dict(id="T-003A", heading="KCB-001 branch · T-003A", cpu=0.1,
         run=["node twin/yard-test.js"],
         numbers=[("experiments/T-003A.md", f"| {name} | [[30]] | [[{m}]] | [[{h}]] | [[{e}]] MJ |",
                   lambda o, key=key: (lambda v: [v[0], v[1] / 60, v[3], v[2] / 1e6])(
                       o.find(rf"'{key}'\s*│ {F}\s*│ {F}\s*│ {F}\s*│ {F}")))
                  for name, key, m, h, e in (("Far side first", "craft", "32.11", "11.77", "0.88"),
                                             ("Route planner", "adaptive", "44.93", "16.47", "1.68"),
                                             ("High clearance", "cautious", "45.76", "16.78", "1.33"))],
         mutations=[("twin/yard-physics.js", "GRAVITY=9.81", "GRAVITY=9.8")]),
    dict(id="T-003B", heading="T-003B", cpu=0.6,
         run=["node twin/ascent-test.js"],
         numbers=[(REG, f"{name}: [[{s}]] s / [[{e}]] MJ", scaled(rf"{key} \d+ {F} {F}", 1, 1e-6))
                  for name, key, s, e in (("Dry 4:1", "Skids", "1138.74", "2.435"),
                                          ("Roller 6:1", "Rollers", "1475.60", "2.275"),
                                          ("Damp 10:1", "Wet track", "1796.51", "2.473"))],
         mutations=[("twin/ascent.js", "loss:.018", "loss:.019")]),
    dict(id="T-004", heading="T-004", cpu=3.2,
         run=["cd twin && node test-world.js"],
         numbers=[
             (REG, "center y=[[2.22]] m after release", r"frame \[ '[^']+', '" + F),
             (REG, "at x=[[8.47]], z=[[13.51]] despite", r"\nB \[ '" + F + r"', '[^']+', '" + F),
             (REG, "near x=[[31.87]] z=[[6]] on", r"\nH \[ '" + F + r"', '[^']+', '" + F)],
         mutations=[("twin/workshop.js", "effort:200", "effort:195")]),
    dict(id="T-005", heading="T-005", cpu=0, slow=True,
         run=["node twin/test-delivery.js"],
         numbers=[
             (REG, "A [[4796.77]], B [[2631.61]], H [[2206.27]] reached",
              lambda o: [o.find(rf"\n{k} .*? {F} s ")[0] for k in "ABH"]),
             (REG, "I [[1065.61]] reached the guided endpoint", rf"\nI .*? {F} s "),
             (REG, "G stopped after [[43.91]] m", rf"\nG .*?{F} m up")],
         mutations=[("twin/workshop.js", "effort:200", "effort:195")]),
    dict(id="T-006", heading="T-006", cpu=0.3,
         run=["node twin/test-variants.js", PROBE + "variants"],
         numbers=[
             (REG, "7° track is [[601.46]] m through [[three]] turns", keys("lane_m", "turns")),
             (REG, "[[58]] stall, [[59]] advance", lambda o: o.find(r"riders: (58) \} Stalled") + o.find(r"riders: (59) \} At target")),
             (REG, "source must start [[75.6456]] m above", keys("source_head")),
             (REG, "73.3 m gives [[71.03]] m", r"head: 73\.3 \}.*equal " + F)],
         mutations=[("twin/variants.js", "{angle=7,post", "{angle=7.1,post")]),
    dict(id="T-007", heading="T-007", cpu=0.1,
         run=["node twin/guide-screen.js"],
         numbers=[("research/Team-I-pulley-evidence.md", f"| [[{k}]] kN | [[{n}]] |", rf"'{key}'\s*│ {F}\s*│ {F}")
                  for key, k, n in (("direct ideal", "27.15", "136"), ("two ideal", "13.57", "68"),
                                    ("four ideal", "6.79", "34"), ("four rotating", "7.36", "37"),
                                    ("four sliding 0.02", "8.18", "41"), ("four sliding 0.04", "9.80", "49"),
                                    ("four sliding 0.1", "16.39", "82"))] + [
             ("research/Team-I-pulley-evidence.md", "**μ ≈ [[0.0377]]**", "force only " + F)],
         mutations=[("twin/ascent.js", "loss:.018", "loss:.020")]),
    dict(id="T-008", heading="T-008", cpu=6.0,
         run=["cd twin && node test-charters.js && node test-search.js", PROBE + "charters"],
         numbers=[
             (REG, "[[713]] strokes with 12 s reset", keys("D_strokes")),
             (REG, "then [[337]] bites with 30 s resets", keys("G_bites")),
             (REG, "10% supply loss, [[3,567]] L /", keys("F_litres")),
             (REG, "[[48]] stall, [[52]] pass", lambda o: o.find(r"\nD (48) Lever crew") + o.find(r"\nD (52) At target")),
             (REG, "lift needs [[55]]", r"\nG (55) At target")],
         mutations=[("twin/water.js", "RATE=1.2", "RATE=1.21")]),
    dict(id="T-009", heading="T-009", cpu=1.3,
         run=["node twin/test-water.js", "node native/test.mjs"],
         numbers=[
             (REG, "[[433.068]] L remain + [[3210.239]] L applied + [[356.693]] L lost",
              r"\[ " + F + ", -?0, " + F + ", " + F),
             (REG, "Near-first water phase [[5480.5]] s; far-first [[4371]] s",
              lambda o: o.find(r"4 near " + F) + o.find(r"4 far " + F))],
         mutations=[("twin/water.js", "LOSS=.10", "LOSS=.11")]),
    dict(id="T-010", heading="T-010", cpu=3.1,
         run=["node native/test-camp.mjs"],
         numbers=[(REG, "moved the 2,500 kg load ~[[4.82]] m", lambda o: [-60 - o.find(r"6 groups Haul released \[ " + F)[0]])],
         mutations=[("twin/camp.js", "miss<.18||", "miss<.20||")]),
    dict(id="T-011", heading="T-011", cpu=36, slow=True,
         run=[PROBE + "up"],
         numbers=[
             (REG, "agent orders [[169]] sections, [[602]] cohort trips, [[888.33]] m³", keys("sections", "trips", "stock")),
             (REG, "[[133.07]] work hours before haul, [[110.68]] minutes", keys("before_h", "haul_min")),
             (REG, "[[0.13]] m remaining horizontal error", keys("miss"))],
         mutations=[("twin/frontier.js", "grade=.12", "grade=.121")]),
    dict(id="T-011 sprint", heading="T-011", cpu=0.1,
         run=["python3 sprint/schedule.py", PY + "sprint"],
         numbers=[
             (REG, "[[47]] valid headers, [[15]] meeting", r"Valid " + F + r".*filter " + F),
             (REG, "gives [[19.8]] years under base assumptions, [[37.0]] at 15 min", keys("years_8", "years_15"))],
         mutations=[("sprint/schedule.py", "N=2300000", "N=2350000")]),
    dict(id="T-012", heading="T-012", cpu=0.2,
         run=["node expedition/routes.mjs", PROBE + "relay"],
         numbers=[
             (REG, "and [[10.55]] min/lift cycle", scaled(r"cycle: " + F, 1 / 60)),
             (REG, "At two lifts, [[63]]% of", keys("share_pct"))],
         mutations=[("expedition/routes.mjs", "loadedSpeed:.35", "loadedSpeed:.36")]),
    dict(id="Return traffic", heading="Return traffic", cpu=49, slow=True,
         run=["python3 experiments/return-traffic/return_traffic.py", PY + "phase"],
         numbers=[
             (REG, "(8 min → [[19.76]] y, 15 min → [[37.01]] y)", r"8 min -> " + F + r" y, 15 min -> " + F),
             (REG, "inside the ~[[110.8]] m analytical bound", r"bound: 8 min -> " + F),
             (REG, "[[207.7]] m bound at 15 min; [[47.9]] m at", r"15 min -> " + F + r" m; at .* 8 min -> " + F),
             (REG, "simulated threshold [[105]]-[[109]] m", r"(105) m:[1-9]\d*  (109) m:0"),
             (REG, "([[0]] of [[55]] back in a shift at 150 m bays",
              lambda o: o.find(r"h= 73.30 m   8 min  shared, bays 150 m dep= 60 top= (\d+) ret= +(\d+)")[::-1])],
         known=[("experiments/return-traffic/README.md", "Δ = 15, bays 200 m: 14.4–[[27.2]] min",
                 keys("high"), "the sweep steps by two minutes and skips the 5 min case in the table")],
         mutations=[("experiments/return-traffic/return_traffic.py", "V_UP = 0.30", "V_UP = 0.31")]),
    dict(id="Acoustic beam", heading="Acoustic beam", cpu=0.2,
         run=["python3 experiments/acoustic-beam/acoustic_beam.py", "python3 experiments/acoustic-beam/lift_scenario.py"],
         numbers=[
             (REG, "takes [[4.206]] MW incident at R = 1 ([[184]] dB rms on [[1.69]] m²",
              lambda o: [o.find(r"R = 1: " + F)[0], o.find(r"([\d.]+) dB rms")[0], o.find(r"on ([\d.]+) m2")[0]]),
             (REG, "trims the pull by [[43.7]] N ([[25]] to [[24]] pullers)",
              lambda o: [-o.find(r"pull (-[\d.]+) N")[0], o.find(r"4815 N, (\d+) pull")[0], o.find(r"N, (\d+) pullers\n  \+ full")[0]]),
             (REG, "still leaves [[15]] pullers", r"full unload: .* (\d+) pullers"),
             (REG, "sensitivity: [[40]] to [[39]] pullers", r"mu 0.2: .*?(\d+) pullers;.*?(\d+) pullers"),
             (REG, "[[4.313]] / [[4.099]] / [[4.206]] MW incident",
              lambda o: [v / 1e6 for v in o.findall(r"incident ([\d,.]+) W")])],
         mutations=[("experiments/acoustic-beam/acoustic_beam.py", "C_AIR = 343.0", "C_AIR = 344.0")]),
    dict(id="Human ballast", heading="Human ballast", cpu=0.2,
         run=["python3 experiments/human-ballast/human_ballast.py"],
         numbers=[
             (REG, "(58 riders stall at −[[155]] N, 59 move at +[[300]] N, 60 give +[[755]] N",
              r"margin58=-(\d+)N margin59=(\d+)N margin60=(\d+)N"),
             (REG, "walking delivers [[150]] stones ([[0.0651]] stones/worker-hour", r"walking 288 workers: " + F + " stones, " + F),
             (REG, "pure riding delivers [[31]] ([[0.0135]]) at 50%", r"elig=50% .*: " + F + " stones, " + F),
             (REG, "([[0.0307]] / [[0.0726]] / [[0.0332]]) stays below walking in the same scenario ([[0.0812]])",
              lambda o: o.find(r"riders=" + F + ", partial=" + F + ", inert=" + F) + o.find(r"same scenario " + F)),
             (REG, "([[0.0664]] vs [[0.0677]], 95% CI for the difference [−[[0.00130]], −[[0.00124]]])",
              lambda o: o.find("partial " + F + ", diff") + o.find("scenarios: walking " + F) +
              [-v for v in o.find(r"CI \[" + F + ", " + F)])],
         mutations=[("experiments/human-ballast/human_ballast.py", "RIDER_KG, CAR_KG, PAYLOAD = 48, 70", "RIDER_KG, CAR_KG, PAYLOAD = 48, 71")]),
    dict(id="Vibration", heading="Friction is the only handle", cpu=17, slow=True, needs=["numpy"],
         run=["python3 experiments/vibration-stick-slip/vibration_stick_slip.py", PY + "vibration"],
         numbers=[
             ("experiments/vibration-stick-slip/README.md", "eta [[0.515]] at 25 mm/s, [[0.485]] at 50 mm/s",
              keys("v0_25", "v0_50")),
             (REG, "v = [[0.289]] m/s, eta = [[0.537]] at r = 0.8, r* = [[0.18]] to tie",
              lambda o: o.find(r"r=0.8 +v=\+" + F + " eta=" + F) + o.find(r"r\* = " + F)),
             (REG, "worst combined margin +[[0.089]]", r"over traction: \+" + F),
             (REG, "fresh perturbation [[7]]/8 and [[39]]/40", lambda o: o.find(r"20261223: (\d+)/8") + o.find(r"1.0% seed 1234: (\d+)/40"))],
         mutations=[("experiments/vibration-stick-slip/vibration_stick_slip.py", "mu=0.20, grade=0.10,", "mu=0.20, grade=0.101,")]),
    dict(id="Bedrock", heading="Bedrock hill vs makespan", cpu=34, slow=True, needs=["numpy", "scipy"],
         run=["python3 experiments/bedrock-makespan/bedrock_makespan.py"],
         numbers=[
             (REG, "S = [[10.65]]% of model makespan", r"S=" + F),
             (REG, "envelope [[[4.60]]%, [[21.57]]%]", r"envelope \[" + F + ", " + F),
             (REG, "(breakeven ≈[[362.6]] h; obstruction breakeven ≈[[0.499]])",
              lambda o: o.find(r"dress=" + F) + o.find(r"obstruct=" + F)),
             (REG, "jointly [[64.1]]% of envelope width", r"VOI joint " + F),
             (REG, "adversarial interval [3.46%, [[15.92]]%]", r"interval=\[[\d.]+," + F)],
         known=[(REG, "adversarial interval [[[3.46]]%,", r"interval=\[" + F,
                 "scipy version: 1.11.4, 1.12.0 and 1.13.1 give 3.46; 1.14.1, 1.18.0 and 1.18.1 give 3.49"),
                (REG, "moves S by [[3.25]] pp", lambda o: [-(lambda v: v[2] - v[0])(o.find("dress: " + F + " " + F + " " + F))],
                 "difference of two rounded values")],
         mutations=[("bedrock.py", "230.3,146.6", "230.3,147.0")]),
    dict(id="EXP-GC-01/02/03/04", heading="HYP-GC", cpu=1.5,
         run=["cd twin && npm run --silent test:gc", PROBE + "gc"],
         numbers=[
             (GC, "| Level | [[5.20]] kN | [[26]] people | 4 at [[28.9]] N each |", keys("flat_kN", "flat_crew", "flat_N")),
             (GC, "| 7° | [[8.33]] kN | [[42]] people | 4 at [[46.3]] N each |", keys("slope_kN", "slope_crew", "slope_N")),
             (GC, "takes in [[3.785]] m,", keys("take_m")),
             (GC, "walks [[227]] m in [[9.46]] minutes. Peak handle effort is [[28.2]] N", keys("lift_walk", "lift_min", "lift_N")),
             (GC, "descend [[1.22]] m. Peak vertical force is **[[37.39]] kN per handle** and peak link tension is **[[90.01]] kN**",
              keys("drop_m", "handle_kN", "link_kN")),
             (GC, "contains [[650]] small pyramids, [[807,283]] pile blocks and [[1,503,988]] infill blocks. The combined [[2,311,271]]",
              keys("stacks", "piles", "infill", "total"))],
         mutations=[("twin/gc/mechanics.js", "g=9.81", "g=9.80")]),
    dict(id="EXP-GC sweep", heading="HYP-GC", cpu=0.1,
         run=["node twin/gc/sweep.js"],
         numbers=[
             *[(GC, f"| {name} | [[{n}]] | [[{k}]] |", rf"{key}: \{{ count: (\d+), within: (\d+)") for name, key, n, k in (
                 ("Level sled", "haul", 288, 205), ("Ramp", "ramp", 480, 228), ("Paired lift", "lift", 72, 57),
                 ("Two-pole control", "tip", 54, 6), ("Fixed-frame control", "steps", 72, 29))],
             (GC, "from [[15.25]] to [[140.22]] kN peak", scaled(r"minimum_peak_N: " + F + r",\s+maximum_peak_N: " + F, .001, .001)),
             (GC, "from [[17.82]] to [[22.18]] hours", lambda o: o.findall(r"serial_hours: " + F)),
             (GC, "reaches [[91.99]] m on level ground and [[39.58]] m at 7°",
              lambda o: o.find(r"\n0 1 true " + F) + o.find(r"\n7 1 true " + F))],
         mutations=[("twin/gc/mechanics.js", "g=9.81", "g=9.80")]),
    dict(id="EXP-GC-01B", heading="HYP-GC", cpu=0.1,
         run=["node twin/gc/capstan/check.mjs", PROBE + "capstan"],
         numbers=[
             ("experiments/gc/capstan.md", "across all [[240]] slider combinations", F + " force and moment"),
             ("experiments/gc/capstan.md", "from [[4.41]] to [[1.10]] kN·m, a [[75]]% reduction", keys("high", "low", "cut_pct")),
             ("experiments/gc/capstan.md", "requires [[1.176]] kN·m", keys("torque"))],
         mutations=[("twin/gc/capstan/loads.mjs", "0.25,", "0.26,")]),
    dict(id="EXP-GC-01C", heading="HYP-GC", cpu=0.3,
         run=["node twin/gc/crew/test.js", PROBE + "crew"],
         numbers=[
             ("experiments/gc/crew.md", "| 4 | [[115.67]] h | [[462.69]] |", keys("hours_4", "ph_4")),
             ("experiments/gc/crew.md", "| 6 | [[77.31]] h | [[463.86]] |", keys("hours_6", "ph_6")),
             ("experiments/gc/crew.md", "needs [[11.64]] kN, equivalent to [[59]] direct pullers", keys("peak_kN", "direct")),
             ("experiments/gc/crew.md", "The long run has [[314]] starts", keys("starts"))],
         mutations=[("twin/gc/crew/dynamics.js", "power: 55", "power: 56")]),
    dict(id="Merer logbook", heading="Merer logbook", cpu=0.6,
         run=["cd experiments/merer-logbook/research && python3 ledger.py && python3 transport.py"],
         numbers=[(REG, "record no unloading", lambda o: [] if "mentioning unloading: []" in o.text else [1])],
         mutations=[("experiments/merer-logbook/research/ledger.py", "BI|27|SHE|AK|AK|stone|", "BI|27|SHE|AK|AK|unloading stone|")]),
    dict(id="Construction clock", heading="Construction clock", cpu=20, slow=True,
         run=["cd experiments/construction-clock && python3 study.py --check"],
         numbers=[
             (REG, "agrees with all [[42]] published return-traffic verdicts", r"verdicts (\d+)/42"),
             (CLOCK, "threshold is [[109.61]] m at 8 minutes and [[206.54]] m at 15 minutes",
              lambda o: o.findall(r"threshold " + F + " m, analytical")),
             (CLOCK, "| 100 m | Loaded priority | [[31]] | [[34]] | [[55]] | [[55]] | [[55]] |", crews("loaded-priority", 6, 7, 8, 12, 16, bay_spacing_m=100)),
             (CLOCK, "| 100 m | Alternating | [[44]] | [[51]] | [[55]] | [[55]] | [[55]] |", crews("alternating", 6, 7, 8, 12, 16, bay_spacing_m=100)),
             (CLOCK, "| 150 m | Loaded priority | [[27]] | [[29]] | [[29]] | [[31]] | [[33]] |", crews("loaded-priority", 6, 7, 8, 12, 16, bay_spacing_m=150)),
             (CLOCK, "| 150 m | Alternating | [[40]] | [[46]] | [[46]] | [[42]] | [[42]] |", crews("alternating", 6, 7, 8, 12, 16, bay_spacing_m=150)),
             *[(CLOCK, f"| {m} min | [[{a}]]–[[{b}]] | [[{c}]]–[[{d}]] |", r"loaded-priority 8 crews, " + str(m) +
                r" min closure: min (\d+), median \d+, max (\d+)[\s\S]*\nalternating 8 crews, " + str(m) + r" min closure: min (\d+), median \d+, max (\d+)")
               for m, a, b, c, d in ((15, 38, 46, 54, 55), (30, 36, 45, 53, 54), (60, 34, 43, 49, 51))]],
         mutations=[("experiments/construction-clock/clock.py", "v_up: float = 0.30", "v_up: float = 0.31")]),
    dict(id="Clock stress tables", heading="Construction clock", cpu=0.1,
         run=["true"],
         numbers=[
             *[(CLOCK, f"| {v} m/s | [[{a}]] | [[{b}]] | [[{c}]] | [[{d}]] |",
                lambda o, v=v: [o.cell(CREWS + "stress.csv", "median", test="speed", case=f"{float(v):g} m/s", policy=p,
                                       bay_spacing_m=s, crews=12) for s in (100, 50) for p in ("loaded-priority", "alternating")])
               for v, a, b, c, d in (("0.14", 23, 31, 31, 44), ("0.20", 30, 43, 41, 53), ("0.27", 55, 55, 55, 55), ("0.34", 56, 56, 56, 56))],
             *[(CLOCK, f"| {n} | [[{a}]] | [[{b}]] | [[{c}]] | [[{d}]] |",
                lambda o, k=k: [o.cell(CREWS + "stress.csv", "median", test="trip variation", case=k, policy=p, bay_spacing_m=100, crews=w)
                                for p in ("loaded-priority", "alternating") for w in (8, 12)])
               for n, k, a, b, c, d in (("None", "0%", 55, 55, 55, 55), ("5%", "5%", 41.5, 50, 53, 55), ("10%", "10%", 42, 50, 50, 55), ("20%", "20%", 41, 49, 46.5, 54))],
             *[(CLOCK, f"| {n} | [[{a}]] | [[{b}]] |",
                lambda o, k=k: [o.cell(CREWS + "stress.csv", "median", test="fatigue", case=k, policy=p, bay_spacing_m=100, crews=12)
                                for p in ("loaded-priority", "alternating")])
               for n, k, a, b in (("Cool", "cool", 45, 53), ("WBGT 25 °C", "WBGT 25 C", 32, 48), ("WBGT 30 °C", "WBGT 30 C", 27, 36))],
             *[(CLOCK, f"| {n} | [[{a}]] | [[{b}]] | [[{c}]] | [[{d}]] | [[{e}]] |",
                lambda o, k=n.lower(): [o.cell(CREWS + "stress.csv", "median", test="combined", case=k, policy="alternating", bay_spacing_m=s, crews=w)
                                        for s, w in ((100, 8), (100, 12), (100, 16), (100, 24), (50, 12))])
               for n, a, b, c, d, e in (("Favorable", 49, 54, 54, 54, 54), ("Middle", 33, 43, 45, 45, 47.5), ("Hard", 19, 23.5, 25, 25, 26))]],
         mutations=[("experiments/construction-clock/stress.csv", "speed,0.14 m/s,loaded-priority,100,12,delivered,1,23,", "speed,0.14 m/s,loaded-priority,100,12,delivered,1,24,")]),
    dict(id="Lane tools", heading="Gabriel's tools", cpu=0.1,
         run=["true"],
         numbers=[
             *[(LANE, f"| {n} | [[{a}]] | [[{b}]] | [[{c}]] |", lane(k, C8, DRUM, LEVER, reset=r)) for n, k, r, a, b, c in (
                 ("Exact times", "exact times", 2, 60, 55, 38), ("Times spread by 10%", "10% spread", 2, 55, 52, 36),
                 ("Times spread by 20%", "20% spread", 2, 50, 48, 32), ("Fatigue, cool", "fatigue, cool", 2, 59, 51, 35),
                 ("Fatigue, 25 °C WBGT", "fatigue, WBGT 25 C", 2, 51, 43, 30), ("Friction 0.3 instead of 0.2", "friction 0.3", 2, 48, 49, 38),
                 ("One stage shut for 60 min", "one stage shut 60 min", 2, 55, 48, 34), ("Middle case", "middle", 2, 46.5, 44, 31),
                 ("Hard case, 5 min reset", "hard", 5, 28, 22, 12))],
             *[(LANE, f"| {n} | [[{a}]] | [[{b}]] | [[{c}]] |", people(r)) for n, r, a, b, c in (
                 ("None", 0, 228, 256, 240), ("1 min", 1, 264, 360, 300), ("2 min", 2, 322, 472, 366),
                 ("3 min", 3, 400, 576, 432), ("5 min", 5, 566, 784, 564))]],
         mutations=[("experiments/lane-tools/workforce.csv", ",0,1,56,228", ",0,1,56,232")]),
]
