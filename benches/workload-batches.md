# Solving 24 right-hand sides with reusable LU factors

[Latest comparison · LU factorization and repeated solves](workload-panel-update.md)

The [LU solver](../pivots/src/lib.rt) now passes a constant row width
to the substitution routine when solving 24 right-hand sides. The
compiler can specialize both the forward and backward loops after
a single width check. All other widths use the same routine with a
variable stride. In particular, the 36-column blocks and 12-column
remainder used for 48 and 72 columns are unchanged.

The [proof](../pivots/proofs/Lib.antt) covers the order of the
floating-point operations for each column. The two paths share that
contract and the same arithmetic.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/2da7b2a74a93efbc0667707c7bf1e6fc91fdf258).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 19.005 (18.745–21.331) | 18.893 (18.616–19.111) | 16.269 (15.993–16.791) | -0.59% |
| Repeat | 18.725 (18.257–19.240) | 18.599 (18.283–19.168) | 15.914 (15.562–19.244) | -0.67% |
| Confirmation | 18.735 (18.502–18.901) | 18.561 (18.336–18.748) | 15.858 (15.418–16.646) | -0.93% |

The new build took less time in 15 of 21 paired rounds.

[Samples, checks and binary hashes](workload-batches.json) · [Driver](revisions.py)

Both revisions printed identical values for all 18,432 forecasts.
The maximum absolute difference from SciPy was below 7 × 10⁻¹².
SciPy had the lower median in all three of these runs.

We also ran [42 rounds](workload-batches-balanced.json)
with the same binaries. The longer check used each of the six execution
orders seven times. The new build won 20 of 42 pairs.
The medians were 18.415 ms before,
18.460 ms after and
15.825 ms for SciPy. The longer run did not confirm a speedup
for the complete forecast. The factorization code is unchanged.

We [timed the two steps separately](workload-batches-stages.json) for 21 rounds.
The median for factorization went from 16.964 to
17.011 ms. The new build spent less time factoring in
9 of 21 pairs. The median for the 24-column solve went from
1.893 to 1.868 ms. Adding timers can
change the generated code, so use the complete runs to judge the forecast.

## Reusing the factors

The [previous comparison](workload-reuse.md#reusing-the-factors)
found faster solves at 48 and 72 right-hand sides and a slowdown
at 24. We rebuilt those two revisions and ran 12 pairs per width.
The median changes from aa1ad73 to 2da7b2a were +0.30% at 24,
-13.71% at 48 and -3.27% at 72.

The next comparison ran all three revisions together. Each process
factored the same 768-row system once, warmed up with one solve and
timed 16 calls to `solve_matrix` with that factorization. We varied
only the number of demand columns. Each final result matched the other
two revisions exactly and passed the SciPy and residual checks.

Each time is the median in milliseconds per solve over 24 rounds.
We used each of the six execution orders four times. The last two
columns count rounds where the current build took less time than
the named revision.

| Right-hand sides | [aa1ad73](https://github.com/alexvresearch/rattle-linear-algebra/tree/aa1ad73d12527af17723784a63e8257704cff35e) | [2da7b2a](https://github.com/alexvresearch/rattle-linear-algebra/tree/2da7b2a74a93efbc0667707c7bf1e6fc91fdf258) | Current | Change from 2da7b2a | Faster than 2da7b2a | Faster than aa1ad73 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 1.677 | 1.321 | 1.278 | -3.30% | 20/24 | 24/24 |
| 24 | 1.899 | 1.921 | 1.897 | -1.29% | 19/24 | 13/24 |
| 36 | 2.853 | 2.766 | 2.740 | -0.92% | 21/24 | 24/24 |
| 48 | 4.386 | 3.776 | 3.687 | -2.37% | 23/24 | 24/24 |
| 72 | 5.830 | 5.622 | 5.575 | -0.83% | 18/24 | 22/24 |

The 24-column solve recovered about 25 µs relative to 2da7b2a.
An additional 42 rounds gave medians of 1.894 ms for aa1ad73,
1.912 ms for 2da7b2a and 1.886 ms for this version. It beat 2da7b2a
in 35 of 42 pairs. The difference from aa1ad73 was small in both
runs. These comparisons exclude factorization time.

The 48- and 72-column medians fell another 2.37% and 0.83% from
2da7b2a, respectively. Both remained below aa1ad73.
[Samples, binary hashes and output checks](workload-batches-solves.json)

## Other matrix sizes

We varied the industry count and kept the same 24 right-hand sides.
Each row shows the median and range in milliseconds across seven rounds.
The second sweep ran in reverse size order.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.453 (0.449–0.469) | 0.455 (0.445–0.474) | 0.422 (0.411–0.431) | +0.36% |
| 192 | Repeat | 0.455 (0.445–0.502) | 0.448 (0.436–0.473) | 0.398 (0.377–0.405) | -1.55% |
| 384 | First | 2.740 (2.718–2.850) | 2.735 (2.700–2.766) | 2.310 (2.272–2.445) | -0.18% |
| 384 | Repeat | 2.689 (2.658–2.784) | 2.693 (2.647–2.889) | 2.238 (2.173–2.511) | +0.17% |
| 512 | First | 5.949 (5.889–6.005) | 5.928 (5.823–6.092) | 5.819 (5.705–5.945) | -0.35% |
| 512 | Repeat | 5.996 (5.894–6.108) | 5.957 (5.820–6.299) | 5.924 (5.765–6.436) | -0.65% |
| 1,024 | First | 42.404 (42.035–43.051) | 42.157 (41.714–42.988) | 49.846 (49.008–50.589) | -0.58% |
| 1,024 | Repeat | 42.244 (41.730–43.703) | 42.325 (42.122–43.453) | 49.557 (48.944–50.718) | +0.19% |

The new build took less time in 28 of 56 pairs at these sizes.
At 1,024 rows Rattle finished ahead of SciPy on both runs.
[Samples for all four sizes](workload-batches-sizes.json)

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
and `after` to the paths of those checkouts at aa1ad73, 2da7b2a and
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
For the extra 24-column check, include all three builds and use
`--rounds 42`.

The [pivot tests](../pivots/tests/main.rt) compare factorization and
solutions with scalar loops. They cover 11–13, 23–25, 35–37, 47–49
and 71–73 right-hand sides, along with additional widths. They also
check ties and insert NaN and both infinities at each position of
a four-row pivot column.
The same factors also solve 24, 48, 72 and 24 columns in succession
on matrices that swap rows at every pivot except the last.
