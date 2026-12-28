# Six-column panels in dense LU

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

[Previous comparison · Short row updates in dense LU](workload-clear.md)

The previous solver cleared twelve columns at a time and applied four
updates per pass over a trailing row. The new solver clears six columns
and applies all six updates in one pass. Forward and backward substitution
also group up to six updates. Each cell still uses the same sequence of
multiplies and subtractions.

All three runs use the [same workload](workload.md). Each row gives the median
and range of seven rounds. The last column shows the change in the Rattle
median from the [previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/1e594681bcc3403b2f99b8396d303d40179c842b).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 24.390 (23.915–25.193) | 23.110 (22.579–23.711) | 16.198 (15.291–16.466) | 5.2% |
| Repeat | 24.315 (23.968–24.570) | 22.717 (22.629–23.273) | 15.853 (15.413–16.017) | 6.6% |
| Confirmation | 24.283 (24.092–24.946) | 23.018 (22.764–23.297) | 15.779 (15.655–16.244) | 5.2% |

The revised solver took less time in 21 of 21 paired rounds.
SciPy 1.18.1 remained faster. All 18,432 forecast values were identical
across Rattle builds and within 7 × 10⁻¹² of the SciPy results. The
relative residual was below 8 × 10⁻¹⁵ for both implementations.

[Samples, checks and binary hashes](workload-tuning.json) · [Driver](revisions.py)

## Other matrix sizes

An initial version kept twelve columns per panel. It helped at 768 rows
but raised the median at 1,024 rows from 59.72 to 61.07 ms. This prompted
the change to six columns. We ran the same [size checks](workload-optimization.md#other-matrix-sizes)
with 24 right-hand sides. Each row below uses seven rounds of the final
six-column solver and the previous four-update solver.

| Rows | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 192 | 0.574 (0.563–0.593) | 0.519 (0.516–0.539) | 0.406 (0.378–0.468) | 9.5% |
| 384 | 3.593 (3.534–3.740) | 3.374 (3.329–3.509) | 2.256 (2.200–2.356) | 6.1% |
| 512 | 7.899 (7.769–8.074) | 7.431 (7.305–7.658) | 5.941 (5.740–6.148) | 5.9% |
| 1024 | 59.975 (59.459–60.705) | 56.880 (56.488–57.227) | 49.817 (48.499–50.421) | 5.2% |

[All samples and residuals for the four sizes](workload-tuning-sizes.json)

The [factor and solve tests](../pivots/tests/main.rt) check results against
serial operations bit for bit. They also check singular and nonfinite
last pivots immediately after one, two and four full panels. The proofs
relate the grouped updates to ordered scalar operations.

## Reproduction

Follow the [build and replay instructions](workload-optimization.md#how-to-repeat-the-run)
in this checkout. Substitute `git archive 1e594681bcc3403b2f99b8396d303d40179c842b`
for the original archive command and build the second binary from this checkout.

On 27 December 2026 we ran translated x86-64 Linux containers on an Apple
M4 Pro with eight virtual CPUs. The driver rotates all three programs in
fresh processes, warms them up and excludes one preliminary round per run.
Each round checks both Rattle outputs for equality and checks the reference
result. The proofs ran separately from the `-O3 --unproved` timing builds.
These measurements describe this machine and workload.
