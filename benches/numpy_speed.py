"""The same work as speed.rt, by NumPy."""
import time
import numpy as np


def filled(rows, cols, seed):
    state, cells = seed, []
    for _ in range(rows * cols):
        state = (state * 1103515245 + 12345) % 2147483648
        cells.append(state / 1073741824.0 - 1.0)
    return np.array(cells).reshape(rows, cols)


def report(name, size, repeats, work):
    best = float("inf")
    for _ in range(repeats):
        start = time.perf_counter_ns()
        work()
        best = min(best, (time.perf_counter_ns() - start) / 1000)
    print(name, size, best)


for size in (50, 200, 500):
    repeats = 50 if size < 100 else 5
    a, b, seven = filled(size, size, 1), filled(size, size, 2), filled(size, size, 7)
    p = seven @ seven.T + np.eye(size)
    target = filled(size, 1, 3)[:, 0]
    tall, answers = filled(size * 4, size // 5, 4), filled(size * 4, 1, 5)[:, 0]
    report("multiply", size, repeats, lambda: a @ b)
    report("solve", size, repeats, lambda: np.linalg.solve(a, target))
    report("inverse", size, repeats, lambda: np.linalg.inv(a))
    report("cholesky", size, repeats, lambda: np.linalg.cholesky(p))
    report("least_squares", size, repeats, lambda: np.linalg.lstsq(tall, answers, rcond=None))
    report("eigen", size, 3, lambda: np.linalg.eigh(p))
    report("singular", size, 3, lambda: np.linalg.svd(a, full_matrices=False))
    report("singular_tall", size, 3, lambda: np.linalg.svd(tall, full_matrices=False))
    report("any_columns", size, 3, lambda: np.linalg.lstsq(tall, answers, rcond=None))
    report("pseudo_inverse", size, 3, lambda: np.linalg.pinv(a))
