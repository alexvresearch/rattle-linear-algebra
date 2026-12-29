# Full rectangular SVD

For full-rank 2000 × 100 matrices and their transposes, median time fell
33.0–35.4% across two runs. All three half-rank inputs took slightly longer
in both runs.

## Checking for an unchanged sweep

After the initial Gram eigensolve, the rotated rows can already meet the
Jacobi stopping criterion. For a shorter side of at least 16 and an
aspect ratio of at least four, [the implementation](../singular/src/lib.rt)
first checks the two rows associated with the smallest eigenvalues.
If their dot product fails the Jacobi test or the first squared length
is at most the sweep tolerance, it goes directly to ordinary sweeps.
This choice only controls the work performed. The rank cutoff is unchanged.

Otherwise it checks all pairs with one dense matrix product. It uses the diagonal
for the squared row lengths and the upper triangle for the cross products.

If any pair fails, the usual Jacobi sweeps start from the same rows.
This costs an extra product and transpose on those inputs. For an m × n
matrix the check uses a temporary transpose of m × n cells and a square
table of side min(m, n). The values-only method is unchanged.

The [proof](../singular/proofs/Lib.antt) relates the product to the same
ordered binary64 sums used by a scalar sweep. A successful check means
that one full sweep would leave both bases unchanged. Error relative to
an exact real SVD is outside that guarantee. The [tests](../singular/tests/main.rt)
check reconstruction, rank, vector orthogonality and all four Moore–Penrose
conditions on tall and wide inputs, including matrices with dependent columns.

## Timings

Both comparisons used [76855ed](https://github.com/alexvresearch/rattle-linear-algebra/tree/76855ed7baf02e1182f51e366c855270e6f026d5) as the baseline. The candidate was the same
revision with the rectangular SVD change applied. Run 1 measured the baseline
first. Run 2 reversed the order.

The table shows median microseconds for `Svd::new` including singular
vectors. Negative changes mean less time. Each run uses two warm-ups and
seven timed samples per case. See the [individual measurements](rectangular.csv).

| Shape | Rank | Before 1 | After 1 | Change | Before 2 | After 2 | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 × 10 | 10 | 33.08 | 31.33 | -5.3% | 33.25 | 33.63 | +1.1% |
| 10 × 200 | 10 | 35.42 | 33.79 | -4.6% | 34.17 | 36.33 | +6.3% |
| 200 × 10 | 5 | 100.71 | 104.58 | +3.8% | 100.25 | 100.54 | +0.3% |
| 800 × 40 | 40 | 1266.51 | 931.63 | -26.4% | 1261.17 | 908.92 | -27.9% |
| 40 × 800 | 40 | 1249.13 | 898.63 | -28.1% | 1250.97 | 903.38 | -27.8% |
| 800 × 40 | 20 | 6458.91 | 6471.49 | +0.2% | 6400.16 | 6452.33 | +0.8% |
| 2000 × 100 | 100 | 17840.94 | 11952.90 | -33.0% | 18163.60 | 11742.28 | -35.4% |
| 100 × 2000 | 100 | 18011.10 | 11845.49 | -34.2% | 17760.31 | 11800.32 | -33.6% |
| 2000 × 100 | 50 | 110743.43 | 111024.14 | +0.3% | 110147.22 | 110518.93 | +0.3% |

The short side of 10 skips the extra check. The full-rank timings there
varied in both directions, with changes of at most 2.2 microseconds.
For the larger half-rank cases, the two-row probe adds work before
ordinary sweeps. The measured increases of 0.2–0.8% include run-to-run
variation. The timings alone cannot isolate the cost of that probe.

## Reproduction

Copy [rectangular.rt](rectangular.rt) into the baseline's `benches`
directory and run `./run bench rectangular` in each checkout.
The printed size parameter `n` gives a tall input of `4n` rows and `n/5` columns.
The tall inputs use the generator and seed from [speed.rt](speed.rt).
Wide inputs are their transposes. The half-rank inputs multiply two
seeded matrices with inner dimension half the short side. Matrix generation,
rank checks and output are outside the timer. Each implementation was built
with `-O3` in the same [pinned image](../toolchain.sh). The Linux amd64
containers ran on an Apple M4 Pro in an eight-vCPU ARM Linux VM.
These are translated x86-64 timings. Native CPU timings may differ.
