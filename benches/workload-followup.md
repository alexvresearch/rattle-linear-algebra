# Dense LU updates

[Latest comparison · Packing a final strip of pivot rows for LU factorization](workload-pivot-strip.md)

[Previous comparison · Updating dense LU rows in blocks of 32 columns](workload-panels.md)

[Previous comparison · Short row updates in dense LU](workload-clear.md)

[Previous comparison · Six-column LU panels](workload-tuning.md)

The median time for the [same workload](workload.md) fell **2.5%**
from the [first change](workload-optimization.md). A second comparison with
the original version measured an **11.3%** reduction in total.
Each row is a separate seven-round run with its own peer measurements.
Values show the median and range. Compare within a row.

| Baseline | Baseline (ms) | Current (ms) | SciPy (ms) |
| --- | ---: | ---: | ---: |
| [First change](https://github.com/alexvresearch/rattle-linear-algebra/tree/09dd77631ce167779624427ad64ec5d8a723bc3a) | 25.289 (24.766–25.849) | 24.667 (24.003–25.018) | 15.748 (15.369–15.924) |
| [Original](https://github.com/alexvresearch/rattle-linear-algebra/tree/c369d7d5860fc0e0451528f65db2188c7510eb4c) | 27.676 (27.239–28.660) | 24.549 (23.817–25.498) | 15.975 (15.454–17.324) |

[Samples, executable hashes and checks](workload-followup.json) · [Driver](revisions.py)

## What changed

Pivot search keeps the value at the best row seen so far. Elimination
reuses the diagonal during the column update. The first largest absolute
value still wins a tie, and every cell being considered for a pivot is
still checked for finiteness.

The [factor tests](../pivots/tests/main.rt) check a pivot that changes
twice before a tie and compare every stored bit and row permutation with
serial elimination. The original 18,432 forecast values were identical
across Rattle versions, within 7 × 10⁻¹² of SciPy. SciPy still finished
sooner on this task.

The new version finished sooner in six of the seven rounds against the
first change. Their ranges overlap, so the additional saving is small.

## Nearby dimensions

The same [size check](workload-optimization.md#other-matrix-sizes) compares
the first optimized version and the current version with 24 months at
each size. The table shows medians in milliseconds. [All rounds and
residuals](workload-followup-sizes.json) include SciPy.

| Dimension | First change | Current | SciPy |
| ---: | ---: | ---: | ---: |
| 192 | 0.632 | 0.565 | 0.389 |
| 384 | 3.751 | 3.556 | 2.168 |
| 512 | 8.071 | 7.724 | 5.880 |
| 1,024 | 61.767 | 59.141 | 48.262 |

## Reproduce

Follow the [first comparison](workload-optimization.md#how-to-repeat-the-run)
from this checkout. For the first row, use `git archive 09dd77631ce167779624427ad64ec5d8a723bc3a`
in place of the previous archive command. The second row uses that earlier
command unchanged. In both cases build the current binary here. The driver
rotates each version and the peer in fresh processes, excludes one preliminary
round and warms up every program. Both Rattle versions must produce identical
results, and the original peer checks must pass in every round.

Measured on 27 December 2026 in translated x86-64 Linux containers on an
Apple M4 Pro with eight virtual CPUs. The library proofs ran separately
from the `-O3 --unproved` benchmark builds. These are local results.
