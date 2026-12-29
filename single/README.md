# Single-precision products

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
  requires enough memory. Solves are outside this pilot.

## Check the pilot

From the repository root, with the full upstream checkout at the path
in [the installation guide](../docs/install.md#use-a-compiler-that-you-built),
check the library contracts separately from the runtime fixtures.

```sh
bazel build --override_module=rattle="$RATTLE_SOURCE/rattle" //single:single
./run single/tests/main.rt > single-output.txt
python3 single/tests/oracle.py < single-output.txt
```

The [integer oracle](tests/oracle.py) decodes finite input words in units of
2⁻¹⁴⁹. It uses exact products and rounds each intermediate to 24 significant
bits, respecting subnormal spacing. It checks nine two-term dot products
including cancellation, halfway cases, underflow and overflow. The
[runtime tests](tests/main.rt) also exercise a rectangular product, signed
zero, conversion, empty extents and shape errors.
