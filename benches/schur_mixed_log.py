"""Run ./run examples/schur_mixed_log.rt | python3 benches/schur_mixed_log.py."""
import sys

import numpy as np
from scipy.linalg import expm, logm, norm

CASES = [
    [[0, -1, -3], [1, 0, -1], [0, 0, 1]],
    [[-3, -8, 2], [2, -3, -1], [0, 0, 2]],
    [[2, 2, -1], [0, -3, -8], [0, 2, -3]],
    [[1, -5, 2], [2, -1, -1], [0, 0, 3]],
    [[0.25, 1, 0.5], [0, 0.5, 0.25], [0, -0.125, 0.5]],
    [[1, 0.125, 0], [0, 1, 0.125], [0, 0, 1]],
]


def check(stream):
    data = np.loadtxt(stream)
    if data.shape != (9 * len(CASES), 2) or not np.isfinite(data).all():
        raise ValueError("expected nine finite input/output pairs per matrix")
    for index, cells in enumerate(CASES):
        a, actual = data[9 * index:9 * index + 9].T.reshape(2, 3, 3)
        np.testing.assert_array_equal(a, cells)
        expected = logm(a)
        error = norm(actual - expected, "fro") / max(1, norm(expected, "fro"))
        residual = norm(expm(actual) - a, "fro") / norm(a, "fro")
        print(f"case {index + 1}  log difference {error:.3e}  exp residual {residual:.3e}")
        if not (error < 2e-12 and residual < 2e-12):
            raise ValueError("principal logarithm or exponential outside tolerance")

        # Solve the unscaled block equation independently in the input basis.
        if a[1, 0] != 0:
            b, s = a[:2, :2], a[2, 2]
            f, x = a[:2, 2], actual[:2, 2]
        elif a[2, 1] != 0:
            b, s = a[1:, 1:].T, a[0, 0]
            f, x = a[0, 1:], actual[0, 1:]
        else:
            continue
        rhs = (logm(b) - np.log(s) * np.eye(2)) @ f
        np.testing.assert_allclose(x, np.linalg.solve(b - s * np.eye(2), rhs),
                                   rtol=2e-12, atol=2e-12)


if __name__ == "__main__":
    check(sys.stdin)
