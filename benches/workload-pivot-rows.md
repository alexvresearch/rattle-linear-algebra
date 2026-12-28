# Reusing the LU buffer for pivot rows

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[LU factorization](../pivots/src/lib.rt) uses a buffer for six columns
while choosing pivots. Once it copies those columns back, it can use
the same space to bring together parts of the six pivot rows.

For each complete block of 36 columns, the solver now copies six
36-value slices into adjacent memory once. Each row below the panel
then reads the same 216 values. Shorter tails use the original rows
directly. The buffer stays at six values per row of the matrix.
Each cell still gets the same six multiplications and subtractions
in the same order.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/368b98a6c9252e89553ede4ece882c2d1a73ab42).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 19.511 (19.208–20.239) | 19.342 (19.093–20.517) | 16.739 (16.222–16.890) | -0.9% |
| Repeat | 19.523 (19.216–19.708) | 19.350 (19.039–19.460) | 16.361 (15.997–16.687) | -0.9% |
| Confirmation | 19.425 (19.301–19.848) | 19.290 (18.943–19.432) | 16.472 (15.545–16.773) | -0.7% |

The new build took less time in 16 of 21 paired rounds.

[Samples, checks and binary hashes](workload-pivot-rows.json) · [Driver](revisions.py)

Both revisions printed identical values for all 18,432 forecasts.
The maximum absolute difference from SciPy was below 7 × 10⁻¹².
SciPy had a lower median in all three runs at this size.

We also [timed the two steps separately](workload-pivot-rows-stages.json) for 21 rounds.
The median for factorization went from 17.560 to
17.428 ms. The new build spent less time factoring in
15 of 21 pairs. The median for the 24-column solve went from
1.871 to 1.901 ms. These timers change
the generated code, so use the table above for overall performance.

## Other matrix sizes

We varied the industry count and kept the same 24 right-hand sides.
Each row shows the median and range in milliseconds across seven rounds.
We ran the second sweep in reverse size order. The first run showed
higher medians at 384 and 512 rows, so we checked both sizes again
in a third run.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.477 (0.470–0.484) | 0.472 (0.469–0.487) | 0.426 (0.410–0.493) | -1.1% |
| 192 | Repeat | 0.472 (0.470–0.484) | 0.469 (0.422–0.472) | 0.427 (0.411–0.445) | -0.5% |
| 384 | First | 2.834 (2.808–3.080) | 2.892 (2.816–3.044) | 2.362 (2.223–2.729) | +2.0% |
| 384 | Repeat | 2.837 (2.804–2.928) | 2.836 (2.820–2.875) | 2.318 (2.242–2.350) | -0.0% |
| 384 | Confirmation | 2.837 (2.826–2.975) | 2.825 (2.783–2.893) | 2.339 (2.301–2.511) | -0.4% |
| 512 | First | 6.202 (6.186–6.577) | 6.231 (6.082–6.547) | 6.259 (5.948–6.638) | +0.5% |
| 512 | Repeat | 6.194 (6.154–6.384) | 6.242 (6.031–6.383) | 6.140 (5.930–6.427) | +0.8% |
| 512 | Confirmation | 6.182 (6.163–6.287) | 6.158 (6.133–6.286) | 6.115 (6.029–6.418) | -0.4% |
| 1,024 | First | 45.815 (44.431–46.237) | 44.377 (43.305–44.637) | 50.154 (49.242–53.018) | -3.1% |
| 1,024 | Repeat | 46.015 (44.712–48.785) | 44.184 (43.131–44.835) | 50.472 (49.562–55.672) | -4.0% |

The new build took less time in 46 of 70 pairs at these sizes.
The largest gain came at 1,024 rows, where it won all 14 pairs.
At 384 and 512 rows the runs disagree. Across all 21 rounds at each
size, the median changed from 2.836 to 2.835 ms at 384 rows and
from 6.193 to 6.202 ms at 512 rows. Neither shows a consistent gain.
At 1,024 rows Rattle finished ahead of SciPy on both runs.
[Samples for all four sizes](workload-pivot-rows-sizes.json)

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

For the size controls, replace 768 in the [forecast](workload.rt)
and change `N` in [the reference](workload.py) to match before rebuilding.
The [pivot tests](../pivots/tests/main.rt) compare the factor entries
bit for bit and check the pivot order against a column-by-column solver.
Sizes 113–115 and 119–121 cross the third full block after the first and
second panels. The tests also cover nonfinite values and singular pivots.
