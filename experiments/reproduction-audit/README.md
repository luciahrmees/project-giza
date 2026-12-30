# Do the registered experiments reproduce?

**Status: provisional, needs human review.** This is a computational check. It says nothing about how the pyramid was built.

**Yes, with small exceptions.** Every experiment in [the registry](../registry.md) that computes something ran from a clean copy of the repository. The runner compared 344 headline numbers: 334 match the text and 10 do not. Another 21, from the muon search, were compared by hand and all match. No difference changes a conclusion. One conclusion does depend on something the text does not say: in [Human ballast](../human-ballast/README.md), the 48 people who walk down first pull 465 N each. The project's limit elsewhere is 200 N. [With that limit](#one-conclusion-depends-on-an-unstated-limit), riding by some of the crew can beat walking.

The [plan](PLAN.md) was committed before anything was run. It expected at most one number in ten to differ. The result is one in 34.

## One row per experiment

Cheapest first. "Match" counts the headline numbers that round to the printed value. CPU time is for the commands in the registry, on one of two shared machines, so read it as a rough guide. "No numbers" means that the row checks a statement instead.

| Experiment | Runs | Match | CPU | Missing, or not printed by the command | Does the conclusion follow? |
|---|---|---:|---:|---|---|
| KCB-001 (T-001, T-002) | Yes | 2 of 2 | 0.2 s | Nothing | Follows |
| EXP-001 | Yes | 3 of 3 | < 0.1 s | `web/run.json` in the repository is out of date | Follows |
| EXP-GC-01B capstan | Yes | 5 of 5 | < 0.1 s | Test shows no values | Follows. Soil strength is stated as unknown |
| T-007 pulley screen | Yes | 15 of 15 | < 0.1 s | Nothing | Follows |
| Acoustic beam | Yes | 12 of 12 | 0.1 s | Nothing | Follows |
| EXP-GC sweep | Yes | 16 of 16 | 0.1 s | Nothing | Follows |
| EXP-004A | Yes | 2 of 2 | 0.1 s | Masses not printed | Follows |
| CAM-003 | Yes | 13 of 20 | 0.1 s | Most table values not printed; seven are stale | Follows |
| EXP-005 | Yes | 3 of 3 | 0.1 s | Nothing | Follows |
| EXP-005B–E | Yes | 2 of 2 | 0.1 s | Nothing | Follows |
| T-003A | Yes | 12 of 12 | 0.1 s | Nothing | Follows |
| T-011 sprint | Yes | 4 of 4 | 0.1 s | The 15-minute case is not printed. Model answers behind the 50 contexts cannot be regenerated | Follows, as a throughput target |
| T-012 | Yes, after install | 2 of 2 | 0.1 s | The 63% is not printed | Follows |
| EXP-003B | Yes | 5 of 5 | 0.2 s | Nothing | Follows |
| EXP-GC-01C crew | Yes | 7 of 7 | 0.2 s | Test shows no values | Follows |
| Human ballast | Yes | 15 of 15 | 0.2 s | The 200 N limit is not applied | **Depends on an unstated limit**, see below |
| T-006 | Yes, after install | 6 of 6 | 0.2 s | Lane length not printed | Follows |
| Merer logbook | Yes | No numbers | 0.5 s | Nothing. The reading of the papyrus was not checked | Follows from the ledger |
| T-003B | Yes | 6 of 6 | 0.6 s | Nothing | Follows |
| T-009 | Yes, after install | 5 of 5 | 1.3 s | Nothing | Follows |
| EXP-GC-01 to 04 | Yes, after install | 17 of 17 | 1.3 s | Test shows no values | Follows |
| CAM-002 | Yes | 5 of 5 | 1.7 s | Nothing | Follows |
| T-010 | Yes, after install | 1 of 1 | 3.1 s | Nothing | Follows, but 4.82 m is set by a stopping rule |
| T-004 | Yes, after install | 5 of 5 | 3.2 s | Nothing | Follows |
| T-008 | Yes, after install | 6 of 6 | 5.3 s | Stroke counts not printed | Follows |
| Vibration | Yes; numpy, C compiler | 8 of 8 | 17 s | Two extra trials without a seed; figures outside the repository | Follows |
| Construction clock | Yes | 88 of 88 | 20 s; stress runs 8 min | Nothing | Follows |
| T-011 | Yes, after install | 6 of 6 | 27 s | Hours and minutes not printed | Follows |
| T-005 | Yes, after install | 5 of 5 | 28 s | Nothing | Follows |
| Bedrock | Yes; numpy, scipy | 7 of 9 | 34 s | No library versions given | Follows |
| Return traffic | Yes | 9 of 10 | 49 s | Nothing | Follows |
| Lane tools | Yes | 42 of 42 | 8 min | Reset time is an assumption, as stated | Follows |
| Muon ramp search | Yes; numpy, scipy, pymupdf | 21 of 21, by hand | 16 min | Downloads the source figure. The limit with the rim kept, 0.31, needs a setting that the registry does not name | Follows, with the open Big Void check that the report states |
| Cinema 01 | Not applicable | – | – | No computed result | – |

