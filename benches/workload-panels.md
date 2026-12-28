# Updating dense LU rows in blocks of 32 columns

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

The [LU solver](../pivots/src/lib.rt) subtracts six scaled pivot rows
from each destination row. It now works through 32 adjacent columns
at a time. The compiler sees a fixed loop bound for the full blocks.
The last block uses the actual number of columns left. The six
multiplications and subtractions for each cell stay in the same order.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). The reduction is relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/a506aaf23bbc217eb8674b733a9c2478e6825284).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 22.960 (22.829–24.192) | 20.951 (20.675–21.238) | 16.283 (15.836–16.915) | 8.7% |
| Repeat | 23.027 (22.876–23.455) | 20.785 (20.595–23.744) | 16.243 (16.130–16.674) | 9.7% |

The new build took less time in 13 of 14 paired rounds.

[Samples, checks and binary hashes](workload-panels.json) · [Driver](revisions.py)

The system has 768 rows and 24 right-hand sides. The two Rattle builds
returned identical results for all 18,432 values. The largest absolute
difference from SciPy was below 7 × 10⁻¹². SciPy 1.18.1 finished sooner
in both batches.

## Other matrix sizes

The first sweep ran from 192 to 1,024 rows. The repeat reversed that
order. Both used 24 right-hand sides and the same seven-round driver.

| Rows | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 192 | 0.536 (0.530–0.551) | 0.537 (0.533–0.552) | 0.427 (0.413–0.455) | -0.1% |
| 192 repeat | 0.532 (0.526–0.552) | 0.533 (0.526–0.549) | 0.428 (0.415–0.448) | -0.2% |
| 384 | 3.340 (3.332–3.406) | 3.145 (3.134–3.208) | 2.330 (2.294–2.760) | 5.9% |
| 384 repeat | 3.337 (3.225–3.352) | 3.145 (3.142–3.229) | 2.317 (2.307–2.334) | 5.7% |
| 512 | 7.599 (7.512–7.897) | 7.040 (6.933–7.207) | 6.090 (6.008–6.355) | 7.4% |
| 512 repeat | 7.567 (7.486–7.756) | 6.954 (6.882–7.126) | 5.989 (5.877–6.051) | 8.1% |
| 1024 | 56.791 (55.648–57.273) | 49.958 (49.174–50.195) | 51.157 (49.080–52.931) | 12.0% |
| 1024 repeat | 57.873 (57.207–59.368) | 50.556 (50.097–51.533) | 51.134 (50.614–54.083) | 12.6% |

At 192 rows the ranges overlap. The change made little difference there.
The new build reduced median time in both runs at 384, 512 and 1,024
rows. At 1,024 rows its median was slightly below SciPy’s in both runs,
with overlapping ranges. The ordering depends on matrix size and host.

[Size samples and residuals](workload-panels-sizes.json) · [Changing the matrix size](workload-optimization.md#other-matrix-sizes)

The proof tracks the columns already updated and shows that the rest
of the row is untouched. The [tests](../pivots/tests/main.rt) compare
factor and solution bits against scalar calculations on both sides of
the 32 and 64 column boundaries. They also check ties after cancellation
and nonfinite results at panel boundaries.

## Reproduction

Follow the [build and replay instructions](workload-optimization.md#how-to-repeat-the-run).
Use `git archive a506aaf23bbc217eb8674b733a9c2478e6825284` for the earlier version and
build the second binary from this checkout.

We ran translated x86-64 Linux containers on an Apple M4 Pro with eight
virtual CPUs on 27 December 2026. The driver rotates the three programs
in fresh processes, warms up each one and discards a preliminary round.
Each round checks the Rattle outputs for equality and validates them
against the same reference. Proof checks ran separately from the
`-O3 --unproved` builds used for timing. These measurements apply to
this workload and machine.
