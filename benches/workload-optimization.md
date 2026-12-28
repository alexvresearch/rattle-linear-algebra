# Forecasting production with dense LU

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

[Previous comparison · Short row updates in dense LU](workload-clear.md)

[Previous comparison · Six-column LU panels](workload-tuning.md)

[Previous comparison · Dense LU updates](workload-followup.md)

Wider LU panels cut median forecast time by **9.6%** in this run.
The [workload](workload.md) and reference use the same inputs, timing boundaries
and accuracy checks as the [previous comparison](https://github.com/alexvresearch/rattle-linear-algebra/tree/c369d7d5860fc0e0451528f65db2188c7510eb4c/benches/workload.md).

| Implementation | Median (ms) | Range (ms) |
| --- | ---: | ---: |
| Rattle before | 27.217 | 26.748–27.544 |
| Rattle after | 24.612 | 24.131–25.810 |
| SciPy | 15.557 | 14.458–17.113 |

[Seven rounds and binary hashes](workload-optimization.json) · [Timing driver](revisions.py)

## What changed

Dense LU now clears twelve columns per panel. On each visit to a trailing
row it can apply three groups of four updates before moving on. The order
of subtractions, pivot selection and triangular solves stay the same.

The original 768-industry forecast still produces the same 18,432 output
values. The largest difference from SciPy was below 7 × 10⁻¹² and the
largest relative residual was below 8 × 10⁻¹⁵. SciPy still took less time.
The [factor tests](../pivots/tests/main.rt) compare every bit and permutation
with a serial reference across panel boundaries and check failure at a late
pivot. Both the factorization and public library proof targets passed.

## Other matrix sizes

These additional checks use the same coefficient rule and 24 right-hand
sides. Change the two 768 arguments in [the caller](workload.rt) and
`N` in [the reference](workload.py) to the same dimension before building
the two versions. All numerical checks passed. The shorter two comparisons
had overlapping ranges. These sizes include partial regions.

| Dimension | Before (ms) | After (ms) | SciPy (ms) |
| ---: | ---: | ---: | ---: |
| 192 | 0.643 | 0.601 | 0.395 |
| 384 | 3.988 | 3.767 | 2.209 |
| 512 | 9.093 | 8.060 | 5.686 |
| 1,024 | 66.700 | 60.866 | 48.351 |

[Seven rounds per size](workload-sizes.json)

## How to repeat the run

Measured on 27 December 2026 on an Apple M4 Pro with eight virtual CPUs
in an ARM Linux VM running translated Linux x86-64 containers. Native
results may differ. The harness checks one preliminary round, then runs
seven rounds in fresh processes with a warm-up per program. It rotates
the order and reverses direction after each cycle. Each round must pass
the original peer checks and produce identical output across revisions,
excluding the timer. Only the application work inside each timer counts.
The Rattle programs use `-O3 --unproved`. Proof checks run separately.

From a checkout of this revision with the [usual prerequisites](workload.md#reproduce-the-comparison),
build [the previous version](https://github.com/alexvresearch/rattle-linear-algebra/tree/c369d7d5860fc0e0451528f65db2188c7510eb4c) in a temporary folder. The first
binary must match the previous benchmark's SHA-256 to reproduce this exact
build. Different compilers or build environments can change that hash.

```sh
set -e
mkdir -p .work/bench
python3.12 -m venv .work/bench/venv
.work/bench/venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
before=$(mktemp -d)
git archive c369d7d5860fc0e0451528f65db2188c7510eb4c | tar -xf - -C "$before"
(cd "$before" && ./run build-workload) > .work/bench/before
./run build-workload > .work/bench/after
chmod +x .work/bench/before .work/bench/after
.work/bench/venv/bin/python -B benches/revisions.py .work/bench/before .work/bench/after
```
