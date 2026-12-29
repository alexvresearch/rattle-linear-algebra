"""Compare the output of benches/shifts.rt on standard input with NumPy.

./run bench shifts > shifts.txt && python benches/shifts.py < shifts.txt
"""
import collections
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

NAMES = ["random", "times 1e150", "times 1e-150", "small integers", "companion",
         "graded", "skew plus 2I", "near a cycle"]
state = 12345


def draw():
    global state
    state = (state * 6364136223846793005 + 1442695040888963407) % 2**64
    return ((state >> 33) % 2001) / 1000.0 - 1.0


def cell(kind, n, i, j, x):
    return [
        x, x * 1e150, x * 1e-150,
        float(np.copysign(np.floor(abs(3.0 * x) + 0.5), x)),
        x if i == 0 else float(i == j + 1),
        x * 10.0 ** (i - j),
        2.0 if i == j else 1.0 if j == i + 1 else -1.0 if i == j + 1 else 0.0,
        1.0 + x * 1e-9 if (i + 1) % n == j else 0.0,
    ][kind]


rows = (line.split() for line in sys.stdin if line.startswith(("single", "double", "schur")))
seen = collections.defaultdict(lambda: {"runs": 0, "stall": 0, "error": 0, "worst": 0.0})
for kind, name in enumerate(NAMES):
    for n in (3, 4, 5, 8, 13, 24, 40):
        for _ in range(12):
            a = np.array([[cell(kind, n, i, j, draw()) for j in range(n)] for i in range(n)])
            expected = np.linalg.eigvals(a)
            size = np.abs(a).sum(axis=1).max() or 1.0
            for method in ("single", "double", "schur"):
                row = next(rows)
                assert row[0] == method
                entry = seen[name, method]
                entry["runs"] += 1
                if row[1] in ("stall", "error"):
                    entry[row[1]] += 1
                    continue
                parts = np.array(row[1:], float)
                roots = parts[0::2] + 1j * parts[1::2]
                away = np.abs(roots[:, None] - expected[None, :]) / size
                entry["worst"] = max(entry["worst"], away[linear_sum_assignment(away)].max())
assert next(rows, None) is None
for (name, method), entry in seen.items():
    print(f"{name:15} {method} runs {entry['runs']} stalls {entry['stall']} "
          f"errors {entry['error']} worst {entry['worst']:.1e}")
