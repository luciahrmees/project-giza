# SPDX-License-Identifier: Apache-2.0
"""Offline and quick. Needs Python only: python3 -m unittest test_audit"""
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402
import ballast_limit as limit  # noqa: E402
import checks  # noqa: E402

REGISTRY = (audit.ROOT / checks.REG).read_text(encoding="utf-8")


def row(name):
    return next(r for r in audit.EXPERIMENTS if r["id"] == name)


class Rules(unittest.TestCase):
    def test_tolerance_is_half_a_unit_in_the_last_printed_digit(self):
        for text, value in (("38,070", .5), ("19.76", .005), ("4.0", .05), ("55", .5)):
            self.assertAlmostEqual(audit.tolerance(text), value, places=6)

    def test_numbers_as_printed_in_the_text(self):
        self.assertEqual([audit.number(t) for t in ("1,811,565", "−155", "three", "0.0651")],
                         [1811565, -155, 3, .0651])

    def compare(self, text, quote, output, where=r"v=([\d.]+)"):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "page.md").write_text(text, encoding="utf-8")
            return audit.compare(folder, ("page.md", quote, where), audit.Output(output, folder))

    def test_agreement_and_disagreement(self):
        self.assertTrue(self.compare("It takes 4.82 m.", "takes [[4.82]] m", "v=4.8241")[0][2])
        self.assertFalse(self.compare("It takes 4.82 m.", "takes [[4.82]] m", "v=4.826")[0][2])

    def test_changed_text_or_output_is_an_error_not_a_pass(self):
        with self.assertRaises(LookupError):
            self.compare("It takes 5 m.", "takes [[4.82]] m", "v=4.82")
        with self.assertRaises(LookupError):
            self.compare("It takes 4.82 m.", "takes [[4.82]] m", "nothing")


class Coverage(unittest.TestCase):
    def test_every_registry_entry_has_a_row_or_a_reason(self):
        self.assertEqual(audit.uncovered(REGISTRY), [])
        self.assertEqual(audit.uncovered("## T-099 · New trial\n"), ["T-099 · New trial"])

    def test_every_quote_is_in_the_text(self):
        for r in audit.EXPERIMENTS:
            for path, quote, *_ in r["numbers"] + r.get("known", []):
                with self.subTest(r["id"], quote=quote):
                    self.assertIn(audit.MARK.sub(r"\1", quote),
                                  (audit.ROOT / path).read_text(encoding="utf-8"))

    def test_every_mutation_target_exists(self):
        for r in audit.EXPERIMENTS:
            for path, old, new in r["mutations"]:
                with self.subTest(r["id"]):
                    self.assertNotEqual(old, new)
                    self.assertIn(old, (audit.ROOT / path).read_text(encoding="utf-8"))


class Runs(unittest.TestCase):
    def test_a_row_passes_then_fails_when_an_input_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("experiment.py", "docs/04-lift.md", "web/run.json",
                         "research/evidence.json", "research/hypotheses.json"):
                Path(folder, name).parent.mkdir(exist_ok=True)
                shutil.copy(audit.ROOT / name, Path(folder, name))
            self.assertEqual(audit.check(folder, row("EXP-001")), (3, [], []))
            self.assertEqual(audit.mutate(folder, row("EXP-001")), [])
            self.assertEqual(audit.check(folder, row("EXP-001"))[1], [])

    def test_a_row_that_already_fails_does_not_count_as_catching(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "in.txt").write_text("1", encoding="utf-8")
            broken = dict(id="x", run=["exit 3"], numbers=[], mutations=[("in.txt", "1", "2")])
            self.assertIn("before any change", audit.mutate(folder, broken)[0])

    def test_a_mutation_leaves_no_output_behind(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "in.txt").write_text("v=1\n", encoding="utf-8")
            copies = dict(id="x", run=["cp in.txt out.txt; cat out.txt"],
                          numbers=[("in.txt", "v=", lambda o: [])],
                          mutations=[("in.txt", "v=1", "w=2")])
            self.assertEqual(audit.mutate(folder, copies), [])
            self.assertEqual(Path(folder, "out.txt").read_text(encoding="utf-8"), "v=1\n")

    def test_a_failing_command_fails_the_row(self):
        with tempfile.TemporaryDirectory() as folder:
            got = audit.check(folder, dict(run=["exit 3"], numbers=[]))
            self.assertIn("exit 3", got[1][0])

    def test_unknown_row(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
            audit.main(["T-000"])


class BallastLimit(unittest.TestCase):
    def test_without_the_limit_it_is_the_published_model(self):
        s = limit.NOMINAL
        self.assertAlmostEqual(limit.walking(s)[0], limit.hb.walk_rate(s), places=12)
        for assist, sets in ((0, 1), (20, 1), (40, 2), (58, 1)):
            stones, people = limit.hb.simulate("partial", [1, assist, sets, 0], s)
            self.assertAlmostEqual(limit.partial(s, assist, sets)[0], stones / people / 8, places=12)

    def test_force_per_person_in_the_walking_control(self):
        self.assertAlmostEqual(limit.walking(limit.NOMINAL)[2], 465, delta=.5)
        rate, crew, newtons = limit.walking(limit.NOMINAL, limit.LIMIT_N)
        self.assertEqual(crew, 112)
        self.assertLessEqual(newtons, 200)

    def test_the_order_changes_with_the_limit_but_not_for_pure_riding(self):
        published, limited, climb = limit.table()
        self.assertGreater(published["walking"], published["partial"])
        self.assertLess(limited["walking"], limited["full"])
        self.assertGreater(climb["walking"], climb["full"])
        self.assertGreater(limited["walking"], limited["riding"])


if __name__ == "__main__":
    unittest.main()
