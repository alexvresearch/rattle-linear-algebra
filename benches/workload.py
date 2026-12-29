"""Compare two years of monthly production plans with SciPy's dense LU."""

from time import perf_counter_ns

import numpy as np
import scipy
from scipy.linalg import lu_factor, lu_solve

N = 16 * 48
MONTHS = 24


def describe():
    return {
        "peer": "SciPy",
        "scipy": scipy.__version__,
        "numpy": np.__version__,
        "industries": N,
        "months": MONTHS,
        "solver": "float64 lu_factor + lu_solve, check_finite=True, no overwrite",
    }


def setup():
    pass


def inputs():
    i = np.arange(N)[:, None]
    j = np.arange(N)
    local = np.where(i // 48 == j // 48, 8, 1)
    weight = 1 + (37 * i + 19 * j + 7 * i * j) % 15
    a = np.eye(N) - local * weight / 32768
    t = np.arange(MONTHS)
    base = 100 + (83 * i) % 901
    peak = np.where((t + i) % 12 < 3, 24, 0)
    b = base * (256 + t + peak) / 256
    return a, b


def peer():
    a, b = inputs()

    def forecast():
        return lu_solve(lu_factor(a), b)

    forecast()
    start = perf_counter_ns()
    x = forecast()
    return perf_counter_ns() - start, (a, b, x)


def check(lines, expected):
    a, b, reference = expected
    if len(lines) != N * MONTHS:
        raise ValueError(f"expected {N * MONTHS} production values, got {len(lines)}")
    actual = np.array([float(line) for line in lines]).reshape(N, MONTHS)
    if not np.isfinite(actual).all() or not np.isfinite(reference).all():
        raise ValueError("non-finite production forecast")
    if not np.allclose(actual, reference, rtol=1e-11, atol=1e-10):
        raise ValueError("production forecast differs from SciPy")

    def residual(x):
        # Check the worst monthly balance relative to that month's peak demand.
        return float(np.max(np.max(np.abs(a @ x - b), axis=0) / np.max(b, axis=0)))

    errors = {"rattle_residual": residual(actual), "scipy_residual": residual(reference)}
    if not all(np.isfinite(e) and e <= 1e-11 for e in errors.values()):
        raise ValueError(f"monthly supply imbalance {errors}")
    return {"values": actual.size, "max_abs_error": float(np.max(np.abs(actual - reference))), **errors}
