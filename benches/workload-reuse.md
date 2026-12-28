# Solving wider batches with reusable LU factors

[Latest comparison · Solving 24 right-hand sides with reusable LU factors](workload-batches.md)

Both substitution passes in [the LU solver](../pivots/src/lib.rt)
update every right-hand side, starting at column zero. The two private
helpers now express that directly. They handle a 24-column row in
one pass. For other widths they use 36-column blocks, then one fixed
12-column block if it fits, then any remaining columns. A batch of
48 uses 36 + 12. A batch of 72 uses 36 + 36.

During factorization the pivot scan keeps the magnitude of the current
winner. A candidate no larger in magnitude than a finite winner must
be finite. The scan checks the initial value and any candidate that
fails this comparison. It still rejects NaN and either infinity, and
the first row wins a tie. The [proof](../pivots/proofs/Lib.antt)
relates this test to the original strict comparison.

## Production forecast

Each row reports the median and range of seven rounds of the
[same workload](workload.md). Time changes are relative to the
[previous revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/aa1ad73d12527af17723784a63e8257704cff35e).

| Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| --- | ---: | ---: | ---: | ---: |
| First | 18.434 (18.364–18.468) | 18.313 (18.200–18.451) | 15.385 (15.121–15.680) | -0.66% |
| Repeat | 18.405 (18.365–18.454) | 18.356 (18.310–18.423) | 15.394 (15.096–15.615) | -0.27% |
| Confirmation | 18.434 (18.390–18.792) | 18.353 (18.295–18.377) | 15.567 (15.253–15.724) | -0.44% |

The new build took less time in 20 of 21 paired rounds.

[Samples, checks and binary hashes](workload-reuse.json) · [Driver](revisions.py)

Both revisions printed identical values for all 18,432 forecasts.
The maximum absolute difference from SciPy was below 7 × 10⁻¹².
SciPy had the lower median in all three of these runs.

We also ran [42 rounds](workload-reuse-balanced.json)
with the same binaries. The longer check used each of the six execution
orders seven times. The new build won 36 of 42 pairs.
The medians were 18.422 ms before,
18.339 ms after and
15.537 ms for SciPy.

We [timed the two steps separately](workload-reuse-stages.json) for 21 rounds.
The median for factorization went from 16.616 to
16.483 ms. The new build spent less time factoring in
17 of 21 pairs. The median for the 24-column solve went from
1.829 to 1.852 ms. Adding timers can
change the generated code, so use the complete runs to judge the forecast.

## Reusing the factors

The [previous comparison](workload-pivot-strip.md#reusing-the-factors)
found a slowdown at 48 and 72 right-hand sides. We first rebuilt both
earlier commits and reproduced the increase in 12 of 12 pairs at each
width. On this host the medians rose 1.4% and
2.0%, respectively.

The next comparison ran all three revisions together. Each process
factored the same 768-row system once, warmed up with one solve and
timed 16 calls to `solve_matrix` with that factorization. We varied
only the number of demand columns. Each final result matched the other
two revisions exactly and passed the SciPy and residual checks.

Each time is the median in milliseconds per solve over 24 rounds.
We used each of the six execution orders four times. The last two
columns count rounds where the current build took less time than
the named revision.

| Right-hand sides | [85929ea](https://github.com/alexvresearch/rattle-linear-algebra/tree/85929eac368214263b3608eba44811edffcdc2d8) | [aa1ad73](https://github.com/alexvresearch/rattle-linear-algebra/tree/aa1ad73d12527af17723784a63e8257704cff35e) | Current | Change from aa1ad73 | Faster than aa1ad73 | Faster than 85929ea |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 1.632 | 1.621 | 1.281 | -20.96% | 24/24 | 24/24 |
| 24 | 1.846 | 1.835 | 1.857 | +1.17% | 1/24 | 4/24 |
| 36 | 2.814 | 2.778 | 2.693 | -3.07% | 24/24 | 24/24 |
| 48 | 4.210 | 4.259 | 3.672 | -13.80% | 24/24 | 24/24 |
| 72 | 5.518 | 5.637 | 5.443 | -3.46% | 24/24 | 22/24 |

The 48- and 72-column medians fell below both earlier revisions.
At 48 columns the solver took 13.8% less time than aa1ad73. At 72
it took 3.5% less time. The 12- and 36-column cases also improved.

Reusing the factors for 24 columns took slightly longer. An extra
42 rounds at this width confirmed the difference. The median was
1.834 ms for aa1ad73 and 1.857 ms for the current build, about 23 µs
more per solve. The current build took less time in 7 of those 42
pairs. This comparison excludes the cost of factorization.
[Samples, binary hashes and output checks](workload-reuse-solves.json)

## Other matrix sizes

We varied the industry count and kept the same 24 right-hand sides.
Each row shows the median and range in milliseconds across seven rounds.
The second sweep ran in reverse size order.

| Rows | Run | Before (ms) | After (ms) | SciPy (ms) | Time change |
| ---: | --- | ---: | ---: | ---: | ---: |
| 192 | First | 0.446 (0.438–0.460) | 0.439 (0.430–0.441) | 0.400 (0.380–0.455) | -1.69% |
| 192 | Repeat | 0.440 (0.432–0.464) | 0.437 (0.416–0.443) | 0.395 (0.374–0.424) | -0.79% |
| 384 | First | 2.710 (2.671–2.891) | 2.676 (2.648–2.791) | 2.224 (2.190–2.262) | -1.24% |
| 384 | Repeat | 2.682 (2.650–2.732) | 2.670 (2.615–2.698) | 2.215 (2.179–2.227) | -0.42% |
| 512 | First | 5.947 (5.863–6.070) | 5.862 (5.829–5.918) | 5.801 (5.668–5.986) | -1.42% |
| 512 | Repeat | 5.899 (5.828–5.962) | 5.881 (5.637–5.919) | 5.721 (5.634–6.001) | -0.31% |
| 1,024 | First | 42.255 (42.092–42.363) | 42.131 (41.879–42.339) | 48.823 (47.804–49.839) | -0.29% |
| 1,024 | Repeat | 42.074 (41.739–42.307) | 41.963 (41.749–42.463) | 48.543 (48.203–49.908) | -0.26% |

The new build took less time in 45 of 56 pairs at these sizes.
At 1,024 rows Rattle finished ahead of SciPy on both runs.
[Samples for all four sizes](workload-reuse-sizes.json)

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
and `after` to the paths of those checkouts at 85929ea, aa1ad73 and
this revision. Run these commands from a fourth checkout with its
original workload and the Python environment from [the setup instructions](workload.md#reproduce-the-comparison).

```sh
set -eu
width=48
work=$(mktemp -d)
python3 -B benches/reuse.py "$width" --source > "$work/solve.rt"
for dir in "$prior" "$before" "$after"; do
    cp "$work/solve.rt" "$dir/benches/workload.rt"
    (cd "$dir" && ./run build-workload > solve && chmod +x solve)
done
.work/bench/venv/bin/python -B benches/reuse.py "$width" \
    "$before/solve" "$after/solve" --prior "$prior/solve" --rounds 24
```

Repeat with `width` set to 12, 24, 36 and 72. For the two-build
comparison at 48 and 72, pass the prior and before executables as
the two positional paths and omit `--prior`. Use `--rounds 12`.
For the extra 24-column check, include all three builds and use
`--rounds 42`.

The [pivot tests](../pivots/tests/main.rt) compare factorization and
solutions with scalar loops. They cover 11–13, 23–25, 35–37, 47–49
and 71–73 right-hand sides, along with additional widths. They also
check ties and insert NaN and both infinities at each position of
a four-row pivot column.
