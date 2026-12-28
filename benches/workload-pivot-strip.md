# Packing a final strip of pivot rows for LU factorization

[Latest comparison · Solving 24 right-hand sides with reusable LU factors](workload-batches.md)

[LU factorization](../pivots/src/lib.rt) updates each row in blocks of
36 columns. When 16 to 35 columns remain after the last full block,
the solver now copies 16 of those columns from all six pivot rows
into the existing panel buffer. Each row below the pivots can read
those 96 entries together. Any remaining columns still use the original
pivot rows. The arithmetic order for each cell stays the same.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/85929eac368214263b3608eba44811edffcdc2d8).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 19.267 (19.061–21.619) | 18.949 (18.732–21.994) | 16.423 (15.766–16.592) | -1.6% |
| Repeat | 19.222 (19.069–19.639) | 18.944 (18.683–19.118) | 16.372 (15.636–16.587) | -1.4% |
| Confirmation | 19.153 (19.055–19.524) | 19.028 (18.853–21.444) | 16.532 (16.287–18.994) | -0.7% |

The new build took less time in 16 of 21 paired rounds.

[Samples, checks and binary hashes](workload-pivot-strip.json) · [Driver](revisions.py)

Both revisions printed identical values for all 18,432 forecasts.
The maximum absolute difference from SciPy was below 7 × 10⁻¹².
SciPy had a lower median in all three runs at this size.

All three forecast medians decreased. We also ran [42 rounds](workload-pivot-strip-balanced.json)
with the same binaries. This longer check uses each possible order of
the three programs seven times. The new build won 37 of 42 pairs.
The medians were 19.218 ms before,
18.942 ms after and
16.440 ms for SciPy.

We [timed the two steps separately](workload-pivot-strip-stages.json) for 21 rounds.
The median for factorization went from 17.359 to
17.097 ms. The new build spent less time factoring in
19 of 21 pairs. The median for the 24-column solve went from
1.897 to 1.862 ms. Adding timers can
change the generated code, so use the complete runs to judge the forecast.

## Reusing the factors

When a solve fits one complete 36-column block, the solver can now
apply that block directly. Other widths keep the existing loops.
We also [measured repeated solves](workload-pivot-strip-reuse.json) on the same
768-row matrix, setting the number of monthly demand vectors to the
width shown. Each program factored the matrix once, warmed up with
one solve, then timed 16 calls to `solve_matrix` using those factors.
The last result had to match the previous build and agree with SciPy.

Each row shows the median and range of the average time per solve.
The last column counts pairs in which the new build took less time.

| Right-hand sides | Before (ms) | After (ms) | Faster pairs |
| ---: | ---: | ---: | ---: |
| 12 | 1.671 (1.659–1.735) | 1.667 (1.655–1.840) | 4 of 7 |
| 24 | 1.893 (1.874–2.024) | 1.882 (1.856–2.042) | 29 of 42 |
| 36 | 2.874 (2.865–2.884) | 2.846 (2.827–2.854) | 7 of 7 |
| 48 | 4.303 (4.288–4.311) | 4.362 (4.345–4.383) | 0 of 7 |
| 72 | 5.670 (5.654–5.698) | 5.795 (5.782–5.847) | 0 of 7 |

The wider solves took longer in the first comparison. We repeated
both in reverse order with 21 pairs per width.

| Right-hand sides | Before (ms) | After (ms) | Faster pairs |
| ---: | ---: | ---: | ---: |
| 48 | 4.301 (4.280–4.374) | 4.361 (4.329–4.719) | 1 of 21 |
| 72 | 5.677 (5.638–5.749) | 5.800 (5.741–5.825) | 0 of 21 |

The repeat confirmed a cost when reusing factors for wider matrices.
Median solve time rose 1.4% at 48 columns and 2.2% at 72. The original
24-column case took 1.893 ms before and 1.882 ms after. These timings
exclude factorization. Callers who reuse one set of factors across many
wide batches may see the slowdown even when the full forecast is faster.

## Other matrix sizes

We varied the industry count and kept the same 24 right-hand sides.
Each row shows the median and range in milliseconds across seven rounds.
The second sweep ran in reverse size order.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.472 (0.445–0.561) | 0.468 (0.456–0.486) | 0.425 (0.418–0.436) | -0.7% |
| 192 | Repeat | 0.469 (0.465–0.480) | 0.463 (0.461–0.467) | 0.424 (0.416–0.441) | -1.1% |
| 384 | First | 2.825 (2.807–3.105) | 2.789 (2.680–2.951) | 2.360 (2.272–2.444) | -1.3% |
| 384 | Repeat | 2.824 (2.726–2.896) | 2.783 (2.767–3.221) | 2.327 (2.314–2.433) | -1.4% |
| 512 | First | 6.296 (6.123–6.404) | 6.057 (5.960–6.468) | 6.258 (6.030–9.187) | -3.8% |
| 512 | Repeat | 6.165 (6.137–6.401) | 6.093 (6.020–6.528) | 6.160 (5.684–6.530) | -1.2% |
| 1,024 | First | 43.905 (42.917–45.146) | 42.648 (41.871–44.004) | 49.836 (48.860–51.682) | -2.9% |
| 1,024 | Repeat | 43.917 (43.046–44.453) | 42.281 (41.976–43.881) | 50.331 (49.222–51.135) | -3.7% |

The new build took less time in 44 of 56 pairs at these sizes.
At 1,024 rows Rattle finished ahead of SciPy on both runs.
[Samples for all four sizes](workload-pivot-strip-sizes.json)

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

For the longer check, change the round count in `revisions.py` from 7 to 42.
For the size controls, replace 768 in the [forecast](workload.rt)
and change `N` in [the reference](workload.py) to match before rebuilding.
The [pivot tests](../pivots/tests/main.rt) compare the factor entries
bit for bit and check the pivot order against a column-by-column solver.
Sizes 21–23, 57–59 and 93–95 straddle the sixteen-column boundary after
zero, one and two packed blocks. The tests also cover nonfinite values
and singular pivots.
