# Short row updates in dense LU

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

Each six-column panel has at most five columns left after its first
pivot. The [solver](../pivots/src/lib.rt) checks five possible positions
and updates only those still in the panel. This saves setting up a general
row reduction for each short interval. The update order stays the same.

The final check combines the finiteness flags of all cells. It can inspect
several cells at once. A nonfinite entry in this last check no longer ends
the scan early. Pivot checks still reject nonfinite and singular columns
as they occur.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). The reduction is relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/ba9eb3866c006eeadcbce47427ec755a11a64c2d).

| Run | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| First | 22.792 (22.692–22.999) | 22.506 (22.471–22.638) | 15.755 (15.452–15.852) | 1.3% |
| Repeat | 22.850 (22.733–23.814) | 22.530 (22.515–22.649) | 15.735 (15.414–15.887) | 1.4% |
| Confirmation | 22.794 (22.754–22.866) | 22.516 (22.490–22.961) | 15.659 (15.438–15.800) | 1.2% |

The new build took less time in 20 of 21 paired rounds.

[Samples, checks and binary hashes](workload-clear.json) · [Driver](revisions.py)

SciPy 1.18.1 remained faster. The two Rattle builds produced identical
output for all 18,432 values at 768 rows and 24 right-hand sides. The
maximum difference from SciPy stayed below 7 × 10⁻¹². Both relative
residuals were below 8 × 10⁻¹⁵.

## Other matrix sizes

| Rows | Before (ms) | After (ms) | SciPy (ms) | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 192 | 0.524 (0.517–0.539) | 0.512 (0.504–0.519) | 0.399 (0.383–0.417) | 2.3% |
| 384 | 3.341 (3.334–3.359) | 3.263 (3.253–3.299) | 2.222 (2.213–2.522) | 2.3% |
| 512 | 7.445 (7.346–7.625) | 7.448 (7.283–7.474) | 5.844 (5.596–5.937) | −0.04% |
| 1024 | 55.607 (55.272–56.092) | 55.773 (55.687–56.187) | 48.974 (48.421–49.573) | −0.3% |
| 1024 repeat | 55.824 (55.524–57.024) | 55.733 (55.293–55.827) | 49.192 (48.059–51.048) | 0.2% |
| 1024 confirmation | 55.724 (55.658–56.289) | 55.643 (55.445–55.827) | 49.073 (48.419–49.319) | 0.1% |

The 192- and 384-row medians fell by about 2%. At 512 rows the difference
was under 0.1%. At 1,024 rows the first run slightly favored the older
version, and two repeats slightly favored the new one. Their ranges
overlap. Neither larger size shows a clear advantage.

[All samples and residuals](workload-clear-sizes.json) · [How to change the size](workload-optimization.md#other-matrix-sizes)

The proofs bound the remaining columns and relate each row update to
the original operations. The [runtime tests](../pivots/tests/main.rt)
also check nonfinite entries across panel boundaries and the precedence
of an earlier singular pivot.

## Reproduction

Follow the [build and replay instructions](workload-optimization.md#how-to-repeat-the-run).
Use `git archive ba9eb3866c006eeadcbce47427ec755a11a64c2d` for the earlier version and
build the second binary from this checkout.

We ran translated x86-64 Linux containers on an Apple M4 Pro with eight
virtual CPUs on 27 December 2026. The driver rotates the three programs
in fresh processes, warms up each one and discards a preliminary round.
Each round checks the Rattle outputs for equality and validates them
against the same reference. Proof checks ran separately from the
`-O3 --unproved` builds used for timing. These measurements apply to
this workload and machine.
