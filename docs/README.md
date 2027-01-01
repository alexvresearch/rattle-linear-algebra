# Guide

[Installation](install.md) · [API reference](../API.md) · [Roadmap](../ROADMAP.md)

## Choose a method

| You have | Use |
| --- | --- |
| Complex signal columns to compare (unreleased) | [`ComplexMatrix`](#compare-complex-signals) |
| Two matrix views and a Threads pool | [Multiply in row tiles](../examples/tiles/README.md) (optional example on `main`) |
| A square complex system with one or more loads (unreleased) | [`ComplexLu`](#solve-a-complex-network), one or more columns per solve |
| As many equations as unknowns | `Lu` |
| Several diagonals on either side or a need for row swaps in a band (`main` after `0.2.1`) | [`BandLu`](../API.md#general-bands) |
| Three adjacent diagonals where a row exchange may be needed (`main` after `0.2.1`) | [`BandLu::from_tridiagonal`](../API.md#pivoted-tridiagonal-systems) |
| Three adjacent diagonals and no need for row swaps (`main` after `0.2.1`) | `TridiagonalLu` |
| A dense triangular system (`main` after `0.2.1`) | `solve_lower` or `solve_upper` for a vector, `solve_lower_matrix` or `solve_upper_matrix` for several columns |
| A triangular band with one or more target columns (`main` after `0.2.1`) | `solve_lower_band` or `solve_upper_band` |
| A symmetric, positive definite matrix | `Cholesky` |
| More equations than unknowns, with noise | `least_squares` |
| Several responses against the same design (`main` after `0.2.1`) | `Qr` |
| Several responses and a design that arrives in batches (`main` after `0.2.1`) | [`BlockedQr`](#reuse-a-fit-as-blocks-arrive) |
| Equations that arrive one by one, or too many for memory | `Triangle` |
| Columns that may depend on each other, or fewer equations than unknowns | `Svd` |
| A matrix already in standard real Schur form (`main` after `0.2.1`) | [`schur_values`](../API.md#real-schur-eigenvalues) |
| A real square matrix, and you want its eigenvalues with an orthogonal basis (`main` after `0.2.1`) | [`Schur`](../API.md#real-schur-form) |
| A real square matrix to reduce to upper Hessenberg form (`main` after `0.2.1`) | [`Hessenberg`](../API.md#hessenberg-reduction) |
| A symmetric matrix, and you want its main directions | `Eigen` |
| A symmetric positive semidefinite matrix whose square root you need (`main` after `0.2.1`) | [`symmetric_sqrt`](../API.md#symmetric-square-root) |
| A small change from identity with positive real eigenvalues, and you want its logarithm (unreleased) | [`Schur::triangular_log`](../API.md#logarithm-near-the-identity) |
| A 2 × 2 update with a conjugate pair (unreleased) | [`Schur::sqrt_2x2`](../API.md#square-root-at-order-two) |
| A nonsymmetric matrix with positive real eigenvalues (unreleased) | [`Schur::triangular_sqrt`](#split-a-linear-update-into-two-steps) |

`Cholesky::new`, `Eigen::new` and `symmetric_sqrt` use the diagonal and the
cells below it. If you fill both halves of the matrix, check that they
agree. These functions ignore the upper triangle.

## Compare complex signals

Unreleased. Suppose each column of X is a signal and each row is a sample.
To measure the overlap of each pair, form the Gram matrix XᴴX. The adjoint
on the left conjugates the first signal in each inner product. Its diagonal
entries are the sums of squared magnitudes of the individual signals.

```rust
use linear_algebra::{ComplexMatrix, Matrix};

fn main() {
    let real = Matrix::new(2, 3, vec![1., 0., 4., 2., -5., 0.]).unwrap();
    let imag = Matrix::new(2, 3, vec![2., -3., -1., -1., 3., 2.]).unwrap();
    let x = ComplexMatrix::new(real, imag).unwrap();
    let h = x.adjoint().unwrap();
    let gram = h.multiply(&x).unwrap();
    assert_eq!(gram.real().get(0, 0), Some(10.0));
    assert_eq!(gram.real().get(0, 1), Some(-19.0));
    assert_eq!(gram.imag().get(0, 1), Some(-2.0));
    assert_eq!(gram.imag().get(1, 0), Some(2.0));
}
```

The first two signals have inner product −19 − 2i. Reversing their order
gives its complex conjugate. For a general product use `x.multiply(&y)`
directly. To take the adjoint of a product, reverse the factor order,
(XY)ᴴ = YᴴXᴴ. See the [arithmetic and error rules](../API.md#complex-matrices).

### Check against NumPy

From the repository root, run the [example](../examples/complex.rt) and
pass its standard output to the [checker](../benches/complex.py). Python
with NumPy is needed only for the comparison. Keep compiler diagnostics
on standard error.

```sh
./run examples/complex.rt > complex.txt && python3 benches/complex.py < complex.txt
```

The checker compares all entries and dimensions with NumPy `complex128`.
These small integer inputs give exact results for all three matrices.

```text
adjoint Frobenius residual 0.0
product Frobenius residual 0.0
gram Frobenius residual 0.0
```

Other inputs can round differently because the two implementations may
combine terms in different orders.

## Solve a complex network

Unreleased. The [three-node AC example](../examples/complex_lu.rt) uses
the same admittance matrix for two sets of injected currents. Factor the
matrix once with `ComplexLu::new(&network)`. For each current column,
call `lu.solve(&currents)` to get the node voltages. Multiply the voltages
by the original network matrix to check that they reproduce the currents.

To solve both loads together, put the two current vectors in the columns
of a 3 × 2 complex matrix and call `lu.solve_matrix(&currents)`. Column j
of the result gives the voltages for load j. The [batch test](../tests/complex_many.rt)
checks each real and imaginary component of the voltages and reconstructed
currents to within 1e-12.

The example also solves a system whose first pivot is purely imaginary.
Its row order is `[2, 1, 0]`. Other solvers can choose different rows
because they use a different [pivot score](../API.md#complex-lu).

To check both systems against NumPy, run these commands from the repository
root. The [checker](../benches/complex_lu.py) reconstructs both triangular
factors, checks the permuted factorization and compares each voltage column
with `numpy.linalg.solve`. It reports scaled residuals for both loads.

```sh
./run examples/complex_lu.rt > complex_lu.txt && python3 benches/complex_lu.py < complex_lu.txt
```

## Solve a tridiagonal system

At equilibrium, each interior point on a uniform rod with insulated sides
has the mean temperature of its two neighbours. For three equally spaced
interior points and ends held at 0 and 80 degrees, the equations are
`2a - b = 0`, `-a + 2b - c = 0` and `-b + 2c = 80`. Keep just the
three diagonals. Changing the endpoints changes only the target.

```rust
let side = [-1.0, -1.0];
let rod = TridiagonalLu::new(&side, &[2.0, 2.0, 2.0], &side).unwrap();
let morning = rod.solve(&[0.0, 0.0, 80.0]).unwrap();
let evening = rod.solve(&[60.0, 0.0, 20.0]).unwrap();
```

The interior temperatures are 20, 40 and 60 degrees in the morning,
then 50, 40 and 30 in the evening. Run the [example](../examples/tridiagonal.rt)
with `./run examples/tridiagonal.rt` on `main`. The [pivot checks](../API.md#tridiagonal-systems)
allow negative pivots but stop on zero because the method never swaps rows.

### When the first diagonal entry is zero

Consider the equations `2y = a`, `3x + y + 4z = b` and `6y + z = c`.
The first equation has no `x` term. Pivoting brings the second equation
to the top and preserves the coefficient of `z` in the second superdiagonal.

```rust
let system = BandLu::from_tridiagonal(&[3., 6.], &[0., 1., 1.], &[2., 4.]).unwrap();
let loads = Matrix::new(3, 2, vec![4., 6., 17., 8., 15., 20.]).unwrap();
let answers = system.solve(&loads).unwrap();
```

The columns give `(1, 2, 3)` and `(-1, 3, 2)`. Run
[`./run examples/pivoted.rt`](../examples/pivoted.rt) to inspect the swaps
and solve a revised load with the same factors.

## Solve a banded system

On a plate, each interior point has four neighbours. Number six points
in three rows of two. A horizontal step changes the index by one and a
vertical step by two. Store each equation in five slots with the diagonal
in slot two. On each edge, add the prescribed temperatures to the target.

```rust
let plate = BandLu::new(&grid, 2).unwrap();
let degrees = plate.solve(&edges).unwrap();
```

Each column of `edges` gives a different set of boundary conditions.
Run the [plate example](../examples/plate.rt) with `./run examples/plate.rt`
on `main`. The [storage layout](../API.md#general-bands) also covers
different numbers of diagonals above and below the main diagonal.

## Solve a triangular system

Suppose a shop has shipped 12 orders by the end of week one, 31 by the
end of week two and 46 by the end of week three. How many went out each
week? The first row counts one week, the second adds two and the last
adds all three.

```rust
let sums = Matrix::new(3, 3, vec![
    1., 0., 0.,
    1., 1., 0.,
    1., 1., 1.,
]).unwrap();
let weekly = solve_lower(&sums, &[12., 31., 46.]).unwrap();
```

The result is 12, 19 and 15 orders. If you have the totals **from** each
week to the end, use `solve_upper(&sums.transpose(), &[46., 34., 15.])`
to recover the same counts. Run [both solves](../examples/triangular.rt)
with `./run examples/triangular.rt` on `main`.

For several shops, put a shop in each target column. On `main` after
`0.2.1`, the same [example](../examples/triangular.rt) solves both columns
with the dense matrix you already have.

```rust
let through = Matrix::new(3, 2, vec![12., 1., 31., 6., 46., 9.]).unwrap();
let shops = solve_lower_matrix(&sums, &through).unwrap();
```

The second shop took 1, 5 and 3 orders. For totals measured from each
week to the end, use `solve_upper_matrix`. For a shorter rolling window,
you can [pack just the diagonals it spans](../API.md#triangular-bands).

Each call reads the diagonal and its own side of the matrix. The other
side can even contain NaN. For a Cholesky factor use `Cholesky::solve`.
For least squares one equation at a time use `Triangle`. The [API
reference](../API.md#triangular-systems) lists the checks in order.

## Recover daily orders from rolling totals

Two shops report orders over the last three days. Each row of the target
holds both shops' totals for a day. For the first two days they count only
days since opening. Each equation adds today's count and up to two earlier
counts, so store just three coefficients per row.

```rust
let window = Matrix::new(5, 3, vec![1.; 15]).unwrap();
let ending = Matrix::new(5, 2, vec![4., 1., 11., 4., 16., 6., 20., 9., 19., 7.]).unwrap();
let orders = solve_lower_band(&window, &ending).unwrap();
```

The first shop took 4, 7, 5, 8 and 6 orders. The second took 1, 3, 2, 4
and 1. If the report starts its window on each day, use `solve_upper_band`.
Run [both directions](../examples/rolling.rt) with `./run examples/rolling.rt`
on `main`. See the [storage layout](../API.md#triangular-bands) for bands
with unequal coefficients.

## Solve more than once

Factoring takes most of the time. Keep the factor and call `solve` for each
target, or put the targets in the columns of a matrix and call `solve_matrix`.

```rust
let factor = Lu::new(&matrix)?;
let monday = factor.solve(&first)?;
let tuesday = factor.solve(&second)?;
```

On `main` after 0.2.1, switch to `solve_finite` and `solve_matrix_finite`
to catch overflow or NaN before using the result. Both report
`Error::NonFinite` if even one result is infinite or NaN.

Run [the production forecast](../examples/forecast.rt) with
`./run examples/forecast.rt`. Each row is an industry and each column is a
month. The example solves for both months together, checks the balance
against demand, then reuses the factor for one revised month.

```text
industry 1: 80.00 32.00
industry 2: 40.00 68.00
revised second month: 60.00 60.00
```

You rarely need the inverse. `solve` does less work and rounds less often.

## Judge an answer

Each floating-point operation rounds to `f64`. A matrix that is close to singular
can turn small errors into large ones. When using the original
[`Lu::solve` or `Lu::solve_matrix`](../API.md#square-systems), check each
entry with `is_finite()` first.

Put the answer back into the equations to see how well it fits.

```rust
let mut miss = matrix.apply(&answer)?;
let mut i = 0usize;
while i < miss.len() {
    miss[i] -= target[i];
    i += 1;
}
let scale = norm(&target);
if scale == 0.0 {
    println!("absolute residual: {}", norm(&miss));
} else {
    println!("relative residual: {}", norm(&miss) / scale);
}
```

A small residual means the answer fits the equations. If two columns
nearly repeat each other, very different answers can fit equally well.

## Handle columns that depend on each other

When one column is a combination of others, many answers fit equally well.
With zero penalty, `least_squares` can return `Singular`. A positive penalty
changes the fit. To keep the original problem and pick the shortest solution,
use `Svd`. The [example](../examples/overlap.rt) has the same temperature in
two units.

```rust
let parts = Svd::new(&matrix)?;
println!("{} of {} columns are independent", parts.rank(), matrix.cols());
let fit = parts.solve(&target)?;
```

Singular values up to `cutoff()` count as zero. The cutoff to start with only
allows for rounding. If your data has noise, a larger one gives a steadier fit:

```rust
let steady = parts.with_cutoff(0.01);
```

Neither call needs a direction for a zero value, so `Svd::new` leaves its
column in `left()` or `right()` at zero. To get a whole orthonormal basis, for
example to compare with NumPy, call `complete`:

```rust
let whole = Svd::new(&matrix)?.complete()?;
```

## Fit one equation at a time

`Triangle` keeps a small table instead of all rows. Each row holds the factors
and then the response. `MaybeNan` marks numbers whose NaN is not told apart.

```rust
use std::num::MaybeNan;

let mut fit = Triangle::new(2, 0, 0.0)?;
let mut rows = 0usize;
for (weight, length) in readings {
    let mut row = [MaybeNan::new(1.0), MaybeNan::new(weight), MaybeNan::new(length)];
    fit.absorb(&mut row);
    rows += 1;
}
let line = fit.solve(rows)?;
```

## Fit several responses to one design

Available on `main` after `0.2.1`. When several response vectors share the
same design matrix, build a `Qr` factor once and call `solve` for each vector.
The [two-probe example](../examples/qr.rt) fits an intercept and a rate of
change for indoor and outdoor readings taken at the same four times.

```rust
let design = Matrix::new(4, 2, vec![
    1.0, 0.0,
    1.0, 1.0,
    1.0, 2.0,
    1.0, 3.0,
]).unwrap();
let factor = Qr::new(&design, 1, 0.0).unwrap();
let indoor = factor.solve(&[19.0, 20.0, 21.0, 22.0]).unwrap();
let outdoor = factor.solve(&[12.0, 11.5, 11.0, 10.5]).unwrap();
```

Run `./run examples/qr.rt`. The indoor temperature rises by 1 degree per
hour and the outdoor temperature falls by 0.5. You can reuse the factor
even after a call to `solve` fails.

Use `least_squares` for a single response or `Triangle` to take in
equations one by one. Choose `Qr` when you can keep the rotations for
every row and column and expect more responses for those same rows.

The first `free` columns are exempt from the penalty. Here the penalty
is zero, so `free` has no effect. With `Qr::new(&design, 1, 2.0)` only
the slope is penalized. A `free` count at least as large as the column
count leaves all columns unpenalized.

Check the result of each solve. A factor can be built successfully and
still give `Singular` during back substitution. See the
[API reference](../API.md#repeated-responses-with-the-same-design) for
the pivot test and error order.

## Reuse a fit as blocks arrive

On `main` after 0.2.1, use [`BlockedQr`](../API.md#blocked-qr) when a
design arrives in batches and you expect to fit more than one response.
The [sensor example](../examples/stream_fit.rt) reads two time points and
then three more. Both batches use an intercept in column zero and elapsed
minutes in column one.

```rust
let mut fit = BlockedQr::new(2, 1, 2.).unwrap();
fit.push(&Matrix::new(2, 2, vec![1., 0., 1., 1.]).unwrap()).unwrap();
fit.push(&Matrix::new(3, 2, vec![1., 2., 1., 3., 1., 4.]).unwrap()).unwrap();
let cold = fit.solve(&[10., 9., 6., 5., 4.]).unwrap();
let warm = fit.solve(&[3., 0., 8., 5., 7.]).unwrap();
```

Run `./run examples/stream_fit.rt`. The slopes are −1.333 and 1.083 degrees
per minute. The second constructor argument exempts the intercept.
The third adds twice the squared slope to the objective, once for the
whole fit. A negative or nonfinite penalty gives `InvalidPenalty`.

You can call `solve` before pushing the second batch. At that point each
response must have two entries. After the push, supply all five in the
original order. Keep column order and units fixed across batches. Drop
each batch after pushing it if you can read it again when needed.

For one response that arrives with the design, [use a triangle](#fit-one-equation-at-a-time)
to keep memory independent of row count. Both reusable factors keep one
rotation slot per input cell, even for a skipped rotation. Blocking
lets you release the original inputs earlier. It adds a descriptor for
each block. See the [storage measurements](../benches/qr-storage.md).

If an unpenalized solve returns `Singular`, decide whether the shortest
solution is appropriate. The example keeps a second, dependent design
and calls `Svd::new(&design)?.solve(&target)` only on that error. With
columns `x` and `2x` and response `3x`, the data determine only
`a + 2b = 3`. The shortest coefficient vector is `(0.6, 1.2)`. Other
pairs give the same predictions. More rows with the same dependence
cannot identify the two effects separately.

This fallback needs the original dense matrix. Reload it if you dropped
the batches. A positive penalty changes the objective, so
plain SVD would solve a different problem in that case.

## Read eigenvectors

Column `j` of `vectors()` belongs to `values()[j]`. The smallest value comes
first, so the main direction is the last column. The sign of a column carries
no meaning. The [example](../examples/axes.rt) picks one to print.

## Split a linear update into two steps

Suppose one update maps `x` to `A x`. To apply the same half-step twice,
compute a matrix `H` such that `H H ≈ A`. For this nonsymmetric example,
import `Matrix` and `Schur` from `linear_algebra` and use the unreleased
[`triangular_sqrt`](../API.md#square-root-from-a-schur-form) method.

```rust
let a = Matrix::new(2, 2, vec![5.0, 3.0, 2.0, 4.0])?;
let form = Schur::new(&a, 120)?;
let half = form.triangular_sqrt()?;
let residual = half.multiply(&half)?.subtract(&a)?;
```

The first row of `half` is approximately `[2.15313621, 0.73892265]`.
Compare the largest absolute entry of `residual` with the scale of `a`.
The [tests](../spectra/tests/main.rt) also compare the entries of `half`
with SciPy reference values.

If `Schur::new` returns `NoConvergence`, try a larger sweep budget.
Once the form exists, the square root uses no more sweeps. Check
`form.t()` if that step fails. A remaining 2 × 2 block gives `Shape`.
With only scalar blocks, any zero or negative diagonal gives
`NotPositive`. Increasing the budget cannot change those checks.

For a two-component oscillation, use `form.sqrt_2x2()?` (unreleased).
The [example](../examples/schur_pair.rt) starts with rows [−3, −8] and
[2, −3]. The eigenvalues −3 ± 4i lie off the negative real axis. The
principal half step has rows [1, −4] and [1, 1]. Applying it twice
recovers the original update. For a pair coupled to one positive scalar,
use [`form.sqrt_3x3()?`](../API.md#square-root-at-order-three) in either
block order. Both methods can return `NoConvergence` when the diagonal
of the pair root is subnormal. Extra Schur sweeps cannot recover the
precision lost in that division.

With NumPy and SciPy installed, compare five such roots and their squares
using the [checker](../benches/schur_pair.py) from the repository root.

```sh
./run examples/schur_pair.rt > pairs.txt && python3 benches/schur_pair.py < pairs.txt
```

## Generate correlated sensor errors

Start with two independent signals of unit variance. To give the sensor
errors variances 5 and 10 and covariance 5, multiply each pair of signals
by the square root of the target covariance matrix.

```rust
let covariance = Matrix::new(2, 2, vec![5.0, 5.0, 5.0, 10.0])?;
let gain = symmetric_sqrt(&covariance)?;
let errors = gain.apply(&[1.0, -1.0])?;
```

This pair gives errors of 1 and −2 up to rounding. The
[complete example](../examples/covariance.rt) also checks the covariance
by multiplying the gain by its transpose.

## Call the library from proved code

Depend on `@rattle_linear_algebra//:linear_algebra` as usual. The contracts are
in the source next to each function, and the terms they use are in each crate's
`specs` folder. To name those terms, also depend on that crate, such as
`@rattle_linear_algebra//matrices`.
