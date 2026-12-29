# Dense products and Cholesky on one CPU

NumPy with OpenBLAS had lower median times for all six matrix products
on this machine. Cholesky depended on size. Rattle took less time in all
eight pairs at order 256, while NumPy was faster at 129 and 513.
The timings do not explain the reversal at 256 or establish a crossover.
Testing nearby orders would help distinguish a size effect from a broader trend.

## Measurements

Each time is the median in milliseconds with the minimum and maximum in
parentheses. Ratios divide the unrounded Rattle median by the NumPy median.
[Raw nanoseconds, checksums and environment](dense.json) include every round.

For products, the left matrix is *m* × *k* and the right is *k* × *n*.

| Product (m, k, n) | Rattle (ms) | NumPy (ms) | Ratio |
| --- | ---: | ---: | ---: |
| 128, 128, 128 | 0.281 (0.273–0.292) | 0.168 (0.159–0.187) | 1.67 |
| 257, 257, 257 | 2.775 (2.649–2.800) | 1.344 (1.295–1.381) | 2.06 |
| 512, 512, 512 | 19.049 (19.007–19.648) | 10.634 (10.215–12.003) | 1.79 |
| 63, 511, 193 | 0.996 (0.986–1.012) | 0.565 (0.554–0.686) | 1.76 |
| 769, 65, 127 | 0.889 (0.829–0.897) | 0.519 (0.486–0.636) | 1.71 |
| 193, 66, 767 | 1.549 (1.458–1.568) | 0.791 (0.782–0.885) | 1.96 |

| Cholesky order | Rattle (ms) | NumPy (ms) | Ratio |
| --- | ---: | ---: | ---: |
| 129 | 0.135 (0.132–0.137) | 0.055 (0.051–0.060) | 2.45 |
| 256 | 0.557 (0.549–0.564) | 0.884 (0.829–0.897) | 0.63 |
| 513 | 4.125 (4.117–4.287) | 2.099 (1.956–2.187) | 1.97 |

## What the timers include

The [Rattle program](dense.rt) calls `Matrix::multiply` and `Cholesky::new`.
The [Python driver](dense.py) calls `numpy.matmul` and `numpy.linalg.cholesky`.
Both measure one complete call on existing row-major binary64 inputs,
including output allocation. Input generation, startup, checks and printing
are outside the timers. The calls include each API's dispatch, internal
workspace and any copying it requires. These timings cannot isolate the
cost of a particular inner loop.

The driver alternates which implementation runs its full suite first over
eight paired rounds. Cases within a suite always run in the order above.
Each measured call follows two untimed calls on the same inputs. NumPy also
runs an initial validation suite and reuses its process and input arrays.
Rattle starts a fresh process each round. Cache state and allocator history
can therefore differ. Each case has only eight measured calls per side.

Both programs generate matching small integers in [−7, 7]. Rattle checks
each product entry against a scalar loop. NumPy checks against integer
matrix multiplication. The Cholesky input is L Lᵀ with a known lower
triangle L and diagonal 256. Both programs compare the entire factor with L.
The driver also matches shapes and weighted checksums across implementations.
The exact integer fixtures make discrepancies easy to detect but say little
about rounding on ill-conditioned inputs.

## Environment and reproduction

The measured library was [63094d0](https://github.com/alexvresearch/rattle-linear-algebra/tree/63094d092ed7ba87e754260c89817b78ec4d609c).
Both implementations ran in the same Linux amd64 container pinned to virtual
CPU 0 on an Apple M4 Pro with Rosetta translation. The measured environment
used Python 3.12.16, NumPy 2.5.5 and scipy-openblas 0.3.34.237.2.
The runtime reported one OpenBLAS thread. The [compiler image](../toolchain.sh)
was pinned by digest and Rattle used `-O3`. Translation and the selected BLAS
build can affect each implementation differently. Native x86-64 and ARM
performance may differ.

From a checkout containing the two benchmark files, build the measured
revision in a temporary directory. The build uses the existing workload
entry point. Run the last command on Linux x86-64 with one available CPU
selected by `taskset`, NumPy linked to OpenBLAS and `threadpoolctl` installed.
Replace CPU 0 if your allocation excludes it. Set `HOST` to the actual host
model when running under translation.

```sh
set -eu
work=$(mktemp -d)
git archive 63094d092ed7ba87e754260c89817b78ec4d609c | tar -xf - -C "$work"
cp benches/dense.rt benches/dense.py "$work/"
cd "$work"
cp dense.rt benches/workload.rt
unset RATTLE_SOURCE
./run build-workload > dense
chmod +x dense
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export HOST="${HOST:-$(uname -m)}"
taskset -c 0 python3 -B dense.py ./dense > samples.json
```
