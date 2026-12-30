# Row products and single-column updates

The three larger matrix products finished faster with tiled execution
in every pair at budgets two and four, including assembly. For a single
Cholesky column update, serial won 68 of 72 pairs. These are separate
operations from [factoring a whole matrix](../benchmark/README.md).

Each entry is the median of six **serial time divided by tiled time**
ratios for a contiguous result. Above 1 favors tiled. Product dimensions
are rows × inner dimension × output columns. Updates give the side of
the trailing square.

| Operation | Budget 1 | Budget 2 | Budget 4 |
| --- | ---: | ---: | ---: |
| Product 33 × 24 × 16 | 0.99 | 1.34 | 1.26 |
| Product 97 × 64 × 49 | 1.01 | 1.89 | 3.09 |
| Product 193 × 128 × 97 | 1.00 | 1.93 | 3.75 |
| Product 257 × 192 × 161 | 1.02 | 1.99 | 3.93 |
| Update 33 | 0.42 | 0.28 | 0.13 |
| Update 129 | 0.40 | 0.46 | 0.48 |
| Update 513 | 0.46 | 0.66 | 1.06 |
| Update 1025 | 0.41 | 0.44 | 0.93 |

**Assembly matters.** At size 1025 and budget four, the median ratio
was 1.31 when the tiles returned and 0.93 after assembly. Serial won
all six comparisons with assembly. At 513 and budget four the tiled
update won four times, a mixed result. The [summary](sample.csv) calls
a winner only with at least five wins and both run-order medians on
that side of 1. The sampled shapes and budgets give no universal
crossover size.

## Replay and measure

From the root of a full Git checkout with Python 3.9 or newer, check
the [recorded timings](sample.txt) against the summary.

```sh
b=examples/tiles/row_benchmark
python3 "$b/summary.py" "$b/sample.txt" | cmp - "$b/sample.csv"
```

For a fresh measurement, start from the same repository root with a
[bootstrapped compiler](../../../docs/install.md#use-a-compiler-that-you-built)
at `3237c1496bb7566637d2bacf51c67d8c984d4e56` in `../upstream`.
Use unused sibling directory names. [Staging](stage.py) reads the
[measured revision](https://github.com/alexvresearch/rattle-linear-algebra/tree/25d665fad1b2534b227a608d94ff854d10e6f124/examples/tiles)
from local Git history and verifies the [eight staged files](driver.sha256).
Only the staged comparison executable gains timing code.

```sh
set -e
b="$PWD/examples/tiles/row_benchmark"
mkdir ../row-run
python3 "$b/stage.py" ../row-run/tiles
git clone . ../row-run/rattle-linear-algebra
cd ../row-run
git -C rattle-linear-algebra checkout --detach 2a9a45e2219c169dd023e1ae9347308550a724ae
git clone https://github.com/alexvresearch/rattle-parallel.git
git -C rattle-parallel checkout --detach 24a16897bee53d67ac60de0a352b386b34ef285a
git clone https://github.com/alexvresearch/rattle-threads.git
git -C rattle-threads checkout --detach bd2251d98b39586deea26ea69b9833bb96395f0e
cd tiles
bazel --batch build --override_module=rattle="$PWD/../../upstream/rattle" \
    //product:product //check:check
timeout 240s ./bazel-bin/check/check > run.txt
python3 "$b/summary.py" run.txt > run.csv
```

## What was measured

The [driver](bench.rt) uses the same deterministic fractional inputs on
both paths. Product compares one `MatrixView::multiply` with the same
operation on independent row views. Update compares one contiguous
serial loop with `product::update`. Both subtract a rounded outer product
from a supplied square. Pivoting and column construction are excluded.

The timer includes pool construction, partitioning and the join.
`paired_ready_x` stops there. `paired_assembled_x` includes offset and
width checks and copying the tiles into one matrix. The driver checks
every output bit outside timing. Each budget gets one discarded pair,
then six pairs alternating which method runs first. Budgets include the
caller. Grain is eight rows for products and sixteen for updates. Jobs
can differ by one row. At 257 rows and budget four, one job processes
nine rows and the other 31 process eight each.

The sample used Linux x86-64 Docker under translation on Apple silicon.
Actual worker availability can vary. With input payload P and output
payload O in bytes, the serial and joined results each require P + O.
Reserving the assembled buffer raises that to P + 2O. The comparison
can hold P + 3O including the other answer. These logical counts exclude
capacity slack, runtime storage and allocator overhead. Peak RSS was
unavailable.
