# Plan, written before any experiment was run

30 December 2026, base commit `1a5d2d0`.

**Question.** If a stranger clones this repository and follows [the registry](../registry.md), which experiments run, and do they print the numbers written in the text?

**What counts as an experiment.** Each `EXP`, `CAM`, `KCB`, `T` or `HYP` entry in the registry, and each entry without an ID that has its own heading. An entry with several commands is one row, or more if its parts can disagree.

**Method.** Start from a clean clone. Use only the commands written in the registry or in the report it links. Record exit status, CPU time and what had to be installed. Copy the headline numbers from the text before reading the output. Then compare.

**Three verdicts for a number.**

- *Match*: the output rounds to the published value at the precision printed in the text.
- *Differs*: it does not. Look for the cause in this order: version, seed, rounding, stale text, true error.
- *Not printed*: the command never shows it. Compute it from the same code if that takes a few lines, and say so.

**Conclusion check.** Read the stated conclusion beside the output. Ask only whether it follows from what was run. Do not judge the history.

**Limits set in advance.** No GPU. Skip a command after 10 CPU minutes and say so. Cheapest first.

**Control on the audit itself.** A checker that always says "match" is useless. For each experiment that the runner covers, change one input by a small amount and confirm that the runner fails. Report every change it misses.

**Smallest difference this can see.** Half a unit in the last digit printed in the text.

**What would change my mind.** I expect most rows to match, because continuous integration already runs many of these scripts. I would be wrong if more than one in ten headline numbers differ. A mismatch counts as a true error only when a minimal case shows it without the original script.
