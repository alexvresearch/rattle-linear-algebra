# LU factorization and repeated solves

The [LU factorization](../pivots/src/lib.rt) updates 36 columns at
a time using six packed pivot rows. After each block it now advances
the packed slice by 216 values. The inner loop reads each row at a
fixed offset from the start of that slice. It previously recalculated
the position from the output column.

The [proof](../pivots/proofs/Lib.antt) tracks which part of the
original panel the slice represents and how many values remain.
Pivot selection, subtraction order, the 16-column tail and the
repeated solve routines are unchanged.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/4ce35406e16780b125412fbec2150ab310f5e2f0).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 18.686 (18.562–18.852) | 18.475 (18.447–18.680) | 16.113 (16.025–16.309) | -1.13% |
| Repeat | 18.673 (18.569–18.981) | 18.522 (18.365–19.016) | 16.218 (16.059–16.744) | -0.81% |
| Confirmation | 18.698 (18.591–19.294) | 18.467 (18.349–18.648) | 16.236 (15.996–16.487) | -1.23% |

The new build took less time in 17 of 21 paired rounds.

[Samples, checks and binary hashes](workload-panel-update.json) · [Driver](revisions.py)

Both revisions printed identical values for all 18,432 forecasts.
The maximum absolute difference from SciPy was below 7 × 10⁻¹².
SciPy had the lower median in all three of these runs.

We also ran [42 rounds](workload-panel-update-balanced.json)
with the same binaries. The longer check used each of the six execution
orders seven times. The new build won 42 of 42 pairs.
The medians were 18.657 ms before,
18.467 ms after and
16.188 ms for SciPy. The gap to SciPy narrowed from
2.468 to 2.279 ms. The new version still took 14.1% longer than SciPy
on this 768-row system.

We [timed the two steps separately](workload-panel-update-stages.json) for 21 rounds.
The median for factorization went from 16.812 to
16.634 ms. The new build spent less time factoring in
19 of 21 pairs. The median for the 24-column solve went from
1.857 to 1.861 ms. Adding timers can
change the generated code, so use the complete runs to judge the forecast.

## Reusing the factors

