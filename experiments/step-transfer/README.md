# Can one step carry stone to enough lever lines?

**Question.** The [lever lines study](../lever-lines/README.md) finds that a ramp followed by levers keeps its lead only if at least 8 lines of lever crews are fed. The ramp head feeds the lines just above it. Can one narrow step on the same face carry blocks sideways to the rest?

**Answer. It is too close to call.** By the rule fixed in the [plan](PLAN.md) the lead survives: with one step, ramp then levers is the fastest way up in 264 of 500 sets of inputs (it needs more than 250), and done in 27 years in 108, against at most 39 for any other way. But it becomes **weakened** when the narrowing face and lift times at each height are counted, when one line fewer is served, when the nearest line is fed first, when prying runs at half pace, or when each line needs more room. When the lever study moved stone sideways for free, the numbers were 397 and 226.

| Change (added after the first results) | Fastest in | Done in 27 years |
|---|---:|---:|
| Narrowing face and lift times at each height | 242 | 95 |
| One line fewer in every set | 217 | 89 |
| The nearest line is fed first, not the farthest | 204 | 73 |
| Prying at half the published pace | 183 | 62 |
| 3 m of room for a crew at each end of a line, not 1 to 3 m | 207 | 62 |
| All six new numbers at their worst | 172 | 58 |

None of these gives "lost". Sending the farthest block first is a choice of the plan. Feeding the nearest first helps the bench and hurts one step.

**Who can use it.** Anyone with a lever idea, or planning a trial with real blocks.

**Status: provisional, needs human review.** Claim label: Demonstrated (simulated, under stated assumptions). A schedule that works on paper is not evidence that it happened. Shares of sets describe what we do not know. They are not chances.

![A block fills the step. Lines served by one step, against the 8 line threshold. Rope, prying and a wider bench seen from above. Sets finished in 27 years for each. The result is too close to call.](img/result.svg)

## The idea

The ramp reaches the middle of one face. Lever lines stand above it and on the same face to its left and right. Blocks go along one step as deep as half a block plus 5 to 15 cm. The block fills it, so no block can pass another. A **set of inputs** is one guess for every unknown number. The 500 sets are those of the lever study, plus six new numbers ([inputs.json](inputs.json), all assumed).

Three ways to move a block: **rope** (a single file of pullers), **prying** (a crew at the block), and a **bench** (the step widened to two blocks and a gap, so blocks wait off the way). "One step" takes the better of rope and prying in each set.

**8 lines means the work of 8 full lines.** In the middle set it is spread over about 28 places at the foot of the face, mostly idle. Their waiting crews and timber are not charged.

## Results

500 sets. "Lines" and "years" are middle values. "Fastest" counts sets where that run beat every other way up. The plan's runs:

| Run | Lines | Sets with 8 or more | Years | In 20 years | In 27 years | Fastest | Lead |
|---|---:|---:|---:|---:|---:|---:|---|
| Only above the ramp (control) | 4 | 38 | 53 | 1 | 26 | 64 | lost |
| Rope | 6 | 153 | 39 | 9 | 59 | 180 | weakened |
| Prying | 8 | 296 | 34 | 22 | 108 | 263 | survives |
| **One step** | 8 | 299 | 34 | 22 | 108 | 264 | **survives** |
| Bench, with its stone set back | 12 | 459 | 31 | 35 | 162 | 350 | survives |

The other ways up keep their published results.

**Added after the first results.** Lines are counted for the course at 100 m.

| Run | Lines | Sets with 8 or more | Years | In 20 years | In 27 years | Fastest | Lead |
|---|---:|---:|---:|---:|---:|---:|---|
| Only lines that still fit on the face at each height | 7 | 234 | 35 | 19 | 101 | 254 | survives |
| Lift times and block mass of each height | 8 | 299 | 35 | 21 | 103 | 257 | survives |
| Both | 7 | 234 | 35 | 17 | 95 | 242 | weakened |
| Both, bench | 11 | 459 | 31 | 38 | 166 | 356 | survives |
| A crew of 8 to pry, or the pullers, charged | 8 | 299 | 35 | 22 | 107 | 261 | survives |
| Never blocked during a first lift | 11 | 464 | 31 | 36 | 170 | 352 | survives |
| Handoff 1 minute, or 5 minutes | 8 | 312, 289 | 34, 35 | 23, 21 | 115, 108 | 271, 261 | survives |
| Nearest line first: one step | 7 | 198 | 37 | 13 | 73 | 204 | weakened |
| Nearest line first: bench | 13 | 484 | 31 | 44 | 181 | 360 | survives |

**Best layout** (first 100 sets, ramp width and height chosen). The lead survives except for one step with the drawn number of people when other ramp teams close up at corners: weakened (fastest in 47).

## What limits the step

