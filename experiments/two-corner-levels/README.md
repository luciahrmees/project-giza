# Were level errors passed up the pyramid?

**Status: provisional, needs human review.** Claim label: Measured (published survey), with a statistical model stated below. It connects to the open question on [surveying during construction](../../docs/01-problem.md) and to the small pyramids of HYP-GC.

![The corner difference stays within a few inches while a hand-summed survey drifts by about 24 inches](img/result.svg)

## Result

Petrie's Plate VIII lists the level of every course at two opposite corners of Khufu's pyramid, northeast and southwest. This repository had used only the northeast column. We read the other one and asked what happened when one corner came out thicker than the other.

**Most of the mismatch was not carried upward.** From course 58 to 201, the two corners differ in course thickness by 21 mm (one standard deviation). In the fitted model only **3.9 mm per course** was passed on to the courses above. The 95% upper limit is **5.5 mm**. That is about 4% of the variance, and at most 7%.

**We found no sign of correction to a fixed level.** The small part that was passed on stayed. A pull back toward a common level within about 32 courses does not fit. The southwest corner crept upward and stood about 3 inches (8 cm) higher near courses 150 to 170. At course 201 the difference was 1.3 inches (3 cm).

**The planned main test failed its own check, so we do not use it.** It gave p = 0.02 for "level was shared". But a simulated pyramid with a slow drift and no sharing at all passes that test 93% of the time. The protocol said what to do in that case: rely on test 2 only.

| Quantity, courses 58 to 201 | Inches | Millimetres |
|---|---:|---:|
| Thickness mismatch between corners, one course (SD) | 0.81 | 21 |
| Part passed up, per course | 0.155 | 3.9 |
| Same, one-sided 95% upper limit | 0.215 | 5.5 |
| Local unevenness that is not passed up (SD) | 0.53 | 14 |
| Range of the corner difference | −3.6 to +2.1 | −91 to +53 |

## A useful comparison

In 1978 Georges Goyon published every course height at the northeast corner. He measured them one after another with a rigid metre and hoped the errors would cancel. We subtract Petrie's instrument levels at the *same corner*. The sum drifts from −15 to +9 inches by course 128. The same fit says 85% of the step variance was passed up.

So the method does find accumulation where it must exist. And stacking courses with a metre stick, with no levelling, drifts far more than the two corners of the pyramid did.

## What this means for the models here

