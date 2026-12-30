# Benchmarks

[Seven-term and four-term matrix updates on one CPU](dense-seven.md)

[Dense products and Cholesky on one CPU](dense.md)

[Row-tiled products and single-column updates](../examples/tiles/row_benchmark/README.md)

[Serial and tiled Cholesky with a Threads pool](../examples/tiles/benchmark/README.md)

[Peak memory for dense and blocked QR](qr-storage.md)

[Full rectangular SVD · tall, wide and rank-deficient matrices](rectangular.md)

[LU factorization and repeated solves](workload-panel-update.md)

[Previous comparison · Solving 24 right-hand sides with reusable LU factors](workload-batches.md)

[Previous comparison · Solving wider batches with reusable LU factors](workload-reuse.md)

[Previous comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Reusing the LU buffer for pivot rows](workload-pivot-rows.md)

[Previous comparison · Updating the trailing LU matrix](workload-columns.md)

[Previous comparison · Packing the active LU panel](workload-packed.md)

[Previous comparison · Handling short LU blocks in groups of 24 columns](workload-tail.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

[Previous comparison · Short row updates in dense LU](workload-clear.md)

[Previous comparison · Six-column LU panels](workload-tuning.md)

[Previous comparison · Dense LU updates](workload-followup.md)

[First change to pivoted LU](workload-optimization.md)

Run `./run bench shifts` for the [eigenvalue shift comparison](shifts.rt). [`shifts.py`](shifts.py) checks its output against NumPy.

See the [regional production forecast](workload.md) for a multi-response solve against SciPy.
[Compare two revisions with SciPy](forecast.md) on fresh and reused factors across five widths.

Times in milliseconds on one core. Lower is faster.

| Operation | Size | Rattle | NumPy | Rattle / NumPy |
| --- | --- | ---: | ---: | ---: |
| Multiply | 50 × 50 | 0.018 | 0.011 | 1.7 |
| | 200 × 200 | 1.168 | 0.586 | 2.0 |
| | 500 × 500 | 17.118 | 9.521 | 1.8 |
| Solve a square system | 50 × 50 | 0.019 | 0.016 | 1.2 |
| | 200 × 200 | 0.608 | 0.276 | 2.2 |
| | 500 × 500 | 7.413 | 3.728 | 2.0 |
| Inverse | 50 × 50 | 0.036 | 0.028 | 1.3 |
| | 200 × 200 | 1.704 | 0.933 | 1.8 |
| | 500 × 500 | 24.617 | 13.471 | 1.8 |
| Cholesky factor | 50 × 50 | 0.008 | 0.008 | 1.0 |
| | 200 × 200 | 0.269 | 0.154 | 1.7 |
| | 500 × 500 | 3.512 | 1.889 | 1.9 |
| Least squares | 200 × 10 | 0.031 | 0.128 | 0.24 |
| | 800 × 40 | 1.201 | 2.346 | 0.51 |
| | 2000 × 100 | 16.848 | 17.266 | 0.98 |
| Eigenvalues and eigenvectors | 50 × 50 | 0.220 | 0.364 | 0.60 |
| | 200 × 200 | 12.846 | 7.072 | 1.8 |
| | 500 × 500 | 194.538 | 56.646 | 3.4 |
| Singular values and vectors | 50 × 50 | 0.412 | 0.692 | 0.60 |
| | 200 × 200 | 29.131 | 14.113 | 2.1 |
| | 500 × 500 | 462.674 | 115.681 | 4.0 |
| Singular values of a tall table | 200 × 10 | 0.026 | 0.136 | 0.19 |
| | 800 × 40 | 1.208 | 2.704 | 0.45 |
| | 2000 × 100 | 17.424 | 21.586 | 0.81 |
| Least squares by singular values | 200 × 10 | 0.028 | 0.136 | 0.20 |
| | 800 × 40 | 1.248 | 2.257 | 0.55 |
| | 2000 × 100 | 17.282 | 17.535 | 0.99 |
| Pseudo-inverse | 50 × 50 | 0.422 | 0.715 | 0.59 |
| | 200 × 200 | 30.904 | 15.084 | 2.0 |
| | 500 × 500 | 480.748 | 126.310 | 3.8 |

The solve and the inverse include factoring the matrix. `numpy.linalg.lstsq`
finds singular values, so it also handles columns that depend on each other.
`least_squares` refuses those. `Svd::solve` takes them, and is the like-for-like
row.

Each number is the best run of three programs. A program repeats an operation
50 times at the smallest size, 5 times at the others and 3 times for
eigenvalues and singular values. Both programs use the same numbers. They ran in Linux x86-64
Docker under Rosetta on an Apple M4 Pro, with Python 3.12.16 and NumPy 2.3.5
on one OpenBLAS thread. Translation can affect each of them differently, so
expect other ratios on an x86-64 machine.

## Reproduce

```sh
./run bench speed
docker run --rm -i --platform linux/amd64 --cpus 1 -e OPENBLAS_NUM_THREADS=1 python:3.12-slim \
    sh -c 'pip install -q numpy==2.3.5 && python -' < benches/numpy_speed.py
```

Each line has the operation, the size and the time in microseconds. For least
squares and tall tables, size `n` means `4n` rows and `n / 5` columns.