- **More room adds little.** With twice the room beside the ramp head, the middle set gets no more lines. 147 sets gain one line, and none gains more.
- **Prying is slow.** It moves about 1 cm a second, and a block takes about an hour. It is the better way in 415 sets, and there travel is the limit.
- **Ropes are fast but long.** About 23 pullers need about 23 m of clear step, so the next block waits for the first lift at the line ahead, about 8 minutes. That limits the other 85 sets.
- **The bench** is limited mostly by the handoff. It needs about 25,900 more blocks set last, on top of 22,700.

**Balance is not tested.** The middle of a block is 5 to 15 cm from the edge. As a middle value, a sideways drift of 3.8 cm for each meter moved would tip it before the nearest line. Before the farthest line used, 0.16 cm for each meter is enough.

## What would count against it

If this was done, one might expect wear, drag marks or lever sockets along one course at the height where the ramp stopped, on both sides of the ramp head. We have not looked for any.

A trial could sink the idea: move a 2.5 t block 10 m along a step with 10 cm to spare. It fails here if the block cannot stay on, or moves much slower than 190 mm in 20 s.

## Checks

| Check in the [plan](PLAN.md) | Result |
|---|---|
| 1. Lines above the ramp repeat the published years | 500 of 500 exactly |
| 2. A separate program, written from the plan, gets the same lines and q | See below |
| 3. Hand cases: free traffic, one line | Passed, in [test-track.js](../../twin/test-track.js) |
| 4. No speed feeds nothing; a longer first lift or wider spacing never helps | Passed on 4 sets in the test, and on 100 sets for rope and prying |
| 5. Ledger audit, five bench runs, every stone placed | 1.9 million postings, no mismatch |

**Check 2.** [check.py](check.py) was written from the plan, not from this code. **The first comparison failed on the bench.** In one of 20 sets, q (blocks a second) was off by 1.6%, and nine of the 500 line counts were one lower than the check's. Rope and prying matched. The cause was a bug here: when a block stopped close to the ramp head and then moved into its waiting place, the next block was still held behind it. After the fix, line counts match in 500 of 500 sets for rope, prying and bench, and q agrees within 0.2% on 20 sets.

**Fixed steps.** `check.py converge` uses fixed time steps on 20 sets (60 line counts). At 0.25, 1 and 2 s, q differs by up to 0.2%, 0.8% and 1.7%, and 2, 2 and 3 counts drop by a line. These are bench counts where twice the lines fed is whole or just above: fixed steps make events a little late, q a little low, and the count rounds down.

## How to reproduce

```sh
cd twin && npm ci --ignore-scripts && cd ..
node twin/test-track.js                            # quick checks
node experiments/step-transfer/study.mjs run       # all runs, 4 processes, about 40 minutes
node experiments/step-transfer/study.mjs audit
node experiments/step-transfer/summary.mjs && node experiments/step-transfer/figure.mjs
python3 experiments/step-transfer/test_check.py
cd experiments/step-transfer
node study.mjs draws > raw/draws.jsonl && node study.mjs tracks > raw/tracks.jsonl
python3 check.py run raw/draws.jsonl --out raw/check.jsonl && python3 check.py compare raw/check.jsonl raw/tracks.jsonl
python3 check.py converge raw/draws.jsonl --n 20
```

[results.json](results.json) has the summaries and [runs.csv](runs.csv) one row for each set.

## Limits

- Prying uses the rate of the sideways part of one lift cycle, repeated for about an hour with no reset or rest. One 20 s pause for each 190 mm is half pace, which weakens the lead.
- The labor of pulling or prying alone does not flip the verdict.
- Blocks must pass nearer lines, where crews and timber stand, on a step that a block already fills. The model only blocks the way during the first lift. This favors the levers.
- Stone always waits at the ramp head. Getting it onto the step and turning it is free.
- Crews walk back on other steps, which favors the levers.
- In the plan's runs, lines are worked out for one core block going to 100 m, then used for every height and stone.
- Stone does not go round a corner. Balance, footing and timber are not tested.
- All rates are assumed or rest on one modern trial, known to us second-hand.
- None of this shows what was done at Khufu.

## Changes from the plan

The plan was frozen before any run. Readings of unclear points: (1) At each height there are at most as many lines as fit on the one face. With the lever study's two-face limit instead, one step gives 112 in 27 years and fastest in 270: same verdict. (2) The bench sets the face back by its whole width, two blocks and the gap. (3) A waiting place is free when the first lift there is over. Freeing it when the lift starts changes no line count. (4) A line count counts as whole within 0.0000001. (5) q is timed from round 50 to round 250 by the last lift of each. (6) A tie between rope and prying goes to rope. (7) "Limit" means the one of travel, handoff or first lift that would add most if it took no time.

The plan asks for a check in small time steps. `check.py` instead moves the trains to the next moment anything changes.

Where a height has fewer lines, it also has fewer teams to set the left-out stones, one a line. This makes "both" slightly harsher on the levers.

**Added after the first results:** the flip table, the second results table, the two-face runs and single inputs at their ends. No rule of the plan changed.

## Credit

Ledger, inputs and the lever lines are from the [whole-build](../whole-build/README.md) and [lever lines](../lever-lines/README.md) studies. The lever trial is by Hodges, as reported by De Haan 2009.
