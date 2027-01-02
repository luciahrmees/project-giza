# Plan, written before any run

**Question.** Can one step on a face of the pyramid carry stone from the head of a ramp to enough lever lines?

**Why it matters.** The [lever lines study](../lever-lines/README.md) finds that a ramp followed by levers keeps its lead only if stone reaches lines away from the ramp. At least 8 lines are needed. With lines only above the ramp, 26 of 500 sets of inputs finish in 27 years, not 226. That study moves stone to the other lines for free. This one charges for it.

**What is known before the run.** The 8 line threshold, the years with lines only above the ramp and the years for every other way up are published there. A rough estimate by hand suggests that one step feeds about one or two lines on each side of the ramp. So the answer may lie close to the threshold. No program had been written when this plan was fixed.

## The place

The ramp reaches the middle of one face at the handover height. Its head is as wide as the ramp. Lines directly above it are fed from the ramp. All other lines stand on the same face, left and right of the ramp head, and are fed along the step at the handover height. Stone does not go round a corner of the pyramid. Nothing else is moved along that step.

The step is as deep as the first stage of the lever lines: half a block plus a margin of 5 to 15 cm. **A block fills it.** Nobody can pass a block on the step and no block can pass another.

Line j on one side is centered at x = (j − ½) × spacing from the edge of the ramp head. Spacing is b + 2 × reach, and b is the side of a square block, as in the lever lines study. The room on each side is (side of the pyramid at the handover − ramp width) / 2.

## Three ways to move a block sideways

Mass m is the core block at the first course at or above 100 m. Each way has a front f, the clear step it needs ahead of the block.

1. **Rope.** n = ceil(stepStart × μ m g / pull) people pull in single file ahead of the block, f = 1 + n × pitch. Speed is speed × stepPace.
2. **Prying.** A crew levers the block along, f = 1. Speed is 0.19 m / 20 s × pryPace / max(1, m / 2.5).
3. **Bench.** The step is widened to 2b + pass. Blocks travel on the outer half and wait on the inner half at their line. Pullers go two abreast: f = 1 + ceil(n/2) × pitch. Speed as for rope. To make the bench, all stone above it on this face is set back by the same width. That stone is set last, like the other stones left out.

Crews walking back use other steps and never block the way. Pulling labor on the step is reported, not charged. Both choices favor the levers.

## Traffic rule

A train reaches from b/2 + 1 behind the center of its block to b/2 + f ahead of it. Trains start at x = 0, keep their order and never overlap while on the step. So the centers of two blocks that follow each other are at least g = b + 1 + f apart. Stone is always waiting at the ramp head. A line is fed only if x + b/2 + f still fits on its side.

Blocks are sent in rounds, farthest line first, one to each of J lines. At its line:

- the block stops and is freed after `handoff`
- it is lifted when the line is ready: at least I after the previous lift at that line started. I is the time between blocks of a full line from the lever lines study, all its rules on, for a block going to 100 m
- **on the step** it blocks the way until the first lift is over, T1 = (lift and sideways move of the first stage, no reset)
- **on a bench** it blocks the way until it is free and the waiting place at its line is empty.

q(J) is the long-run number of blocks per second on one side: the mean over 200 rounds after 50 warm-up rounds. The step feeds the equivalent of e = max over J of q(J) × I full lines on each side, J from 1 to what fits, at most 40.

**Lines served** = floor(lines above the ramp + 2e), never less than the lines above the ramp.

## Runs

500 published draws with the lever lines inputs, plus six new ones, seed 4502. Ramp then levers, all lever rules on, one cap on the number of lines for each draw.

1. Control: lines only above the ramp. Must repeat the published column `over-ramp`.
2. Rope. 3. Prying. 4. **One step: for each draw the better of rope and prying by lines served.** This run gives the verdict.
5. Bench, with its stone set back.
6. Best layout, first 100 draws, drawn people and 40,000: one step and bench, same layouts as the lever lines study, compared with its published best layouts of the other ways.

Other ways up keep their published years from `../lever-lines/runs.csv`, column `full`.

## Outcomes and the rule for the verdict

The same rule as in the lever lines study. **The lead survives** if ramp then levers is strictly the fastest in more than half of 500 draws and finishes in 27 years in more draws than any other way. **The lead is lost** if neither holds. Otherwise it is **weakened**.

Also reported: lines served and the share of draws with 8 or more, what limits the step (travel, handoff, first lift, or room), pulling labor for each block, extra stone set last for the bench, and which inputs explain the spread.

Not a gate: the middle of a block is 5 to 15 cm from the edge of the step. The report gives the sideways drift, in centimeters for each meter moved, that would tip it over before the nearest and the farthest line used.

## Checks and tolerances, fixed now

1. The control run repeats `over-ramp` exactly.
2. A separate Python program, written from this plan, moves the trains in small time steps instead of computing events. It reads the same draws. Lines served must match in at least 98% of 500 draws for each of the three ways, never differ by more than one, and q(J) must agree within 1% for 20 draws.
3. By hand: with no travel, no handoff and a first lift of zero, a side feeds as many lines as it has. With one line, 1/q is the larger of I and the time for one block to clear and the next to arrive.
4. Break it: speed zero feeds no extra line. A longer first lift never feeds more lines on a step. A wider spacing never gives more lines in the same room.
5. The ledger audit finds no mismatch for five draws of the bench run, and every stone is placed.

## What would change my mind

- If the two programs disagree beyond the tolerance, no count is reported as a result.
- If the verdict turns on one assumed input, or on the choice of sending the farthest block first, say so first.
- If the lead survives on one step, say so as plainly as if it did not.
- None of this can show what was done at Khufu.