The [previous comparison](workload-batches.md#reusing-the-factors)
improved substitution across five widths, including 24, 48 and 72
right-hand sides. We rebuilt those two revisions and ran 12 pairs per width.
The median changes from 2da7b2a to 4ce3540 were -1.95% at 24,
-2.26% at 48 and -1.45% at 72.

The next comparison ran all three revisions together. Each process
factored the same 768-row system once, warmed up with one solve and
timed 16 calls to `solve_matrix` with that factorization. We varied
only the number of demand columns. Each final result matched the other
two revisions exactly and passed the SciPy and residual checks.

Each time is the median in milliseconds per solve over 24 rounds.
We used each of the six execution orders four times. The last two
columns count rounds where the current build took less time than
the named revision.

| Right-hand sides | [2da7b2a](https://github.com/alexvresearch/rattle-linear-algebra/tree/2da7b2a74a93efbc0667707c7bf1e6fc91fdf258) | [4ce3540](https://github.com/alexvresearch/rattle-linear-algebra/tree/4ce35406e16780b125412fbec2150ab310f5e2f0) | Current | Change from 4ce3540 | Faster than 4ce3540 | Faster than 2da7b2a |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 1.300 | 1.257 | 1.257 | -0.02% | 14/24 | 23/24 |
| 24 | 1.913 | 1.897 | 1.875 | -1.18% | 20/24 | 21/24 |
| 36 | 2.730 | 2.700 | 2.694 | -0.24% | 20/24 | 21/24 |
| 48 | 3.762 | 3.674 | 3.660 | -0.40% | 16/24 | 23/24 |
| 72 | 5.610 | 5.561 | 5.568 | +0.13% | 11/24 | 20/24 |

We repeated the 24-, 48- and 72-column tests with the same binaries over
42 rounds. Each order ran seven times. Times are again median
milliseconds per solve, excluding factorization.

| Right-hand sides | 2da7b2a | 4ce3540 | Current | Change from 4ce3540 | Faster than 4ce3540 | Faster than 2da7b2a |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 1.8841 | 1.8592 | 1.8345 | -1.33% | 38/42 | 41/42 |
| 48 | 3.7200 | 3.6189 | 3.6209 | +0.06% | 17/42 | 37/42 |
| 72 | 5.5262 | 5.4668 | 5.4624 | -0.08% | 21/42 | 37/42 |

The 24-column median stayed below both previous revisions. At 48
and 72 columns the differences from 4ce3540 changed sign between
runs. Both were under 0.1% in the longer comparison. Against 2da7b2a
the 48- and 72-column medians were 2.66% and 1.16% lower.

We compared the addresses, lengths and bytes of the compiled
`pivots::solved` function in the two benchmark executables at each
of the five widths. They matched at every width. The factorization
code differed. Treat the solve measurements as a regression check.

[Samples, binary hashes and output checks](workload-panel-update-solves.json)

## Other matrix sizes

We varied the industry count and kept the same 24 right-hand sides.
Each row shows the median and range in milliseconds across seven rounds.
The second sweep ran in reverse size order.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.464 (0.456–0.474) | 0.451 (0.450–0.519) | 0.429 (0.424–0.486) | -2.70% |
| 192 | Repeat | 0.455 (0.454–0.466) | 0.452 (0.450–0.462) | 0.429 (0.414–0.441) | -0.60% |
| 384 | First | 2.767 (2.729–2.966) | 2.755 (2.722–2.838) | 2.381 (2.313–2.545) | -0.43% |
| 384 | Repeat | 2.745 (2.719–2.802) | 2.717 (2.628–2.726) | 2.337 (2.283–2.420) | -1.02% |
| 512 | First | 6.036 (5.989–6.370) | 6.198 (5.933–10.567) | 6.523 (6.014–7.221) | +2.69% |
| 512 | Repeat | 6.006 (5.987–6.070) | 5.957 (5.927–6.003) | 6.243 (5.992–8.080) | -0.83% |
| 1,024 | First | 42.944 (41.613–43.794) | 42.571 (41.472–43.319) | 51.503 (50.986–52.557) | -0.87% |
| 1,024 | Repeat | 42.769 (41.656–43.174) | 42.652 (41.099–43.908) | 51.848 (48.854–55.519) | -0.27% |

The new build took less time in 40 of 56 pairs at these sizes.
At 1,024 rows Rattle finished ahead of SciPy on both runs.

The two 512-row runs disagreed about the change. In a further 42
balanced rounds at that size, the medians were
6.004 ms before,
5.946 ms after and
6.133 ms for SciPy.
The new build won 39 of those 42 pairs.

[Samples for all four sizes](workload-panel-update-sizes.json)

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

### Repeating the solve comparison

Use the [solve benchmark](reuse.py) in the current checkout to
generate a single source file. In three disposable checkouts, build
that file in place of `benches/workload.rt`. Set `prior`, `before`
and `after` to the paths of those checkouts at 2da7b2a, 4ce3540 and
this revision. Run these commands from a fourth checkout with its
original workload and the Python environment from [the setup instructions](workload.md#reproduce-the-comparison).

```sh
set -eu
width=24
work=$(mktemp -d)
python3 -B benches/reuse.py "$width" --source > "$work/solve.rt"
for dir in "$prior" "$before" "$after"; do
    cp "$work/solve.rt" "$dir/benches/workload.rt"
    (cd "$dir" && ./run build-workload > solve && chmod +x solve)
done
.work/bench/venv/bin/python -B benches/reuse.py "$width" \
    "$before/solve" "$after/solve" --prior "$prior/solve" --rounds 24
```

Repeat with `width` set to 12, 36, 48 and 72. For the two-build
comparison at 24, 48 and 72, pass the prior and before executables as
the two positional paths and omit `--prior`. Use `--rounds 12`.
For the confirmations at 24, 48 and 72, include all three builds and
use `--rounds 42`.

The [pivot tests](../pivots/tests/main.rt) compare factorization and
solutions with scalar loops. They cover 11–13, 23–25, 35–37, 47–49
and 71–73 right-hand sides, along with additional widths. They also
check ties and insert NaN and both infinities at each position of
a four-row pivot column.
The same factors also solve 24, 48, 72 and 24 columns in succession
on matrices that swap rows at every pivot except the last.
