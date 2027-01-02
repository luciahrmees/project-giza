"""Plan checks 3 and 4 on hand-made draws, and checks of the mover itself."""
import math
import random
import unittest

import check


def draw(**over):
    d = {"id": 1, "mu": 0.2, "pull": 250, "speed": 0.2, "stepStart": 1.2,
         "stepPace": 0.7, "pryPace": 1.0, "handoff": 3, "pitch": 0.9,
         "b": 1.25, "m": 2.5, "I": 600.0, "T1": 250.0, "spacing": 5.25,
         "rampWidth": 20.0, "side": 160.0, "above": 3}
    d.update(over)
    return d


def naive(J, spacing, g, v, handoff, I, T1, bench, dt, rounds=60):
    """One grid step at a time, no shortcuts."""
    lift_ok, empty, trains = [0.0] * J, [0.0] * J, []
    nxt, starts, k = J - 1, [], 0
    up = lambda x: math.ceil(x / dt - 1e-7) * dt
    while True:
        t = k * dt
        changed = True
        while changed:
            changed = False
            for tr in list(trains):
                j = tr[1]
                if tr[2] is None and tr[0] >= (j + 0.5) * spacing - 1e-7:
                    if bench:
                        tr[2] = up(max(t + handoff, empty[j]))
                        start = up(max(tr[2], lift_ok[j]))
                        empty[j] = start + T1
                    else:
                        start = up(max(t + handoff, lift_ok[j]))
                        tr[2] = up(start + T1)
                    lift_ok[j] = start + I
                    changed = True
                if tr[2] is not None and tr[2] <= t + 1e-7:
                    trains.remove(tr)
                    changed = True
            if not trains or trains[-1][0] >= g - 1e-7:
                if nxt == J - 1:
                    starts.append(t)
                    if len(starts) == rounds + 1:
                        return (rounds - 20) * J / (t - starts[20])
                trains.append([0.0, nxt, None])
                nxt = (nxt - 1) % J
                changed = True
        for i, tr in enumerate(trains):
            if tr[2] is None:
                stop = (tr[1] + 0.5) * spacing
                if i:
                    stop = min(stop, trains[i - 1][0] - g)
                tr[0] = max(tr[0], min(tr[0] + v * dt, stop))
        k += 1


class Check3(unittest.TestCase):
    def test_no_travel_no_handoff_no_first_lift_feeds_every_line(self):
        for bench in (False, True):
            for J in (1, 5, 17, 40):
                q = check.simulate(J, 5.25, 14.0, 1e12, 0.0, 600.0, 0.0, bench)
                self.assertAlmostEqual(q * 600.0, J, places=6)

    def test_one_line(self):
        spacing, v, h, T1 = 5.25, 0.14, 180.0, 250.0
        x = spacing / 2
        for g in (2.0, 14.0):          # waiting point on the step, or at the head
            for I in (100.0, 10000.0):
                q = check.simulate(1, spacing, g, v, h, I, T1, False)
                clear_and_arrive = h + T1 + min(x, g) / v
                self.assertAlmostEqual(1 / q, max(I, clear_and_arrive), places=4)


class Check4(unittest.TestCase):
    def test_speed_zero_feeds_no_extra_line(self):
        for way, over in (("rope", {"speed": 0}), ("pry", {"pryPace": 0}),
                          ("bench", {"speed": 0})):
            self.assertEqual(check.serve(draw(**over), way)["served"], 3)

    def test_longer_first_lift_never_feeds_more_on_a_step(self):
        rng = random.Random(1)
        for _ in range(30):
            d = draw(speed=rng.uniform(.15, .3), handoff=rng.uniform(1, 5),
                     I=rng.uniform(300, 1500), pryPace=rng.uniform(.5, 1.5))
            for way in ("rope", "pry"):
                last = math.inf
                for T1 in (0, 60, 150, 300, 600, 1200):
                    e = check.serve(dict(d, T1=T1), way)["e"]
                    self.assertLessEqual(e, last + 1e-6)
                    last = e

    def test_wider_spacing_never_gives_more_lines(self):
        rng = random.Random(2)
        for _ in range(30):
            d = draw(speed=rng.uniform(.15, .3), handoff=rng.uniform(1, 5),
                     I=rng.uniform(300, 1500), T1=rng.uniform(100, 300))
            for way in check.WAYS:
                last = math.inf
                for s in (3.5, 4.5, 5.5, 6.5, 7.5):
                    got = check.serve(dict(d, spacing=s), way)["served"]
                    self.assertLessEqual(got, last, (way, s, d))
                    last = got


class Mover(unittest.TestCase):
    def test_shortcuts_match_one_step_at_a_time(self):
        rng = random.Random(3)
        for _ in range(12):
            J = rng.randint(1, 5)
            args = (J, rng.uniform(3.5, 7), rng.uniform(3, 16),
                    rng.uniform(.05, .25), rng.uniform(60, 300),
                    rng.uniform(300, 900), rng.uniform(100, 300),
                    rng.random() < .5)
            a = check.simulate(*args, dt=2.0)
            b = naive(*args, dt=2.0)
            self.assertAlmostEqual(a / b, 1.0, delta=0.002, msg=args)

    def test_room(self):
        self.assertEqual(check.lines_that_fit(5.0, 1.0, 2.0, 5.0), 1)
        self.assertEqual(check.lines_that_fit(5.0, 1.0, 2.0, 4.9), 0)
        self.assertEqual(check.lines_that_fit(1.0, 1.0, 1.0, 500), 40)

    def test_compare(self):
        a = [{"id": 1, "served": {"rope": 5, "pry": 5, "bench": 5},
              "q": {w: [0.001, 0.002] for w in check.WAYS}}]
        self.assertTrue(check.compare(a, a))
        b = [dict(a[0], served={"rope": 7, "pry": 5, "bench": 5})]
        self.assertFalse(check.compare(a, b))


if __name__ == "__main__":
    unittest.main()
