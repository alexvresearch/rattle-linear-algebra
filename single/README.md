# Single-precision products and triangular solves

This pilot is a separate Bazel target, `@rattle_linear_algebra//single:single`.
Use the [local Bazel setup](../docs/install.md#import-the-bazel-library)
with a checkout containing this directory. Import `single::Matrix` for
binary32 storage. The default `linear_algebra::Matrix` still uses binary64.

```rust
use single::{Error, Matrix, narrow};

fn example() -> Result<Matrix, Error> {
    let Some(gain) = narrow(1.25) else { return Err(Error::NonFinite); };
    let weights = Matrix::new(1, 2, vec![gain, 0.5])?;
    let readings = Matrix::new(2, 1, vec![4.0, 6.0])?;
    weights.multiply(&readings)
}
```

- `narrow(value: f64)` rounds to the nearest binary32 value, breaking ties
  to even. It returns `None` for NaN, infinity or an overflow to infinity.
  A tiny negative input may round to negative zero.
- `Matrix::new(rows, cols, values)` takes a row-major `Vec<f32>`. It checks
  the cell count and accepts all binary32 bit patterns. Use `rows()`,
  `cols()` and `data()` to inspect the result.
- `multiply(&right)` starts each cell at positive zero. In increasing inner
  index order it rounds the product to binary32 and then rounds the sum
  to binary32. For example, summing 16777216, 1 and −16777216 in this
  order yields zero. A zero inner dimension gives all positive zeros.
  The product can contain infinities and NaNs. The arithmetic contract
  treats all NaNs alike.
- `Error::Shape` covers inconsistent storage lengths, incompatible inner
  dimensions and cell counts that overflow `usize`. Allocation still
  requires enough memory.

## Solve a triangular system

Use `single::solve_lower(&matrix, &target)` for forward substitution or
`single::solve_upper(&matrix, &target)` for back substitution. Each takes
a square matrix and a slice of `f32` and returns `Result<Vec<f32>, Error>`.
The other triangle is ignored even if it contains NaNs. The empty system
with an empty target gives an empty vector.

1. A nonsquare matrix or wrong target length gives `Error::Shape`.
2. Both solvers scan the diagonal from the first row to the last before
   any substitution. The first nonfinite pivot gives `Error::NonFinite`
   and either signed zero gives `Error::Singular`. Every finite nonzero
   pivot is accepted, including subnormals.
3. For each row start with the target value. Visit the already solved
   columns in increasing order, rounding each multiplication, subtraction
   and final division to binary32. A nonfinite output entry gives
   `Error::NonFinite`. A finite result can still be inaccurate.

These functions assume the supplied triangle is the system to solve.
They perform no pivoting or factorization of a general dense matrix.

## Check the pilot

From the repository root, with the full upstream checkout at the path
in [the installation guide](../docs/install.md#use-a-compiler-that-you-built),
check the library contracts separately from the runtime fixtures.

```sh
bazel build --override_module=rattle="$RATTLE_SOURCE/rattle" //single:single
./run single/tests/main.rt > single-output.txt
python3 single/tests/oracle.py < single-output.txt
./run single/tests/solve.rt > solve-output.txt
python3 single/tests/solve_oracle.py < solve-output.txt
```

The [integer oracle](tests/oracle.py) decodes finite input words in units of
2⁻¹⁴⁹. It uses exact products and rounds each intermediate to 24 significant
bits, respecting subnormal spacing. It checks nine two-term dot products
including cancellation, halfway cases, underflow and overflow. The
[runtime tests](tests/main.rt) also exercise a rectangular product, signed
zero, conversion, empty extents and shape errors.

The [triangular fixtures](tests/solve.rt) exercise both directions, error
priority, overflow, cancellation and subnormal pivots. The [rational
oracle](tests/solve_oracle.py) independently rounds each operation and
checks every returned word, including the sign of zero.