"Follows" means that the text claims no more than the output shows, within the model's own assumptions. It is not a view on history.

## What stopped a first-time reader

Twelve registry commands stop with `Cannot find package 'three'` in a fresh copy: those of T-004, T-005, T-006, T-008, T-009, T-010, T-011 and T-012, `npm test` and `npm run test:gc`. T-008 and T-009 have two each. The install step is in [the running guide](../../docs/running.md) but was not in the registry. A separate commit adds one line. Another removes a paragraph that appeared twice under EXP-003B. No other text by an author was changed.

## Numbers that differ

| Where | Text | Output | Cause | Effect |
|---|---:|---:|---|---|
| CAM-003, [chapter 16](../../docs/16-beams.md), road run at 5, 10 and 15% | 976.6, 488.3, 325.5 m | 976.8, 488.4, 325.6 m | Stale input. The table uses a roof level of 48.83 m. The code later moved to the Plate XIII mean, 48.8414 m | None |
| Same table, fill at 5 to 20% | 274,887 to 60,294 m³ | 275,016 to 60,322 m³ | Same. Putting 48.83 m in the chapter's formula gives all four printed values | None |
| [Bedrock](../bedrock-makespan/README.md), low end of the adversarial interval | 3.46% | 3.49% | Library version. scipy 1.11.4, 1.12.0 and 1.13.1 give 3.46. 1.14.1, 1.18.0 and 1.18.1 give 3.49 | None: the interval stays above zero |
| Bedrock, change in S over 0–160 h of dressing | 3.25 points | 3.24 | The text subtracts two rounded values, 10.65 − 7.40 | None |
| [Return traffic](../return-traffic/README.md), longest mean return at 15 min, 200 m bays | 27.2 min | 28.2 min | True error, small. The sweep steps by two minutes, so it skips the 5-minute case that the report's own table gives as 28.2 | None: the bound and verdict do not use it |

With numpy 1.26.4 and scipy 1.11.4, Bedrock gives the stored interval exactly: 3.457 to 15.917. The declared-box range in its report moves in the same way, from [4.68, 21.53] to [4.66, 21.49]. Four other pairs, from scipy 1.15.3 to 1.17.1, also print the second range. Naming the versions in the report would settle this.

The return-traffic case is the only true error. It can be seen without running anything: the table says 28.2 minutes at a 5-minute turnaround, and the sentence on phase below it stops at 27.2.

Two files also change when their command is run. `web/run.json` is out of date: it stores 0 evidence records and 0 hypotheses, and the command now writes 27 and 9. It also stores the time, so it differs on every run. Its physical values are unchanged. Bedrock's `results.json` stores the run time and the interval above.

## One conclusion depends on an unstated limit

Every number in the human-ballast report reproduces. Its verdict is that riding down gives fewer stones per worker-hour than walking down "in every family tested".

The walking control hauls a 2,500 kg stone straight up the 51.85° face with 48 people. That takes 22.3 kN, or **465 N per person**. The script limits power to 80 W each but not force. T-004, T-005, the acoustic beam and the lane tools all use 200 N.

[ballast_limit.py](ballast_limit.py) imports the original model and adds the limit to both sides. Crews grow until each person pulls 200 N or less.

![Walking down wins when people may pull more than about 310 N each. Below that, partial riding wins](ballast-limit.svg)

| Rule | Walking | Some ride | Some ride, full lift cycle | Everyone rides |
|---|---:|---:|---:|---:|
| As published, 465 N each | **0.0673** | 0.0616 (best with no riders) | 0.0476 | 0.0247 |
| At most 200 N each | 0.0399 | **0.0535** | 0.0449 | 0.0247 |
| At most 200 N, and 80 W must also lift each person's own body | 0.0224 | **0.0252** | 0.0217 | 0.0234 |

