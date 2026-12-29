"""Alternate the compiled dense.rt executable and single-thread NumPy/OpenBLAS."""

import hashlib
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter_ns

import numpy as np

PRODUCTS = [(128, 128, 128), (257, 257, 257), (512, 512, 512),
            (63, 511, 193), (769, 65, 127), (193, 66, 767)]
FACTORS = [129, 256, 513]
ROUNDS = 8


def inputs(m, n, seed):
    state = seed
    result = np.empty(m * n, dtype=np.float64)
    for i in range(result.size):
        state = (state * 1103515245 + 12345) % 2147483648
        result[i] = state % 15 - 7
    return result.reshape(m, n)


def fixtures():
    for m, k, n in PRODUCTS:
        a, b = inputs(m, k, 1), inputs(k, n, 2)
        reference = a.astype(np.int64) @ b.astype(np.int64)
        yield ("product", m, k, n), np.matmul, (a, b), reference
    for n in FACTORS:
        lower = np.tril(inputs(n, n, 3), -1)
        np.fill_diagonal(lower, 256)
        exact = lower.astype(np.int64)
        yield ("cholesky", n, n, n), np.linalg.cholesky, ((exact @ exact.T).astype(np.float64),), lower


def checksum(matrix):
    return int(np.sum(matrix.ravel() * (np.arange(matrix.size) % 127 + 1)))


def peer(cases):
    times = []
    for key, operation, args, expected in cases:
        operation(*args)
        operation(*args)
        start = perf_counter_ns()
        result = operation(*args)
        elapsed = perf_counter_ns() - start
        if elapsed <= 0 or not np.array_equal(result, expected):
            raise ValueError(f"Invalid OpenBLAS result for {key}")
        times.append(elapsed)
        del result
    return times


def rattle(binary, cases):
    lines = subprocess.check_output([binary], text=True, timeout=120).splitlines()
    times = []
    for line, (key, _, _, expected) in zip(lines, cases, strict=True):
        name, m, k, n, ns, total = line.split()
        if ((name, int(m), int(k), int(n)) != key or int(ns) <= 0
                or float(total) != checksum(expected)):
            raise ValueError(f"Invalid Rattle result for {key}: {line}")
        times.append(int(ns))
    return times


def environment(binary):
    affinity = sorted(os.sched_getaffinity(0))
    blas = np.__config__.CONFIG["Build Dependencies"]["blas"]
    if len(affinity) != 1 or "openblas" not in blas["name"].lower():
        raise ValueError("Expected one CPU and an OpenBLAS build of NumPy")
    if any(os.environ.get(key) != "1" for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")):
        raise ValueError("Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 before launch")
    if len(list(Path("/proc/self/task").iterdir())) != 1:
        raise ValueError("Expected a single Python process thread after BLAS initialization")
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        pools = None
    else:
        pools = [{key: p[key] for key in ("internal_api", "version", "num_threads")}
                 for p in threadpool_info()]
        if any(p["num_threads"] != 1 for p in pools):
            raise ValueError("Unexpected multithreaded runtime")
    compiler = next(line[6:] for line in Path("toolchain.sh").read_text().splitlines()
                    if line.startswith("image="))
    files = [binary, Path("dense.rt"), Path("dense.py"), Path("toolchain.sh")]
    return {"host": os.environ["HOST"], "platform": platform.platform(), "affinity": affinity,
            "python": platform.python_version(), "numpy": np.__version__,
            "blas": {key: blas[key] for key in ("name", "version")}, "thread_pools": pools,
            "compiler_image": compiler, "flags": "-O3",
            "sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}


def main(binary):
    cases = list(fixtures())
    peer(cases)
    info = environment(binary)
    samples = []
    for index in range(ROUNDS):
        order = ["rattle", "numpy"] if index % 2 == 0 else ["numpy", "rattle"]
        times = {}
        for side in order:
            times[side] = rattle(binary, cases) if side == "rattle" else peer(cases)
        samples.append({"order": order, "ns": times})
    results = []
    for i, (key, _, _, expected) in enumerate(cases):
        medians = {side: median(s["ns"][side][i] for s in samples) for side in ("rattle", "numpy")}
        results.append({"case": key, "checksum": checksum(expected), "median_ns": medians})
    print(json.dumps({"environment": info, "cases": results, "rounds": samples}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(strict=True))
