"""Check ./run examples/schur_mixed.rt output against SciPy and direct solves."""
import sys

import numpy as np
from scipy.linalg import sqrtm

CASES = [
    [[-3, -8, 12], [2, -3, -2], [0, 0, 9]],
    [[9, 7, -12], [0, -3, -8], [0, 2, -3]],
    [[2, -6, 8], [3, -1, -5], [0, 0, 4]],
    [[4, 4, 4], [0, 4, 8], [0, 0, 4]],
]


def check(stream):
    rows = np.loadtxt(stream)
    if rows.shape != (3 * len(CASES), 3) or not np.isfinite(rows).all():
        raise ValueError("expected three finite rows per matrix")
    for i, cells in enumerate(CASES):
        a = np.asarray(cells, dtype=np.float64)
        r = rows[3 * i:3 * i + 3]
        expected = sqrtm(a)
        relative = np.linalg.norm(r - expected) / np.linalg.norm(expected)
        residual = np.linalg.norm(r @ r - a) / np.linalg.norm(a)
        if not (relative < 1e-12 and residual < 1e-12):
            raise ValueError((cells, relative, residual))
        if i in (0, 2):
            shift = sqrtm(a[:2, :2]) + np.sqrt(a[2, 2]) * np.eye(2)
            np.testing.assert_allclose(r[:2, 2], np.linalg.solve(shift, a[:2, 2]), rtol=1e-12, atol=1e-12)
        elif i == 1:
            shift = sqrtm(a[1:, 1:]) + np.sqrt(a[0, 0]) * np.eye(2)
            np.testing.assert_allclose(r[0, 1:], np.linalg.solve(shift.T, a[0, 1:]), rtol=1e-12, atol=1e-12)
        print(cells, "relative root difference", relative, "relative square residual", residual)


if __name__ == "__main__":
    check(sys.stdin)
