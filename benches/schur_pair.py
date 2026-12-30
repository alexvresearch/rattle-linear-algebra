"""Check ./run examples/schur_pair.rt output on stdin against SciPy sqrtm."""
import sys

import numpy as np
from scipy.linalg import sqrtm

CASES = [[-3, -8, 2, -3], [3, 8, -2, 3], [1, -5, 2, -1],
         [0, -1, 1, 0], [4, 10, 0, 9]]


def check(stream):
    for cells in CASES:
        a = np.array(cells, dtype=np.float64).reshape(2, 2)
        r = np.array(stream.readline().split(), dtype=np.float64).reshape(2, 2)
        expected = sqrtm(a)
        relative = np.linalg.norm(r - expected) / np.linalg.norm(expected)
        residual = np.linalg.norm(r @ r - a) / np.linalg.norm(a)
        if not (relative < 1e-12 and residual < 1e-12 and np.trace(r) > 0):
            raise ValueError((cells, relative, residual))
        print(cells, "relative root difference", relative, "relative square residual", residual)
    if stream.read().strip():
        raise ValueError("Unexpected trailing data")


if __name__ == "__main__":
    check(sys.stdin)
