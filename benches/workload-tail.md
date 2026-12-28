# Handling short LU blocks in groups of 24 columns

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

The [factorization and solve](../pivots/src/lib.rt) subtract six
scaled rows at a time. After each run of 32-column blocks, a remainder
of 24 to 31 columns now starts with one fixed block of 24. Any shorter
tail still uses its actual length. This also covers a solve with
exactly 24 right-hand sides. Each cell sees the same operations in the
same order.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). The reduction is relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/20ac6793da4dee484e753e9934fe0216175a2020).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 20.386 (20.333–20.415) | 19.657 (19.439–20.416) | 15.703 (15.489–16.049) | 3.6% |
| Repeat | 20.392 (20.373–20.513) | 19.669 (19.554–20.396) | 15.692 (15.154–15.999) | 3.5% |

The new build took less time in 12 of 14 paired rounds.

[Samples, checks and binary hashes](workload-tail.json) · [Driver](revisions.py)

The matrix has 768 rows and the forecast covers 24 months. Both builds
returned identical results for all 18,432 values. The largest absolute
difference from SciPy was below 7 × 10⁻¹². SciPy finished sooner on
this case in both comparisons.

## Other matrix sizes

Each row below uses the same seven-round comparison and 24 right-hand
sides. Only the system size changes.

| Rows | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 192 | 0.519 (0.511–0.527) | 0.482 (0.473–0.490) | 0.419 (0.400–0.474) | 7.1% |
| 384 | 3.088 (3.044–3.214) | 2.906 (2.884–3.014) | 2.273 (2.172–2.304) | 5.9% |
| 512 | 7.000 (6.847–8.322) | 6.694 (6.428–6.743) | 5.892 (5.510–6.014) | 4.4% |
| 1024 | 49.933 (49.811–50.808) | 48.425 (47.711–50.624) | 48.995 (47.863–50.011) | 3.0% |

The new median was lower at all four sizes. At 1,024 rows it was close
to SciPy, with overlapping ranges. The other three sizes favor SciPy.

[Size samples and residuals](workload-tail-sizes.json) · [Changing the matrix size](workload-optimization.md#other-matrix-sizes)

The [tests](../pivots/tests/main.rt) compare the factor and solution
bits with scalar calculations immediately below, at and above the
24 and 56 column boundaries. All eight proof targets passed, including
the existing contracts for the updated and untouched columns.

## Reproduction

Build `./run build-workload` in each checkout using the
[workload instructions](workload.md). From this checkout run
`python3 benches/revisions.py /path/to/before /path/to/after` with
the two executables and the same Python dependencies.

On 27 December 2026 we used translated x86-64 Linux containers on an
Apple M4 Pro with eight virtual CPUs. The driver discards a warmup
round, rotates program order and starts each round in a fresh process.
It checks that the two builds print identical results and compares
them against the reference. We ran the proofs separately from the
`-O3 --unproved` timing builds. Results apply to this workload and host.
