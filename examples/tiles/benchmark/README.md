# Whole Cholesky factorization

For speed, use `Cholesky::new` at the sizes tested here. It finished
first in **all 90 pairs**. We found no crossover at the five sampled
sizes from 33 to 256. The tiled example returns a smaller packed result
but copies and updates the full trailing square after every pivot.

Each entry gives the median **serial / tiled** time in milliseconds for
six runs of each method. The budget applies to the tiled call only.
It includes the caller. A pivot has two jobs even at budget four.

| Matrix side | Budget 1 | Budget 2 | Budget 4 |
| ---: | ---: | ---: | ---: |
| 33 | 0.0065 / 0.0885 | 0.0066 / 0.1697 | 0.0063 / 0.1653 |
| 64 | 0.0253 / 0.5443 | 0.0252 / 0.6563 | 0.0253 / 0.6723 |
| 129 | 0.1389 / 4.2686 | 0.1472 / 4.0877 | 0.1418 / 4.0187 |
| 193 | 0.4037 / 14.2298 | 0.3925 / 12.3345 | 0.3995 / 12.3723 |
| 256 | 0.8519 / 32.3804 | 0.8591 / 26.7124 | 0.8579 / 26.6728 |

The [raw sample](sample.txt) contains the executable's output. The
[summary](sample.csv) also reports the median of the six within-pair
ratios, their range and the two run orders separately. A ratio above
one favors tiled. A verdict requires five or more wins out of six and
both order medians on the same side of one. Other results are mixed.

The sample used the [tiled factorization at 9e09672](https://github.com/alexvresearch/rattle-linear-algebra/tree/9e09672fe29b3ad5d84c78b5dadff42682ca3ee8/examples/tiles)
in a Linux x86-64 Docker container under translation on Apple silicon.
The Rattle image was
`ghcr.io/rattle-tools/rattle@sha256:63a26ab8cb51849f2247d9e47f4b2af3a6fcb786e558e908f761bcdba9cdddc8`.
The sample does not establish a threshold for native x86-64, different
matrices or larger sizes.

## Replay the sample

From the repository root with Python 3.9 or newer, regenerate the CSV
without building anything.

```sh
cd examples/tiles/benchmark
python3 summary.py sample.txt | cmp - sample.csv
```

## Measure a fresh run

Follow [Build and compare](../README.md#build-and-compare) to copy the
example and set up the pinned compiler and three sibling checkouts.
From that copied `tiles` directory, choose an unused sibling name for
the benchmark. The [staging script](stage.py) checks all eight build
inputs against [the measured hashes](driver.sha256) before creating it.
It appends [the benchmark](bench.rt) to a copy of the comparison driver
and leaves the original module untouched.

```sh
set -e
python3 benchmark/stage.py ../whole
cd ../whole
bazel --batch build --override_module=rattle="$PWD/../upstream/rattle" \
    //product:product //check:check
timeout 240s ./bazel-bin/check/check > run.txt
python3 ../tiles/benchmark/summary.py run.txt > run.csv
```

If the example has changed, use the commands below from the copied
`tiles` directory **before** staging. They restore the measured product
and comparison driver in a new sibling directory. The library stays at
the revision specified in the setup instructions.

```sh
set -e
mkdir ../measured-tiles
git -C ../rattle-linear-algebra archive 9e09672fe29b3ad5d84c78b5dadff42682ca3ee8:examples/tiles |
    tar -xf - -C ../measured-tiles
cp -R benchmark ../measured-tiles/
cd ../measured-tiles
```

Run the staging and timing commands above from there. The summary
script in the copied `tiles` directory reads either run.

## What the timer includes

The driver generates dense, symmetric, strictly diagonally dominant
matrices with deterministic fractional entries. It checks the original
examples, then warms each size and budget with one discarded pair.
Across six recorded pairs, serial goes first on odd rounds and tiled
on even rounds. Each budget runs in each position twice.

Each call owns a fresh input copy prepared before timing. The serial
wrapper calls `Cholesky::new` and releases its input. The tiled call
includes pool construction, pivot checks, divisions, tail extraction,
dispatch, joins, assembly and returning all packed columns. The first
answer stays live while timing the second. An independent scalar loop
computes a reference outside timing. Every dense cell and every packed
entry must match its binary64 bits, including signed zeros.

## Storage

At size 256 the dense output holds 524,288 bytes of floats and the
packed output holds 263,168. The corresponding **logical storage bounds**
during factorization are 1,574,912 and 2,086,936 bytes. Peak resident
memory was unavailable, so `run_peak_KiB` is blank.

For side `n`, the dense bound counts the input, output, transposed work
matrix and one row, or `3n² + n` floats. With `m` rows left after a pivot,
the tiled bound counts the active square, extracted tail, two tiles
together, assembled square and columns so far. This is
`(m+1)² + 3m² + n(n+1)/2 − m(m+1)/2` floats. The maximum occurs at
`m = n − 1`. Multiply by eight for bytes. The pair bound adds three
dense squares for the fixture, reference and either the second input
or first output. These estimates exclude spare capacity, allocation
overhead, worker stacks and scheduler storage.
