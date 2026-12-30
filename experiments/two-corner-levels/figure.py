# SPDX-License-Identifier: Apache-2.0
"""Draw img/result.svg from levels.csv. Run: python3 figure.py"""
from pathlib import Path

import numpy as np

import corners as c

INK, MUTED, GRID, BG, ONE, TWO = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb", "#257de0", "#f47230"
W, H, L, R = 760, 860, 70, 730


def text(x, y, s, size=14, fill=MUTED, anchor="start", weight="normal"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def line(x1, y1, x2, y2, stroke=GRID, width=1):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>'


def path(xs, ys, colour):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    return f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2" stroke-linejoin="round"/>'


def key(x, y, colour, label):
    return line(x, y - 5, x + 22, y - 5, colour, 3) + text(x + 30, y, label)


def main():
    t = c.load()
    n, m = c.TOP, c.HAND_LAST
    k = t["course"]
    corner = (t["ne_in"] - t["sw_in"])[:n]
    hand = (np.cumsum(t["goyon_course_cm"]) / 2.54 - t["ne_in"])[:m]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           'font-family="Helvetica, Arial, sans-serif" role="img">',
           "<title>Course level difference between two corners, and the drift of a hand-summed survey</title>",
           f'<rect width="{W}" height="{H}" fill="{BG}"/>',
           text(24, 34, "Most small errors were not carried upward", 20, INK, weight="bold"),
           key(24, 62, ONE, "Northeast minus southwest corner, one instrument survey (Petrie 1883)"),
           key(24, 84, TWO, "Control: courses added up by hand (Goyon 1978) minus Petrie, same corner")]

    top, bottom = 132, 440
    lo, hi = -20, 10
    X = lambda v: L + (R - L) * v / 205
    Y = lambda v: bottom - (bottom - top) * (v - lo) / (hi - lo)
    out.append(text(24, 116, "Level difference at each course, inches", 14, INK, weight="bold"))
    out.append(f'<rect x="{X(0):.1f}" y="{top}" width="{X(57.5) - X(0):.1f}" height="{bottom - top}" fill="#f0efec"/>')
    for v in range(lo, hi + 1, 5):
        out += [line(L, Y(v), R, Y(v), "#a9a79f" if v == 0 else GRID), text(L - 10, Y(v) + 5, f"{v:+d}" if v else "0", anchor="end")]
    for v in range(0, 201, 50):
        out.append(text(X(v), bottom + 22, v, anchor="middle"))
    out.append(text((L + R) / 2, bottom + 44, "Course, counted from the base", anchor="middle"))
    out.append(text(X(1.5), top + 18, "Seen before the protocol", 13))
    out += [path(X(k[:m]), Y(hand), TWO), path(X(k[:n]), Y(corner), ONE)]

    top, bottom = 560, 800
    q = np.arange(1, 41)
    move = lambda d: np.array([np.sqrt(np.mean((d[j:] - d[:-j]) ** 2)) for j in q])
    a, b = move(corner[c.FIRST - 1:]), move(hand)
    X = lambda v: L + (R - L) * v / 42
    Y = lambda v: bottom - (bottom - top) * v / 10
    out.append(text(24, 530, "Typical change in that difference after climbing some courses, inches", 14, INK, weight="bold"))
    for v in range(0, 11, 2):
        out += [line(L, Y(v), R, Y(v), "#a9a79f" if v == 0 else GRID), text(L - 10, Y(v) + 5, v, anchor="end")]
    for v in (1, 10, 20, 30, 40):
        out.append(text(X(v), bottom + 22, v, anchor="middle"))
    out.append(text((L + R) / 2, bottom + 44, "Courses climbed (blue: courses 58 to 201; orange: 1 to 128)", anchor="middle"))
    out += [path(X(q), Y(b), TWO), path(X(q), Y(a), ONE)]
    out.append(text(X(40), Y(b[-1]) + 24, f"{b[-1]:.1f}", 14, INK, "middle", "bold"))
    out.append(text(X(40), Y(a[-1]) - 12, f"{a[-1]:.1f}", 14, INK, "middle", "bold"))
    out.append(text(X(2.2), Y(a[0]) - 8, f"{a[0]:.1f}", 14, INK, "start", "bold"))
    out.append("</svg>")
    (Path(__file__).parent / "img").mkdir(exist_ok=True)
    (Path(__file__).parent / "img/result.svg").write_text("\n".join(out) + "\n")
    print("hand drift range", hand.min(), hand.max(), "corner", corner.min(), corner.max(), "moves", a[[0, -1]], b[[0, -1]])


if __name__ == "__main__":
    main()
