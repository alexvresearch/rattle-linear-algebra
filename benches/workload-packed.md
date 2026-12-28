# Packing the active LU panel

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[LU factorization](../pivots/src/lib.rt) now copies the active columns
into a temporary buffer, one column at a time in memory. Pivot selection
reads adjacent values. A row exchange updates both the matrix and the
buffer. The completed panel is copied back before updating the remaining
columns. The same buffer serves each panel, including a short final one.

The buffer holds six binary64 columns, or 48 bytes per matrix row.
That adds 36 KiB at 768 rows and 48 KiB at 1,024 rows. The buffer is
released when factorization finishes. The public factor stores no extra data.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). The reduction is relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/296c1e753f31f403fcdafdf1a852eca46a8e1d60).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 19.926 (19.788–20.137) | 19.450 (19.234–19.770) | 16.035 (15.894–16.268) | 2.4% |
| Repeat | 19.873 (19.610–20.486) | 19.292 (19.113–19.751) | 15.888 (15.737–16.445) | 2.9% |

The new build took less time in 14 of 14 paired rounds.

[Samples, checks and binary hashes](workload-packed.json) · [Driver](revisions.py)

At 768 rows the two builds printed identical values for all 18,432
forecasts. The largest absolute difference from SciPy was below 7 × 10⁻¹².
SciPy finished sooner in both comparisons.

Separate [instrumented runs](workload-packed-stages.json) isolate where time changed.
The median for factorization fell from 17.841 to 17.377 ms.
Solving for 24 right-hand sides took 1.880 and 1.874 ms.
These timers can affect the compiled program, so the full workload above
is the measure of the change.

## Other matrix sizes

Each row uses 24 right-hand sides and the same seven-round comparison.
Only the number of rows and columns in the square matrix changes.

| Rows | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 192 | 0.473 (0.434–0.517) | 0.460 (0.453–0.498) | 0.406 (0.401–0.437) | 2.6% |
| 384 | 2.948 (2.915–2.971) | 2.851 (2.797–2.939) | 2.261 (2.233–2.375) | 3.3% |
| 512 | 6.462 (6.429–6.746) | 6.168 (5.983–6.364) | 5.965 (5.821–6.407) | 4.5% |
| 1024 | 48.167 (47.808–48.920) | 45.568 (44.779–45.826) | 49.462 (48.936–50.117) | 5.4% |

The median fell at all four sizes. At 192 rows the timing ranges overlap.
SciPy had the lower median through 768 rows. Rattle had the lower median
at 1,024 rows on this host. The ordering can depend on the hardware and
the numerical libraries.

[Size samples and residuals](workload-packed-sizes.json) · [Changing the matrix size](workload-optimization.md#other-matrix-sizes)

## Row exchanges

The [pivot tests](../pivots/tests/main.rt) force repeated swaps with the
last row. They compare each factor bit for bit with scalar elimination and
check the complete permutation for final panels of one to six columns.
The [proof](../pivots/proofs/Lib.antt) relates the packed values to the
original elimination order, including singular and nonfinite inputs.

## Reproduction

Build `./run build-workload` in each checkout using the
[workload instructions](workload.md). From this checkout run
`python3 benches/revisions.py /path/to/before /path/to/after` with
the two executables and the same Python dependencies.

On 28 December 2026 we used translated x86-64 Linux containers on an
Apple M4 Pro with eight virtual CPUs. The driver discards a warmup
round, rotates program order and starts each round in a fresh process.
It checks that the two builds print identical results and compares
them against the reference. We ran the proofs separately from the
`-O3 --unproved` timing builds. Results apply to this workload and host.
