# Comparing two revisions on the regional forecast

[forecast.py](forecast.py) runs the [regional production model](workload.md)
with 768 rows and 12, 24, 36, 48 and 72 demand columns. Use it for changes
that preserve the order of floating-point operations. The older
[seven-pair comparison](measure.py), [revision comparison](revisions.py)
and [solve driver](reuse.py) keep their original protocols.

## Build and check

Choose two trusted commits with the same compiler and release build function.
The build command archives each commit into a temporary directory, generates
the same ten programs for each tree and calls its `./run build-workload`.
It requires a new output directory for each build. As with `./run`, use
the pinned image or set `RATTLE_SOURCE` to a bootstrapped source tree.
Keep timing builds (`--unproved -O3`) separate from proof checks.

On Linux x86-64 with the repository build prerequisites, Python 3.12,
NumPy 2.5.5 and SciPy 1.18.1, run these commands from the repository root.
Set `BASE` and `CANDIDATE` to the two commits, `CPU_MODEL` to the physical
host description and `TRANSLATION` to the translation layer or `native`.

```sh
set -eu
python3 -B benches/test_forecast.py
python3 -B benches/forecast.py build "$BASE" .work/before
python3 -B benches/forecast.py build "$CANDIDATE" .work/after
python3 -B benches/forecast.py run .work/before .work/after \
    --host "$CPU_MODEL" --translation "$TRANSLATION" --smoke > .work/smoke.json
uptime
nproc
python3 -B benches/forecast.py run .work/before .work/after \
    --host "$CPU_MODEL" --translation "$TRANSLATION" > .work/comparison.json
```

For a single-build smoke check, pass the same directory twice. Smoke checks
exercise all widths and both modes once and give no performance verdict.
Use `python3 -B benches/forecast.py source reuse 36` to inspect a generated
program. The driver checks source and binary hashes before and after the run.
Keep the manifests with the executables. Use one CPU and an otherwise idle
machine. Thread limits are set before importing SciPy. Install threadpoolctl
to check loaded pools too. A null `thread_pools` records that only the
environment settings and build configuration were available.

## Reference check

The smoke run compared [4ce3540](https://github.com/alexvresearch/rattle-linear-algebra/tree/4ce35406e16780b125412fbec2150ab310f5e2f0)
and [76855ed](https://github.com/alexvresearch/rattle-linear-algebra/tree/76855ed7baf02e1182f51e366c855270e6f026d5)
against SciPy 1.18.1 with NumPy 2.5.5. It used one Linux amd64 CPU under
Rosetta on an Apple M4 Pro, with both OpenBLAS pools set to one thread.
All ten cases passed. The two Rattle builds printed identical results.
Across the 294,912 reported values the largest absolute difference from
SciPy was 8.19 × 10⁻¹². The worst monthly relative imbalance was
7.60 × 10⁻¹⁵ or less on both implementations. The repeated timing
protocol below is required to evaluate a performance change.

## Timing and correctness

Both sides build the same row-major inputs before timing and keep finite
checks and allocation costs in the solver. Each sample starts a new Rattle
process per binary. SciPy recreates its inputs and factors in the driver.

- **Fresh** warms up with a full forecast and times another full
  factorization and multi-column solve.
- **Reuse** factors once, warms up with one solve and times 16 solves on
  that factor with the same demand matrix. Both implementations retain all
  16 outputs through the timer. Raw times and summaries are nanoseconds
  per batch. Divide reuse times by 16 for time per solve. Older runs
  discarded intermediate matrices and printed time per solve.

After the timer each result must equal the warm result. Rattle compares
every bit and SciPy checks array equality. Rattle prints one representative
matrix. Its values must be identical across revisions, modes and rounds.
[workload.py](workload.py) checks the count, finiteness, agreement with
SciPy (relative tolerance 1e-11, absolute tolerance 1e-10) and a maximum
monthly relative imbalance of 1e-11 on both answers. Any failed process,
incorrect result or invalid timing aborts the run without a valid report.

## Reading the screen

Each of two passes starts each case with a discarded round and collects
42 rounds, rotating all six orders seven times. The second pass reverses
the case sequence. For each case the report includes raw orders, batch
times, checks, median, range and paired wins and losses.

The screen requires a lower median for the 24-column fresh forecast and
more paired wins than losses with a two-sided exact sign test below 0.05,
excluding ties, in both passes. A higher median or more losses at **any**
width in either mode blocks a pass. A significant slowdown by both measures
in both passes appears in `regressions`. Other possible slowdowns appear in
`hold`. Rerun with the same binaries and keep all reports. A failed screen
exits 1 after writing the report. `matches_peer` also requires the candidate
fresh median at width 24 to match or beat SciPy in each pass.

This is a screening rule. The tests are per case without a multiple-testing
correction. Check noise and profile the limiter separately before reporting
a gain. Also check the 192, 384, 512 and 1,024 row controls and the
[NumPy comparison shapes](README.md). Investigate and block confirmed
slowdowns over 2% there. Those controls and the proof suite run separately.
