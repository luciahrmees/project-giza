# SPDX-License-Identifier: Apache-2.0
"""Did level errors pile up between two corners of Khufu's pyramid?
Run: python3 corners.py          (numpy, fixed seed, one to two minutes; writes results.json)
     python3 corners.py --check  (recompute and compare with results.json)
Tests 1 to 4 were fixed in PROTOCOL.md before courses 58 to 201 of the southwest column were read.
The README lists what was added later."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
FIRST = 58            # first confirmatory course
TOP = 201             # last course with a southwest level
SHUFFLES = 20_000
# Tiers of the default small-pyramid model: twin/gc/terraces.js, width 12, length 130, depth 110.
TIERS = [(1, 10), (11, 25), (26, 39), (40, 54), (55, 71), (72, 89), (90, 104), (105, 123),
         (124, 144), (145, 167), (168, 192), (193, 217)]


def load():
    rows = list(csv.DictReader(open(HERE / "levels.csv")))
    get = lambda name: np.array([float(r[name] or "nan") for r in rows])
    return {n: get(n) for n in ("course", "ne_in", "sw_in", "unclear", "ne_repo_in", "goyon_course_cm")}


def orders(m, block, n, rng):
    """n reorderings of m steps as an index table, moving whole blocks of neighbours. Random phase."""
    out = np.empty((n, m), int)
    steps = np.arange(m)
    for i in range(n):
        group = (steps + rng.integers(block)) // block          # block number of each step
        out[i] = np.argsort(rng.random(group[-1] + 1)[group], kind="stable")
    return out


def shuffled(e, block, n, rng):
    return e[orders(len(e), block, n, rng)]


def spread(d, axis=-1):
    return np.std(d, axis=axis)


def order_test(d, block=2, n=SHUFFLES, rng=None):
    """Share of reorderings whose spread is as small as the real one. Small p: errors were taken out."""
    rng = rng or np.random.default_rng(1)
    e = np.diff(d)
    paths = np.cumsum(shuffled(e, block, n, rng), axis=1)
    paths = np.hstack([np.zeros((n, 1)), paths])
    s = spread(paths)
    return {"spread": float(spread(d)), "shuffled_median": float(np.median(s)),
            "shuffled_5_95": [float(x) for x in np.percentile(s, [5, 95])],
            "p": float((1 + np.sum(s <= spread(d) + 1e-12)) / (n + 1))}


def tier_test(d, courses, block=2, n=SHUFFLES, rng=None):
    """As order_test, but steps move only inside their own tier. Statistic: pooled spread inside tiers."""
    rng = rng or np.random.default_rng(2)
    total, null, used = 0.0, np.zeros(n), []
    for a, b in TIERS:
        x = d[(courses >= a - 1) & (courses <= b)]      # from the platform below to the top of the tier
        if len(x) < 6:
            continue
        used.append([a, b])
        paths = np.hstack([np.zeros((n, 1)), np.cumsum(shuffled(np.diff(x), block, n, rng), axis=1)])
        total += len(x) * np.var(x)
        null += len(x) * np.var(paths, axis=1)
    return {"tiers": used, "pooled_ratio_to_median": float(np.sqrt(total / np.median(null))),
            "p": float((1 + np.sum(null <= total + 1e-12)) / (n + 1))}


def step_cov(m, phi, noise):
    """Covariance of m steps of AR(1) (unit innovations) plus independent surface noise."""
    lag = np.abs(np.subtract.outer(np.arange(m), np.arange(m)))
    if phi >= 1:
        c = np.eye(m)
    else:
        g = lambda h: phi ** h / (1 - phi ** 2)
        c = 2 * g(lag) - g(np.abs(lag - 1)) - g(lag + 1)
    return c + noise * (2 * (lag == 0) - (lag == 1))


def loglik(e, phi, noise, sigma2=None):
    m = len(e)
    L = np.linalg.cholesky(step_cov(m, phi, noise))
    z = np.linalg.solve(L, e)
    q, logdet = z @ z, 2 * np.log(np.diag(L)).sum()
    s2 = q / m if sigma2 is None else sigma2
    return -0.5 * (m * np.log(2 * np.pi * s2) + logdet + q / s2), s2


TAUS = np.unique(np.concatenate([np.linspace(0.5, 5, 10), np.geomspace(5, 2000, 30), [np.inf]]))
NOISES = np.concatenate([[0], np.geomspace(0.02, 5e3, 30)])
STEPS = np.linspace(0.005, 3, 600)          # candidate random walk steps, inches
FLOORS = np.concatenate([[0], np.geomspace(1e-4, 30, 150)])


def memory_profile(E):
    """Best log-likelihood for each memory. E holds one series of steps per column."""
    m, out = len(E), []
    for tau in TAUS:
        lls = []
        for r in NOISES:
            L = np.linalg.cholesky(step_cov(m, np.exp(-1 / tau), r))
            q = (np.linalg.solve(L, E) ** 2).sum(0)
            lls.append(-0.5 * (m * np.log(2 * np.pi * q / m) + 2 * np.log(np.diag(L)).sum() + m))
        out.append(np.max(lls, axis=0))
    return np.array(out)                    # memories x series


def shortest_memory(profile):
    """Lower end of the 95% interval for memory. The last row of the profile is a pure random walk."""
    return np.array([TAUS[p >= p.max() - 1.92][0] for p in profile.T])


def walk_fit(E):
    """Random walk plus surface noise. Best walk step, its noise, and the one-sided 95% limit, per series."""
    m = len(E)
    lam, vec = np.linalg.eigh(step_cov(m, 1.0, 1.0) - np.eye(m))
    z2 = (vec.T @ E) ** 2
    prof, arg = [], []
    for s in STEPS:
        v = s * s + FLOORS[:, None] * lam
        ll = -0.5 * (np.log(2 * np.pi * v).sum(1)[:, None] + (1 / v) @ z2)
        prof.append(ll.max(0))
        arg.append(ll.argmax(0))
    prof, arg = np.array(prof), np.array(arg)
    best = prof.argmax(0)
    n = np.arange(E.shape[1])
    limit = np.array([STEPS[p >= p.max() - 1.353][-1] for p in prof.T])
    return STEPS[best], np.sqrt(FLOORS[arg[best, n]]), limit


def fit(d):
    e = np.diff(d)[:, None]
    p = memory_profile(e)
    step, noise, limit = (float(x[0]) for x in walk_fit(e))
    total = float(np.mean(e ** 2))
    return {"walk_step_in": step, "walk_step_upper95_in": limit, "surface_noise_in": noise,
            "share_of_step_variance_passed_up": step ** 2 / total,
            "share_passed_up_upper95": min(1.0, limit ** 2 / total),
            "shortest_memory_95_courses": float(shortest_memory(p)[0]),
            "loglik_gain_of_mean_reversion": float(p[:-1].max() - p[-1, 0])}


def lagged(d, lags=(1, 2, 3, 5, 10, 20, 40)):
    """Mean squared change of d over q courses. Flat: errors stay local. Rising in line with q: they pile up."""
    return {str(q): float(np.mean((d[q:] - d[:-q]) ** 2)) for q in lags if q < len(d) // 2}


def simulate(m, step, noise, tau, rng):
    """One corner difference: AR(1) with memory tau (None = random walk) plus surface noise."""
    w = rng.normal(0, step, m)
    phi = 1.0 if tau is None else np.exp(-1 / tau)
    x, out = 0.0, np.empty(m)
    for i in range(m):
        x = phi * x + w[i]
        out[i] = x
    return out + rng.normal(0, noise, m)


def rate(m, step, noise, tau, rng, trials=1000, n=999):
    """Share of simulated corners for which test 1 gives p < 0.05. One table of shuffles serves all trials."""
    table, hits = orders(m - 1, 2, n, rng), 0
    for _ in range(trials):
        d = simulate(m, step, noise, tau, rng)
        paths = np.hstack([np.zeros((n, 1)), np.cumsum(np.diff(d)[table], axis=1)])
        hits += (1 + np.sum(spread(paths) <= spread(d) + 1e-12)) / (n + 1) < 0.05
    return hits / trials


def study():
    t = load()
    d_all = t["ne_in"] - t["sw_in"]
    k = t["course"]
    main = (k >= FIRST) & (k <= TOP)
    d, c = d_all[main], k[main]
    out = {"courses": [FIRST, TOP], "n": int(main.sum())}
    e = np.diff(d)
    out["difference_in"] = {"mean": float(d.mean()), "min": float(d.min()), "max": float(d.max()),
                            "at_201": float(d[-1]), "step_sd": float(e.std(ddof=1)),
                            "step_autocorr_lag1": float(np.corrcoef(e[1:], e[:-1])[0, 1])}
    out["test1"] = order_test(d)
    out["fit"] = fit(d)
    out["lagged_sq_in2"] = lagged(d)
    span = d_all[(k >= FIRST - 1) & (k <= TOP)]
    out["test4_tiers"] = tier_test(span, k[(k >= FIRST - 1) & (k <= TOP)])

    # Real-data control: a surveyor who added up courses by hand, at the same corner.
    hand = np.cumsum(t["goyon_course_cm"]) / 2.54 - t["ne_in"]
    ok = k <= HAND_LAST
    out["control_goyon"] = {"courses": [1, HAND_LAST], **order_test(hand[ok]),
                            "drift_at_end_in": float(hand[ok][-1])}
    ok = ok & (k >= FIRST)
    out["control_goyon"]["fit"] = fit(hand[k <= HAND_LAST])
    out["control_goyon"]["lagged_sq_in2"] = lagged(hand[k <= HAND_LAST])
    out["control_goyon_same_range"] = {"courses": [FIRST, HAND_LAST], **order_test(hand[ok])}

    # Above it, compare Goyon's course j with Petrie's course j + 1.
    j = np.arange(HAND_LAST + 1, TOP)                    # Goyon 129..200
    upper = np.cumsum(t["goyon_course_cm"][j - 1]) / 2.54 - (t["ne_in"][j] - t["ne_in"][HAND_LAST])
    out["control_goyon_upper"] = {"courses": [HAND_LAST + 2, TOP], **order_test(upper)}

    # Robustness
    r = {}
    for b in (1, 3, 5, 10):
        r[f"block_{b}"] = order_test(d, b)["p"]
    x = np.arange(len(d))
    r["trend_removed"] = order_test(d - np.polyval(np.polyfit(x, d, 1), x))["p"]
    keep = t["unclear"][main] == 0
    r["unclear_dropped"] = order_test(d[keep])["p"]
    lim = np.quantile(np.abs(e), 0.95)
    r["steps_clipped"] = order_test(np.concatenate([[0], np.cumsum(np.clip(e, -lim, lim))]))["p"]
    half = len(d) // 2
    r["lower_half"] = order_test(d[:half])["p"]
    r["upper_half"] = order_test(d[half:])["p"]
    r["all_1_to_201"] = order_test(d_all[k <= TOP])["p"]
    r["exploratory_1_to_57"] = order_test(d_all[k < FIRST])["p"]
    r["repo_northeast_values"] = order_test((t["ne_repo_in"] - t["sw_in"])[main])["p"]
    out["robustness_p"] = r

    # The same model on other cuts of the data
    cuts = {"unclear_dropped": d[keep],
            "steps_clipped": np.concatenate([[0], np.cumsum(np.clip(e, -lim, lim))]),
            "lower_half": d[:half], "upper_half": d[half:], "all_1_to_201": d_all[k <= TOP],
            "exploratory_1_to_57": d_all[k < FIRST],
            "repo_northeast_values": (t["ne_repo_in"] - t["sw_in"])[main]}
    out["robustness_fit"] = {name: fit(x) for name, x in cuts.items()}

    # Are the bumps real stone? If so, Goyon's own northeast thicknesses should share them (slope above 0).
    thick = lambda name: np.diff(np.concatenate([[0], t[name]]))
    ne, sw, goyon = thick("ne_in"), thick("sw_in"), np.full(len(k), np.nan)
    goyon[:HAND_LAST] = t["goyon_course_cm"][:HAND_LAST] / 2.54
    goyon[HAND_LAST + 1:TOP] = t["goyon_course_cm"][HAND_LAST:TOP - 1] / 2.54
    for name, use in (("58_to_201", main), ("1_to_201", k <= TOP)):
        use = use & ~np.isnan(goyon)
        x, y = (ne - sw)[use], (goyon - (ne + sw) / 2)[use]
        x, y = x - x.mean(), y - y.mean()
        turned = [float(np.roll(x, j) @ y / (x @ x)) for j in range(5, len(x) - 5)]
        out.setdefault("bump_check_slope", {})[name] = {"slope": float(x @ y / (x @ x)),
                                                        "placebo_sd": float(np.std(turned))}

    # Placebo: the same steps in random order. Every step is then carried upward.
    rng = np.random.default_rng(4)
    s, _, lim95 = walk_fit(shuffled(e, 1, 500, rng).T)
    out["placebo_shuffled_walk_step_in"] = [float(x) for x in np.percentile(s, [5, 50, 95])]

    # False alarms and power of test 1
    rng = np.random.default_rng(3)
    total = e.var(ddof=1)
    f = out["fit"]
    size = {f"{int(100 * s)}% of step variance is surface noise":
            rate(len(d), np.sqrt(total * (1 - s)), np.sqrt(total * s / 2), None, rng)
            for s in (0, 0.25, 0.5, 0.75, 0.9)}
    size["fitted walk and noise"] = rate(len(d), f["walk_step_in"], f["surface_noise_in"], None, rng)
    out["test1_false_alarms"] = size
    out["test1_power"] = {f"memory {tau} courses, no noise": rate(len(d), np.sqrt(total), 0, tau, rng)
                          for tau in (2, 5, 10, 20, 40)}

    # The tier test meets the same surface noise. Series start one platform below the first course.
    hits = 0
    for _ in range(200):
        x = simulate(len(span), f["walk_step_in"], f["surface_noise_in"], None, rng)
        hits += tier_test(x, k[(k >= FIRST - 1) & (k <= TOP)], 2, 199, rng)["p"] < 0.05
    out["test4_false_alarm_at_fitted_walk"] = hits / 200

    # Is the walk limit honest, and could the fit have seen a pull back to a common level?
    sims = lambda tau: np.array([np.diff(simulate(len(d), f["walk_step_in"], f["surface_noise_in"], tau, rng))
                                 for _ in range(400)]).T
    walks = sims(None)
    out["calibration"] = {"walk_limit_covers_truth": float(np.mean(walk_fit(walks)[2] >= f["walk_step_in"]))}
    for tau in (5, 10, 20):
        low = shortest_memory(memory_profile(sims(tau)))
        out["calibration"][f"true memory {tau}: share with lower limit at or above the observed one"] = float(
            np.mean(low >= f["shortest_memory_95_courses"]))
    return out


# Goyon and Petrie number the courses alike up to this one. Thicknesses then match with a shift of one
# (Goyon 129 is Petrie 130). Chosen from the thickness match, before the control was run.
HAND_LAST = 128


def same(a, b, tol=2e-3):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[x], b[x]) for x in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    return abs(a - b) <= tol


def rounded(o):
    if isinstance(o, dict):
        return {a: rounded(b) for a, b in o.items()}
    if isinstance(o, list):
        return [rounded(b) for b in o]
    return round(o, 4) if isinstance(o, float) else o


if __name__ == "__main__":
    res = rounded(study())
    path = HERE / "results.json"
    if "--check" in sys.argv:
        old = json.loads(path.read_text())
        assert same(old, res), "results differ from results.json"
        print("results.json reproduced")
    else:
        path.write_text(json.dumps(res, indent=1) + "\n")
        print(json.dumps(res, indent=1))
