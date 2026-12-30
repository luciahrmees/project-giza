# SPDX-License-Identifier: Apache-2.0
"""Repeat the registered experiments and compare their headline numbers.

    python3 audit.py            the cheap ones, about half a minute
    python3 audit.py --all      also the slow ones, several minutes
    python3 audit.py T-006      chosen rows
    python3 audit.py --mutate   change one input per row; every row must fail
    python3 audit.py --all --csv results.csv   also write every comparison

Everything runs in a temporary copy, so the checkout is never changed. Needs
Python 3.12, Node 22 and `cd twin && npm ci --ignore-scripts`. Two slow rows
also need numpy and scipy, and are skipped without them.
"""
import argparse
import csv
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from checks import EXPERIMENTS, NOT_COVERED  # noqa: E402

MARK = re.compile(r"\[\[([^\[\]]+)\]\]")
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4}


class Output:
    """What an experiment printed or wrote."""

    def __init__(self, text, root):
        self.text, self.root = text, Path(root)

    @property
    def json(self):
        return json.loads(self.text[self.text.rindex("\n{\n") if "\n{\n" in self.text
                                    else self.text.index("{"):])

    def find(self, pattern):
        got = re.search(pattern, self.text)
        if not got:
            raise LookupError(f"not in the output: {pattern}")
        return [number(v) for v in got.groups()]

    def findall(self, pattern):
        return [number(v) for v in re.findall(pattern, self.text)]

    def cell(self, path, column, **where):
        with open(self.root / path, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f)
                    if all(r[k] == str(v) for k, v in where.items())]
        if len(rows) != 1:
            raise LookupError(f"{len(rows)} rows in {path} for {where}")
        return number(rows[0][column])


def number(text):
    text = str(text).replace(",", "").replace("−", "-").strip()
    return float(WORDS.get(text, text))


def tolerance(text):
    """Half a unit in the last printed digit, plus room for float noise."""
    decimals = len(text.partition(".")[2]) if "." in text else 0
    return .5 * 10 ** -decimals * (1 + 1e-6)


def compare(root, item, output):
    """List of (published text, measured value, agrees) for one quote."""
    path, quote, where = item[:3]
    plain = MARK.sub(r"\1", quote)
    if plain not in (Path(root) / path).read_text(encoding="utf-8"):
        raise LookupError(f"the text no longer says: {plain}")
    published = MARK.findall(quote)
    got = where(output) if callable(where) else output.find(where)
    if len(got) != len(published):
        raise LookupError(f"{len(got)} values for {len(published)} in: {plain}")
    return [(p, v, abs(v - number(p)) <= tolerance(p)) for p, v in zip(published, got)]


def copy_repository(target):
    names = subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard"],
                           cwd=ROOT, capture_output=True, check=True).stdout
    for name in filter(None, names.decode().split("\0")):
        if (ROOT / name).is_file():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target / name)
    modules = ROOT / "twin/node_modules"
    if modules.is_dir():
        (target / "twin/node_modules").symlink_to(modules)


def execute(root, commands):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", NO_COLOR="1",
               PATH=f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}")
    text = ""
    for command in commands:
        p = subprocess.run(command, shell=True, cwd=root, env=env, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        text += "\n" + p.stdout
        if p.returncode:
            raise RuntimeError(f"exit {p.returncode}: {command}\n" + p.stdout[-600:])
    return Output(text, root)


def check(root, row, record=None):
    """(numbers compared, problems, notes). Never raises."""
    count, problems, notes = 0, [], []
    try:
        output = execute(root, row["run"])
    except RuntimeError as error:
        return 0, [str(error)], []
    for item in row["numbers"] + row.get("known", []):
        known = item[3] if len(item) > 3 else None
        try:
            for published, value, agrees in compare(root, item, output):
                count += 1
                if record is not None:
                    record.append([row["id"], item[0], published, f"{value:.7g}",
                                   "match" if agrees else "differs", known or ""])
                if known and agrees:
                    problems.append(f"{published} now agrees; remove it from the known differences")
                elif known:
                    notes.append(f"text {published}, output {value:.6g} ({known})")
                elif not agrees:
                    problems.append(f"text {published}, output {value:.6g}")
        except (LookupError, ValueError) as error:
            problems.append(str(error))
    return count, problems, notes


def missing(row):
    return [m for m in row.get("needs", []) if importlib.util.find_spec(m) is None]


def uncovered(registry):
    """Registry headings that no row claims."""
    heads = re.findall(r"^##? (.+)$", registry, re.M)
    return [h for h in heads if not any(
        k in h for k in [r["heading"] for r in EXPERIMENTS] + list(NOT_COVERED))]


def mutate(root, row):
    """Apply each mutation alone. Returns those the check did not notice.

    The row must pass first: a row that already fails would seem to catch anything.
    """
    before = check(root, row)[1]
    if before:
        return [f"fails before any change: {line}" for line in before]
    missed = []
    for path, old, new in row["mutations"]:
        # A copy for each change: scripts write files that other rows read.
        with tempfile.TemporaryDirectory(prefix="giza-mutation-") as folder:
            copy = Path(folder, "copy")
            shutil.copytree(root, copy, symlinks=True)
            text = (copy / path).read_text(encoding="utf-8")
            if old not in text:
                missed.append(f"{path}: {old} not found")
                continue
            (copy / path).write_text(text.replace(old, new, 1), encoding="utf-8")
            if not check(copy, row)[1]:
                missed.append(f"{path}: {old} -> {new}")
    return missed


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("names", nargs="*", help="rows to run")
    a.add_argument("--all", action="store_true", help="include the slow rows")
    a.add_argument("--csv", type=Path, help="write every comparison to this file")
    a.add_argument("--mutate", action="store_true", help="test the checker itself")
    a = a.parse_args(argv)
    rows = [r for r in EXPERIMENTS if
            (r["id"] in a.names if a.names else a.all or not r.get("slow"))]
    if not rows:
        sys.exit("No such row. Choose from: " + ", ".join(r["id"] for r in EXPERIMENTS))
    failed = total = 0
    record = []
    with tempfile.TemporaryDirectory(prefix="giza-audit-") as folder:
        root = Path(folder)
        copy_repository(root)
        for row in rows:
            start, lack = time.time(), missing(row)
            if lack:
                print(f"skip  {row['id']}: needs {', '.join(lack)}")
                continue
            if a.mutate:
                if not row["mutations"]:
                    print(f"none  {row['id']}: no mutation defined")
                    continue
                problems, notes, count = mutate(root, row), [], len(row["mutations"])
                word = "mutations caught" if not problems else "mutations, NOT caught"
            else:
                count, problems, notes = check(root, row, record)
                word = "numbers"
            total, failed = total + count, failed + bool(problems)
            print(f"{'FAIL' if problems else 'ok  '}  {row['id']}: {count} {word}, "
                  f"{time.time() - start:.1f} s", flush=True)
            for line in problems:
                print("        " + line)
            for line in notes:
                print("        known difference: " + line)
    for head in uncovered((ROOT / "experiments/registry.md").read_text(encoding="utf-8")):
        print(f"note  no check for registry entry: {head[:70]}")
    print(f"{len(rows)} rows, {total} {'mutations' if a.mutate else 'numbers'}, {failed} rows failed")
    if a.csv:
        with a.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["row", "text", "published", "output", "verdict", "cause"])
            w.writerows(record)
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
