# Guide

[Installation](install.md) · [API reference](../API.md) · [Roadmap](../ROADMAP.md)

## Choose a method

| You have | Use |
| --- | --- |
| As many equations as unknowns | `Lu` |
| A stored square triangular matrix and a target vector (`main` after `0.2.1`) | `solve_lower` or `solve_upper` |
| A symmetric, positive definite matrix | `Cholesky` |
| More equations than unknowns, with noise | `least_squares` |
| Equations that arrive one by one, or too many for memory | `Triangle` |
| Columns that may depend on each other, or fewer equations than unknowns | `Svd` |
| A symmetric matrix, and you want its main directions | `Eigen` |

`Cholesky::new` and `Eigen::new` use the diagonal and the cells below it.
If you fill both halves of the matrix, check that they agree. Neither
method reports a mismatch.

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

Each call reads the diagonal and its own side of the matrix. The other
side can even contain NaN. For a Cholesky factor use `Cholesky::solve`.
For least squares one equation at a time use `Triangle`. The [API
reference](../API.md#triangular-systems) lists the checks in order.

## Solve more than once

Factoring takes most of the time. Keep the factor and call `solve` for each
target, or put the targets in the columns of a matrix and call `solve_matrix`.

```rust
let factor = Lu::new(&matrix)?;
let monday = factor.solve(&first)?;
let tuesday = factor.solve(&second)?;
```

You rarely need the inverse. `solve` does less work and rounds less often.

## Judge an answer

Each floating-point operation rounds to `f64`. A matrix that is close to singular
can turn small errors into large ones. Check each entry with `is_finite()`
first. The [square system solvers](../API.md#square-systems) can return
infinity or NaN without an error.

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

## Read eigenvectors

Column `j` of `vectors()` belongs to `values()[j]`. The smallest value comes
first, so the main direction is the last column. The sign of a column carries
no meaning. The [example](../examples/axes.rt) picks one to print.

## Call the library from proved code

Depend on `@rattle_linear_algebra//:linear_algebra` as usual. The contracts are
in the source next to each function, and the terms they use are in each crate's
`specs` folder. To name those terms, also depend on that crate, such as
`@rattle_linear_algebra//matrices`.
