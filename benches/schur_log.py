"""Run ./run examples/schur_log.rt | python3 benches/schur_log.py."""
import sys

import numpy as np
from scipy.linalg import expm, logm, norm

cases = [
    [[0, -1], [1, 0]],
    [[3, 8], [-2, 3]],
    [[-3, -8], [2, -3]],
    [[1, -5], [2, -1]],
    [[1, 0.125], [0, 1]],
]
data = np.loadtxt(sys.stdin)
if data.shape != (4 * len(cases), 2) or not np.isfinite(data).all():
    raise ValueError("expected four finite input/output pairs per matrix")
for index, (a, actual) in enumerate(data.T.reshape(2, -1, 2, 2).transpose(1, 0, 2, 3)):
    np.testing.assert_array_equal(a, cases[index])
    expected = logm(a)
    error = norm(actual - expected, "fro") / max(1, norm(expected, "fro"))
    residual = norm(expm(actual) - a, "fro") / norm(a, "fro")
    print(f"case {index + 1}  log difference {error:.3e}  exp residual {residual:.3e}")
    if not (error < 2e-12 and residual < 2e-12):
        raise ValueError("principal logarithm or round trip outside tolerance")
