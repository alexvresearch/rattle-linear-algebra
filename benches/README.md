# Benchmarks

Times in milliseconds on one core. Lower is faster.

| Operation | Size | Rattle | NumPy | Rattle / NumPy |
| --- | --- | ---: | ---: | ---: |
| Multiply | 50 × 50 | 0.028 | 0.011 | 2.5 |
| | 200 × 200 | 1.578 | 0.619 | 2.5 |
| | 500 × 500 | 24.581 | 9.284 | 2.6 |
| Solve a square system | 50 × 50 | 0.026 | 0.016 | 1.6 |
| | 200 × 200 | 0.948 | 0.285 | 3.3 |
| | 500 × 500 | 12.360 | 3.799 | 3.3 |
| Inverse | 50 × 50 | 0.048 | 0.028 | 1.7 |
| | 200 × 200 | 2.378 | 0.974 | 2.4 |
| | 500 × 500 | 35.851 | 13.678 | 2.6 |
| Cholesky factor | 50 × 50 | 0.010 | 0.009 | 1.1 |
| | 200 × 200 | 0.590 | 0.156 | 3.8 |
| | 500 × 500 | 10.042 | 1.830 | 5.5 |
| Least squares | 200 × 10 | 0.032 | 0.130 | 0.25 |
| | 800 × 40 | 1.197 | 2.357 | 0.51 |
| | 2000 × 100 | 16.507 | 17.302 | 0.95 |
| Eigenvalues and eigenvectors | 50 × 50 | 0.217 | 0.373 | 0.58 |
| | 200 × 200 | 12.708 | 7.446 | 1.7 |
| | 500 × 500 | 192.971 | 57.119 | 3.4 |
| Singular values and vectors | 50 × 50 | 0.423 | 0.711 | 0.59 |
| | 200 × 200 | 26.828 | 14.256 | 1.9 |
| | 500 × 500 | 416.647 | 117.827 | 3.5 |
| Singular values of a tall table | 200 × 10 | 0.032 | 0.147 | 0.22 |
| | 800 × 40 | 1.418 | 2.720 | 0.52 |
| | 2000 × 100 | 19.364 | 21.857 | 0.89 |
| Least squares by singular values | 200 × 10 | 0.033 | 0.140 | 0.24 |
| | 800 × 40 | 1.446 | 2.395 | 0.60 |
| | 2000 × 100 | 19.817 | 17.386 | 1.1 |
| Pseudo-inverse | 50 × 50 | 0.457 | 0.723 | 0.63 |
| | 200 × 200 | 28.243 | 14.908 | 1.9 |
| | 500 × 500 | 441.755 | 127.164 | 3.5 |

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
