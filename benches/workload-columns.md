# Updating the trailing LU matrix

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[LU factorization](../pivots/src/lib.rt) applies six row updates at
a time. It now works through 36 columns at a time in each trailing row,
up from 32. A separate block of 24 still handles shorter stretches,
including a solve with 24 right-hand sides. Any remaining columns use
the same calculations with the actual end of the row.

At 768 rows this reduces the number of fixed-width blocks below the
active panel from 766,464 to 686,952. The compiler also keeps pivot
selection in a separate function. The order of operations on each
value is unchanged. The [six-column buffer](workload-packed.md)
uses the same amount of memory.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/d9636be012e906118ebfb1c7ab66d2478501a590).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 19.362 (19.133–19.534) | 19.196 (19.002–19.542) | 16.056 (15.463–16.349) | -0.9% |
| Repeat | 19.264 (19.093–20.039) | 18.992 (18.548–19.386) | 15.440 (15.037–15.785) | -1.4% |
| Confirmation | 19.232 (18.895–19.367) | 18.991 (18.657–19.229) | 15.932 (15.280–16.329) | -1.3% |

The new build took less time in 16 of 21 paired rounds.

[Samples, checks and binary hashes](workload-columns.json) · [Driver](revisions.py)

The timing ranges overlap. The two builds printed identical values for
all 18,432 forecasts. The maximum absolute difference from SciPy was
below 7 × 10⁻¹². SciPy finished sooner on this workload.

In a [separately timed build](workload-columns-stages.json), factorization took
17.334 ms before and 17.368 ms after.
The 24-column solve took 1.866 and 1.850 ms.
The factorization times differ by less than 0.04 ms. These measurements
do not establish a speedup in the factorization step alone.

## Other matrix sizes

We varied the industry count and retained the 24 right-hand sides.
Each row shows the median and range in milliseconds across seven
rounds. We repeated the sweep in reverse size order.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.465 (0.457–0.511) | 0.458 (0.450–0.478) | 0.410 (0.398–0.431) | -1.3% |
| 192 | Repeat | 0.461 (0.454–0.496) | 0.455 (0.442–0.462) | 0.395 (0.386–0.438) | -1.4% |
| 384 | First | 2.813 (2.804–2.995) | 2.800 (2.775–2.846) | 2.243 (2.194–2.275) | -0.5% |
| 384 | Repeat | 2.821 (2.783–2.958) | 2.765 (2.660–2.802) | 2.222 (2.073–2.338) | -2.0% |
| 512 | First | 6.166 (6.039–6.284) | 6.107 (6.054–6.138) | 5.896 (5.646–6.243) | -1.0% |
| 512 | Repeat | 6.222 (6.112–6.396) | 6.200 (6.058–6.492) | 5.962 (5.525–6.208) | -0.4% |
| 1,024 | First | 45.334 (44.742–45.784) | 45.200 (44.691–45.343) | 49.801 (49.233–52.587) | -0.3% |
| 1,024 | Repeat | 45.424 (44.644–46.046) | 44.994 (44.276–45.766) | 49.062 (48.154–50.669) | -0.9% |

The change varies with matrix size. Rattle remained faster than
SciPy at 1,024 rows on this machine. [Samples for all four sizes](workload-columns-sizes.json)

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
The [pivot tests](../pivots/tests/main.rt) cover both sides of the 24-
and 36-column boundaries, including remainders after a full block.
