# Regional production forecast

[Latest comparison · LU factorization and repeated solves](workload-panel-update.md)

[Previous comparison · Solving 24 right-hand sides with reusable LU factors](workload-batches.md)

[Previous comparison · Solving wider batches with reusable LU factors](workload-reuse.md)

[Previous comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Reusing the LU buffer for pivot rows](workload-pivot-rows.md)

[Previous comparison · Updating the trailing LU matrix](workload-columns.md)

[Previous comparison · Packing the active LU panel](workload-packed.md)

[Previous comparison · Handling short LU blocks in groups of 24 columns](workload-tail.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

[Previous comparison · Short row updates in dense LU](workload-clear.md)

[Previous comparison · Six-column LU panels](workload-tuning.md)

[Previous comparison · Dense LU updates](workload-followup.md)

[First optimization and replay instructions](workload-optimization.md).
The measurements below describe the [earlier implementation](https://github.com/alexvresearch/rattle-linear-algebra/tree/c369d7d5860fc0e0451528f65db2188c7510eb4c).

How much must each industry produce to cover both final demand and the
inputs other industries buy from it? This synthetic Leontief model has
16 regions with 48 industries each. Each column of the demand matrix D
represents one of 24 months. Demand grows over time and each industry
has a three-month seasonal peak. Purchases from suppliers in the same
region receive eight times the weight of other purchases.

Both implementations start with the same dense, row-major float64 inputs.
A coefficient C[i,j] is the value bought from supplier i per unit of
output from industry j. Each job factors I − C once with partial-pivoting
LU and solves (I − C) X = D for all months together. The 18,432 entries
of X give monthly gross output in millions of currency units.

- Rattle uses `Lu::new` and `solve_matrix`. SciPy uses `lu_factor` and
  `lu_solve` with default finite checks and no input overwrite. Both
  preserve the inputs. Internal copies and layout conversions count.
- Each side runs one untimed forecast, then times a complete forecast
  in nanoseconds through materializing X. Input construction, output
  formatting, transport and validation are outside the timer.
- Every Rattle value must match SciPy within 1e-10 absolute plus 1e-11
  relative error. For both answers, each month's largest absolute
  residual must be at most 1e-11 times that month's peak final demand.
  The tolerances allow for summation order in 768-term products.
  Each row sum of C is bounded by (720 + 48 × 8) × 15 / 32768 < 0.51,
  so I − C is strictly diagonally dominant and well conditioned.

This tests dense solves on a fixed synthetic economy. It does not model
input estimation, changing production coefficients, sparse networks or
systems requiring frequent pivot swaps.

## Local measurements

| Implementation | Median (ms) | Min–max (ms) |
| --- | ---: | ---: |
| Rattle | 28.025 | 27.322–28.753 |
| SciPy 1.18.1 | 15.900 | 15.666–16.231 |

The largest difference over 18,432 outputs was under 7 × 10⁻¹². Both relative residuals were below 8 × 10⁻¹⁵.

[All seven pairs and source hashes](workload.json) · [Rattle program](workload.rt) · [Reference and checks](workload.py) · [Timing driver](measure.py)

Measured on 27 December 2026 using [library revision 7775425](https://github.com/alexvresearch/rattle-linear-algebra/tree/7775425d4f6a50af5bef1d3e8a8803f4b3e2d5e0).
An Apple M4 Pro ran Linux x86-64 containers under translation in an eight-vCPU
ARM Linux VM. These timings describe this workload and environment. Native
hardware, other inputs and different compiler settings can change the result.

The driver checks a preliminary pair and rejects missing, extra and malformed
output. It then runs seven pairs in fresh processes with one warm-up per side,
alternating which side goes first. Every pair must pass the output checks.
The library proof build ran separately. The timed program uses `-O3` and
`--unproved`. The timing harness and comparison are runtime checks.

## Reproduce the comparison

Use a Linux x86-64 environment with Python 3.12 and the repository’s usual build prerequisites. From the repository root run

```sh
set -e
mkdir -p .work/bench
python3.12 -m venv .work/bench/venv
.work/bench/venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
./run build-workload > .work/bench/workload
chmod +x .work/bench/workload
.work/bench/venv/bin/python -B benches/measure.py .work/bench/workload
```

Append `--smoke` to the last command for a single correctness check.
