# Products and Cholesky updates in row tiles

Use this independent Bazel example when the caller owns a Threads pool
and can consume the product a block of rows at a time. The core library
has no dependency on the pool.

```rust
let pool = shared::Pool::new(2);
let tiles = product::multiply(&pool, &left, &right, 3)?;
for (start, result) in tiles {
    let block = result?;
    // Row i of block is row start + i of the product.
}
```

Here `left` and `right` are `MatrixView` values. For 11 left rows, two
workers and a grain of three, the blocks start at 0, 4 and 8 and contain
4, 4 and 3 rows. Parallel's [adapter](https://github.com/alexvresearch/rattle-parallel/tree/24a16897bee53d67ac60de0a352b386b34ef285a/examples/adapter)
plans the count. The pool returns results in block index order, and
`layout::bounds` gives each job its own interval. With one worker all
nonempty rows go to one job. Zero rows produce no jobs.

[Each job](product/src/lib.rt) borrows a slice of the left view and
multiplies it by the entire right view. Only rows are split. Each cell
keeps the original left-to-right binary64 dot product. The jobs own
their output matrices and share no writable cells. Collection is eager.
A successful product retains one float per output cell, one result per
tile and scheduler storage during dispatch. There is no second assembled
matrix.

Incompatible inner dimensions give `Err(Error::Shape)` before dispatch,
even for zero rows. The size check applies to each tile individually.
A tile whose cell count overflows returns its error alongside its start
row. The caller still receives the other results.

The [row-tile benchmark](row_benchmark/README.md) times both receiving
the ordered tiles and copying them into a contiguous result. It covers
matrix products and one Cholesky column update.

## Advance one Cholesky column

After computing the diagonal root and dividing the entries below it by
the root, call `product::update(&pool, &tail, &column, grain)`. Here
`tail` is the remaining square matrix and `column` contains only the
multipliers below the pivot. A mismatch on either axis returns
`Error::Shape` before dispatch. An empty square and empty column give
an empty vector. The caller checks the pivot and supplies the column.

For each cell, the job rounds `column[i] * column[j]` to binary64 and
subtracts it from `tail[i, j]`. This preserves the serial subtraction
order, including signed zeros. No other column is processed in that
call. Each job reads immutable inputs and writes its own matrix. An
output at offset `start` ends exactly where the following one begins.
The ordered result includes every planned interval when the call returns.

In [the factor comparison](check/src/main.rt), `advance` waits for this
result and assembles all rows before `factor` reads the next pivot.
That assembly copies a full trailing square in addition to the owned
tiles and the input square. The example favors an explicit barrier over
in-place storage. The update contract covers one step. Pivot selection,
assembly and the outer factorization loop are tested in the executable.

## Factor a complete square

For an owned matrix, `product::cholesky(&pool, matrix)` returns packed
columns of the lower triangle. In column `j`, the first value is the
diagonal and the vector holds rows `j + 1` through `n - 1`. Cells above
the diagonal are implicitly zero. The upper input triangle does not
affect these entries. A nonsquare input returns `Error::Shape`. A zero,
negative or nonfinite pivot returns `Error::NotPositive`, including a
pivot that fails after several successful columns. The empty square
produces no columns.

The [contract](product/specs/Lib.antt) records the sequence of squares.
Each step checks its pivot, computes the binary64 square root and divides
the remaining column by it. Parallel splits the trailing square into two
row intervals. The pool joins their independent updates before the next
square is assembled in row order. This fixed split permits at most two
jobs at once even when the pool budget is four. The single-step
`update` above remains available for grain-controlled partitioning.

For an active square of side `s` and `m = s - 1`, the old square uses
`s²` floats. The extracted tail, two tiles together and assembled result
use at most `3m²` more live elements. Completed columns including the
new column hold at most `n(n+1)/2` floats in total. These logical counts
exclude vector capacity, allocator overhead, worker stacks and scheduler
storage. Across all pivots the workers update the sum of `m²` cells for
`m` from zero through `n - 1`. Copying and arithmetic are both cubic.
In a [whole-factor benchmark](benchmark/README.md), serial
`Cholesky::new` finished first in all 90 pairs across five sizes from
33 to 256. The sample includes logical storage bounds. Peak resident
memory was unavailable.

## Build and compare

Start in a fresh directory with a [bootstrapped compiler](../../docs/install.md#use-a-compiler-that-you-built)
at `3237c1496bb7566637d2bacf51c67d8c984d4e56` in `upstream`. Copy the
example before switching Linear Algebra to the library revision. The
[module overrides](MODULE.bazel) use the three sibling checkouts.

```sh
git clone https://github.com/alexvresearch/rattle-linear-algebra.git
cp -R rattle-linear-algebra/examples/tiles tiles
git -C rattle-linear-algebra checkout --detach 2a9a45e2219c169dd023e1ae9347308550a724ae
git clone https://github.com/alexvresearch/rattle-parallel.git
git -C rattle-parallel checkout --detach 24a16897bee53d67ac60de0a352b386b34ef285a
git clone https://github.com/alexvresearch/rattle-threads.git
git -C rattle-threads checkout --detach bd2251d98b39586deea26ea69b9833bb96395f0e
cd tiles
bazel build --override_module=rattle="$PWD/../upstream/rattle" \
    //product:product //check:check
timeout 120s ./bazel-bin/check/check
```

Expected output

```text
complete tiled Cholesky matches serial at budgets 1, 2 and 4
Cholesky panels match serial factors at budgets 1, 2 and 4
row tiles match serial dot products at budgets 1, 2 and 4
```

Build `//product:product` explicitly to check the [AnTT contract](product/specs/Lib.antt).
It specifies each tile's offset, shape, arithmetic and errors in the
ordered result. Direct calls to the Threads pool use partial correctness. Their guarantees
apply when the pool returns. They say nothing about termination, worker
availability, speedup or error relative to exact real arithmetic.

The [comparison binary](check/src/main.rt) runs without proof. It checks
tile coverage and compares every cell's bits against an independent serial
loop for sliced, transposed and empty inputs, including cancellation that
makes the summation order observable.