Stones per worker-hour at the report's nominal inputs, as a steady rate for the best crew in each family. The report's own 0.0651 for walking and 0.0135 for riding count whole stones in one shift with a fixed pool of 288 people. "Full lift cycle" adds the boarding time, lift speed and empty return that the report charges only to pure riding.

- **Pure riding still loses** at 200 N, by a wide margin. With body weight charged too, it draws level with walking.
- **Partial riding wins at 200 N**, in all 300 of the report's random scenarios, or 239 with the full lift cycle.
- **With body weight charged as well, the gap is small.** Partial riding wins in 283 of 300, but in only 33 with the full lift cycle.

So this does not show that ballast helps. It shows that the answer turns on how hard people pull and what is charged, and that the published comparison settles neither. The author or a maintainer should decide whether the limit applies here. The report was not edited.

## What the commands do not print

A reader who only runs the listed commands cannot see these. The audit computes them from the same code in [probes.mjs](probes.mjs) and [probes.py](probes.py), and they match.

- T-006 lane length, T-008 stroke counts, T-011 hours and minutes: asserted by a test or left out of the output.
- EXP-GC tables: the test passes or fails without showing values.
- Vibration at 25 and 50 mm/s smoothing. Two extra trials, 39/40 and 40/40, name no seed and were **not** checked. The report's figures sit outside the repository.
- T-010's 4.82 m is set by a stopping rule: the crew lets go within 18 cm of a mark 5 m away. It does not measure how far they could pull.

## Can this check fail?

A checker that always agrees is useless, so `--mutate` changes one input per row and expects a failure.

On the first try it caught 21 of 24 changes. Two misses were badly aimed: the changed line did not feed the number. The third was real: a cap on hauling speed in T-010 does not affect the printed 4.82 m. All three were re-aimed. There are now 33 changes, one for each row that the runner covers, and it catches all 33.

The last run also found three faults in the audit itself, all fixed:

- The return-traffic row looked for the threshold with a wrong pattern, so it failed on unchanged code. The experiment was right.
- A row that already failed seemed to catch any change. A row must now pass before it is changed.
- A changed run left files behind that another row reads. Each change now gets its own copy.

Each number must also still be in the text. If someone edits the page or the code alone, the row fails.

## Limits

- Same code, same formulas. This finds stale numbers, missing steps and unsupported sentences. It cannot find a wrong formula that both text and code share.
- Which numbers count as headlines was a judgement. Many table cells were not compared.
- The full comparison ran on one machine: Linux, Python 3.12.3, Node 22.24, numpy 2.6.0, scipy 1.18.1. Bullet runs could differ on other processors.
- The muon scan took 15 CPU minutes. The plan said to stop at 10. It was allowed to finish, so this goes beyond the plan. Only the four commands in the registry were run, with the pinned versions. The report's own checks (`scatter.py`, `validate.py`, `step1.py`, `stress.py`) were not.
- The lane-tools check took 8 CPU minutes here. An earlier try on a busier machine was stopped after 12, unfinished.
- Cinema 01 has no computed result, so nothing was run.
- For the clock's stress tables and the lane tools, the runner compares the text with the stored CSV files. The authors' own `--check` commands, run once for this audit, confirmed that the code still produces those files.
- Sources behind the experiments were not checked.

What would change this result: a number listed here as a match that fails on another machine, or a headline number that was left out and differs.

## Reproduce

Python 3.12, Node 22. From the repository root:

```sh
(cd twin && npm ci --ignore-scripts)
python3 experiments/reproduction-audit/audit.py            # cheap rows, about half a minute of CPU
python3 experiments/reproduction-audit/audit.py --all      # all rows; needs numpy, scipy 1.14.1 or newer and a C compiler
python3 experiments/reproduction-audit/audit.py --all --mutate   # test the checker on every row
python3 experiments/reproduction-audit/ballast_limit.py --svg
cd experiments/reproduction-audit && python3 -m unittest test_audit
```

It works in a temporary copy and leaves the checkout alone. To add an experiment, add one entry to [checks.py](checks.py) with the sentence that holds the number. The runner lists registry entries that have no row. Every comparison by the runner is in [results.csv](results.csv).

**Rights.** Code Apache-2.0. Prose, chart and data CC BY 4.0, per [LICENSING.md](../../LICENSING.md). All experiments belong to the authors named in their reports.