- Any sequence should keep opposite corners in step to about 5.5 mm per course or better, on top of local unevenness of about 14 mm. The hauling, lifting and clock models have no separate step for this.
- It does **not** favour a ramp, a lift or any other route. We looked for such a link and found none.
- **Small pyramids first (HYP-GC): not settled.** The planned tier test gave a tiny p value, but a drift with no resets passes it in all 200 simulated cases. It cannot tell whether level was shared inside a tier.
- A [2026 preprint](https://zenodo.org/records/20123423) argues that a course-by-course chain could not reach the pyramid's precision, so a fixed datum was needed. We read only its abstract. For *level* alone, these two corners look like a good chain. They do not require a fixed datum, and they do not rule out one that acted over more than about 32 courses. They say nothing on plan position or orientation.

## Method

The question, tests and decision rules were committed in [PROTOCOL.md](PROTOCOL.md) before courses 58 to 201 of the southwest column were read. Courses 1 to 57 had already been seen and are called exploratory.

1. Let *d* be the northeast level minus the southwest level at each course.
2. Fit *d* as a random walk (errors passed up) plus independent noise at each course (errors that stay local). Report the walk step and its upper limit.
3. Let the walk be pulled back with a memory of τ courses. Report the shortest τ within the 95% interval.

Petrie's survey cannot itself create or hide much drift. He read levels to 0.01 inch "to avoid cumulative errors", and his loop up one corner, over the top and down the other closed to 0.2 inch ([chapter 6, section 23](https://www.ronaldbirdsall.com/gizeh/petrie/c6.html)).

## Checks

| Check | Result |
|---|---|
| Placebo: the same steps in random order | Walk step 0.67 to 0.81 inch, against 0.155 for the real order |
| Control: Goyon minus Petrie | Walk step 1.19 inches. 85% passed up. Test 1 p = 0.93, as it should be |
| Is the upper limit honest? | It covers the true value in 94% of 400 simulated pyramids |
| Could we have seen a 20-course correction? | Yes. None of 400 simulated pyramids with that memory gave a limit as long as ours |
| Unclear digits dropped | Walk step 0.160, limit 0.230 |
| Largest 5% of steps clipped | 0.165, limit 0.225. At most 11% passed up |
| Lower half, upper half | 0.070 and 0.170, limits 0.165 and 0.255. At most 13% passed up |
| All courses, 1 to 201 | 0.155, limit 0.230 |
| Repository's uncorrected northeast values | 0.140, limit 0.210 |

The no-correction finding is weaker than the first one. On the full range it holds to 21 courses, on the upper half only to 9, and the lower half alone cannot show it. Courses 1 to 57 also allow a fast correction.

Test 1 also depends on the block length: p = 0.03 with blocks of 3, 0.11 with 5 and 0.30 with 10. That is another reason not to use it.

## Corrections to the course table

Two readings of the plate were compared: ours and the [corrected table by Ronald Birdsall](https://www.ronaldbirdsall.com/gizeh/errata/levels.html), who used two original printings. The southwest columns agree on 196 of 201 courses. The other five are digits that are faint or damaged in the online scan.

The northeast column in [model.js](../../twin/model.js) differs from the plate at 12 courses: 36, 73, 74, 89, 105, 125, 135, 137, 157, 159, 160 and 175. Courses 135, 137 and 160 are off by 2.0 inches. `levels.csv` holds the corrected value beside the old one. We did **not** change `model.js`, because other studies depend on it. Course 50 is still unclear: 1697.0 or 1697.6.

## What it cannot show

- **We cannot say why the unevenness stayed local.** A mason may have trimmed the next course to suit. Or the ledge was worn, or the rod stood on a bump. If the bumps at the northeast were real, Goyon's thicknesses should share them. Over courses 58 to 201 they do not: the slope is −0.19 where real bumps give a positive value. Over all courses it is +0.17, mostly from the low courses. So the bound on what was passed up is firm. The size of what the builders corrected is not.
- Two corners only. A tilt along the other diagonal, or a sag at mid-face, is invisible here.
- These are the surviving core courses, not the lost casing or the inside of the pyramid.
- Settlement or earthquakes since construction would add to the drift. The builders' own share could be smaller than the limit.
- The walk and noise model is simple. The spread changes with height, and one course (97) stands out.

## Next measurement

Level every course at all four corners and at mid-face, from one modern scan with a stated datum. Bumps would differ from point to point. A tilt of the working platform would show at all of them together. That would separate trimming from drift, and would allow a fair test of resets at the tops of the HYP-GC tiers.

## Changes from the protocol

- The protocol named the northeast values in `model.js`. They turned out to contain errors, so the corrected values are used. Both versions are reported.
- Goyon's course numbers match Petrie's only up to course 128. We set that limit by comparing thicknesses, before running the control.
- Added after the first results: the share passed up, the placebo, the simulations of the limits, the false alarm rate of the tier test, the change over several courses in the figure, and the bump check against Goyon.

## Run

```sh
cd experiments/two-corner-levels
python3 corners.py --check   # numpy, fixed seeds, one to two minutes
python3 build_levels.py      # rewrites levels.csv from the readings
python3 figure.py            # redraws the figure
python3 -m unittest discover -p 'test_*.py'
```

## Sources and prior work

- W. M. F. Petrie, *The Pyramids and Temples of Gizeh*, 1883, [Plate VIII](https://www.ronaldbirdsall.com/gizeh/petrie/photo/plate8.html) and [chapter 6](https://www.ronaldbirdsall.com/gizeh/petrie/c6.html).
- R. Birdsall, [Corrected Great Pyramid Course Elevations](https://www.ronaldbirdsall.com/gizeh/errata/levels.html), 2003. He notes that course 3 corrected the uneven top of course 2. His table is used as a check and is not copied here.
- G. Goyon, [Les rangs d'assises de la Grande Pyramide](https://d1g9lvwdq3dcse.cloudfront.net/documents/goyon_bifao_78_1978.pdf), BIFAO 78, 1978, pp. 405-413. The transcribed heights add up to his printed total, 138.745 m.
- B. R. Davis, [On the Infeasibility of Sequential Control in Pyramidal Construction](https://zenodo.org/records/20123423), preprint, 2026. Abstract only.

A brief search found no earlier test of error accumulation between Petrie's two corners. It was not exhaustive.

## Rights

Code is offered under Apache 2.0 and the original prose under CC BY 4.0, following `LICENSING.md`. Petrie's 1883 plate is in the public domain. Goyon's 201 measured heights are reproduced as cited data and are not relicensed. No scan or page image is included.
