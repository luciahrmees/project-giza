# Protocol: did level errors pile up between two corners?

Written 30 December 2026, before the main data were read. The file is committed on its own so the order can be checked.

## Question

Khufu's builders laid more than 200 courses of uneven stone. When one corner came out a little thick, was the error passed on to every course above it, or was it taken out again?

The repository compares ways to move stone. It uses only the northeast column of Petrie's Plate VIII. The plate also lists the levels at the southwest corner, diagonally opposite and up to about 325 m away. The difference between the two columns is a natural experiment. No route or lifting model in the repository says how level was shared across the terrace. If it was shared often, every model must allow for it.

## Rival accounts

- **Stacked.** Each course follows the one below at its own corner. Thickness errors add up. The corner difference is a random walk.
- **Shared level.** Courses are brought back toward a common level. The corner difference stays bounded.
- **Shared only between terraces.** Small pyramids are built, the lanes are filled to a common level, and the next tier starts (HYP-GC). Errors add up inside a tier and reset at its top.

## What had been seen already

Honest disclosure. Before writing this I had looked at the left third of the plate, courses 1 to 57. The two columns there looked close, often within an inch. A web search summary also said that course 2 is uneven and that course 4 is nearly level again. So courses 1 to 57 are **exploratory**. The rest of the southwest column, courses 58 to the top, had not been viewed. It is the **confirmatory** set. I had also seen Goyon's table of course heights, but had not compared it with anything.

## Data

- Northeast: the 203 values already in `twin/model.js` (Petrie 1883, Plate VIII).
- Southwest: read from the plate image, course by course.
- Check on both: the separate "Corrected Great Pyramid Course Elevations" page by Ronald Birdsall. It was downloaded but not opened. The plate rules where the two disagree. Each disagreement is listed.
- Control: Goyon 1978, BIFAO 78, pp. 410-412. He measured each course by hand, one after another, at the same northeast corner, to about half a centimetre.

Petrie read the levels with an instrument to 0.01 inch "to avoid cumulative errors" and printed tenths. His loop from northeast to southwest, over the top and back, closed to 0.2 inch (chapter 6, section 23). So survey error cannot itself make a large random walk.

Let d(k) be the northeast level minus the southwest level at the top of course k, in inches. Let e(k) = d(k) - d(k-1).

## Tests, fixed now

1. **Primary.** Statistic: the standard deviation of d over the confirmatory courses. Null, "stacked": the steps e(k) could have come in any order. Shuffle them in blocks of two neighbours, 20,000 times, and rebuild d. One-sided p is the share of shuffles whose spread is as small as the real one. Shared level is supported if p < 0.05. Blocks of two keep a lump on one ledge, which raises one step and lowers the next, together.
2. **How much accumulation could hide?** Fit a random walk plus independent surface noise. Report the 95% upper limit on the random walk step.
3. **How long did an error last?** Fit a mean-reverting process (AR(1)) plus noise. Report the time constant in courses, with a 95% profile likelihood interval.
4. **Terraces.** Take the tier boundaries of the default small-pyramid model in `twin/gc/terraces.js`. Shuffle pairs of steps only inside each tier. If the real spread inside tiers is again smaller (p < 0.05), level was shared inside tiers too, not only when a tier was finished.

## Controls

- **Method check on real data.** Goyon's hand measurements are summed course by course, so their error against Petrie's instrument levels at the same corner should pile up. Test 1 should *not* find shared level there. If it does, the test is not trustworthy and I will say so. Use the stretch where both authors number the courses alike.
- **False alarms.** Simulate stacked corners with different amounts of surface noise and count how often test 1 wrongly reports shared level.
- **Power.** Simulate shared level with different time constants.

## Robustness

Block lengths 1, 3, 5 and 10; remove a straight-line trend; drop courses where the two transcriptions disagree or a digit is unclear; clip the largest 5% of steps; lower and upper halves; all courses 1 to the top.

## What would change my mind

- p of 0.05 or more in test 1: no evidence that level was shared. Report that.
- The Goyon control also "passes": the test is not specific. Withdraw the claim.
- High false alarm rate at the fitted noise level: rely on test 2 only, and say the claim is weaker.

## What it cannot show

Even a clear result does not say who levelled, with what tool, or which ramp was used. It covers two corners of the surviving core, not the casing or the interior.
