# Whole Cholesky factorization

Use `Cholesky::new` for speed at the sizes tested here. Serial finished
first in **all 90 pairs in each run**. We saw no crossover at the five
sampled sizes from 33 through 256, with budgets of one, two and four.

The [current implementation](../product/src/lib.rt) keeps the original
row stride and updates a single workspace. The [earlier implementation](https://github.com/alexvresearch/rattle-linear-algebra/tree/9e09672fe29b3ad5d84c78b5dadff42682ca3ee8/examples/tiles)
assembled a new square after each pivot. The two versions used the same
[timing driver](bench.rt) in **separate runs**. Each run timed its own
serial control alongside the tiled implementation.

## Results

Median milliseconds for a budget of four, six timed pairs per size.
The budget applies to the tiled call and includes the caller. Each pivot
has at most two jobs.

| Side | Earlier serial | Assembled | Current serial | Strided |
| ---: | ---: | ---: | ---: | ---: |
| 33 | 0.0063 | 0.1653 | 0.0080 | 0.0620 |
| 64 | 0.0253 | 0.6723 | 0.0276 | 0.1341 |
| 129 | 0.1418 | 4.0187 | 0.1391 | 0.5104 |
| 193 | 0.3995 | 12.3723 | 0.9648 | 1.5024 |
| 256 | 0.8579 | 26.6728 | 0.8398 | 3.2802 |

The strided medians were lower than the assembled medians at all 15
size and budget combinations. The serial control also changed between
runs. At side 193 and budget four, it rose from 0.40 to 0.96 ms.
Comparisons across runs cannot isolate the effect of the code change.

| Implementation | Inputs | Raw timings | All three budgets |
| --- | --- | --- | --- |
| Strided | [Nine file hashes](strided.sha256) | [Output](strided.txt) | [Summary and comparison](strided.csv) |
| Assembled | [Eight file hashes](driver.sha256) | [Output](sample.txt) | [Summary](sample.csv) |

Both runs used Linux x86-64 Docker under translation on Apple silicon
with Rattle image
`ghcr.io/rattle-tools/rattle@sha256:63a26ab8cb51849f2247d9e47f4b2af3a6fcb786e558e908f761bcdba9cdddc8`.
Results can differ on native hardware or larger inputs.

## Replay the samples

From the repository root with Python 3.9 or newer, regenerate both CSVs
without building anything.

```sh
set -e
cd examples/tiles/benchmark
python3 summary.py strided.txt | cmp - strided.csv
python3 summary.py --assembled sample.txt | cmp - sample.csv
```

## Measure fresh runs

Follow [Build and compare](../README.md#build-and-compare) to copy the
example and set up the pinned compiler and three sibling checkouts.
Start in the copied `tiles` directory with unused sibling names
`whole` and `assembled`. The [staging script](stage.py) verifies all
build inputs before writing each workspace. It extends a copy of the
comparison executable and leaves the original module untouched.

```sh
set -e
python3 benchmark/stage.py ../whole
cd ../whole
bazel --batch build --override_module=rattle="$PWD/../upstream/rattle" \
    //product:product //check:check
timeout 240s ./bazel-bin/check/check > run.txt
python3 ../tiles/benchmark/summary.py run.txt > run.csv
```

By default the comparison columns use the saved assembled sample.
To measure the earlier implementation too, continue from `whole`.
The local Git checkout must contain commit `9e09672`. Staging reads it
with `git show` while leaving the library at the same pinned revision.

```sh
set -e
python3 ../tiles/benchmark/stage.py --assembled --repo ../rattle-linear-algebra ../assembled
cd ../assembled
bazel --batch build --override_module=rattle="$PWD/../upstream/rattle" \
    //product:product //check:check
timeout 240s ./bazel-bin/check/check > run.txt
python3 ../tiles/benchmark/summary.py --assembled run.txt > run.csv
python3 ../tiles/benchmark/summary.py --baseline run.txt ../whole/run.txt > ../whole/comparison.csv
```

## What the timer includes

The driver generates dense, symmetric, strictly diagonally dominant
matrices with deterministic fractional entries. It checks the original
examples, then warms each size and budget with one discarded pair.
Across six recorded pairs, serial goes first on odd rounds and tiled
on even rounds. Each budget runs in each position twice.

Both calls own input copies prepared outside timing. The serial wrapper
runs `Cholesky::new` and releases its input. Tiled timing includes pool
creation, workspace preparation, pivots, divisions, dispatch, updates,
synchronization, any assembly and returning the packed columns. The
first answer stays live while timing the second. An independent scalar
loop checks every dense cell and every packed entry outside timing by
binary64 bits, including signed zeros.

The within-run ratio divides serial time by tiled time in each pair.
Above one favors tiled. The checker reports a winner only with at least
five wins and both order medians on the same side of one. For comparisons
across runs, it matches size, budget and round to align execution order.
`old_over_new` fields report medians of earlier times divided by current
times. `relative_gain_median` takes the median after dividing each tiled
ratio by its corresponding serial ratio.

## Storage

At side 256 the dense output holds 524,288 bytes of floats and the
packed output holds 263,168. The **logical storage bounds** during
factorization are 1,574,912 bytes for serial, 2,086,936 for assembled
and 1,311,744 for strided. Peak resident memory was unavailable, so
`run_peak_KiB` is blank.

For side `n`, the serial bound counts the input, output, transposed
workspace and one row, or `3n² + n` floats. The strided bound includes
the input, one workspace and the complete packed factor, or
`2n² + n(n+1)/2` floats. With `m` rows left after a pivot, the assembled
bound counts the active square, extracted tail, two tiles together,
assembled square and columns so far. This is
`(m+1)² + 3m² + n(n+1)/2 − m(m+1)/2` floats, largest at `m = n − 1`.
Multiply by eight for bytes. The pair bound adds three dense squares for
the fixture, reference and either the second input or first output.
These estimates exclude spare capacity, allocator overhead, job
descriptors, worker stacks and scheduler storage.
