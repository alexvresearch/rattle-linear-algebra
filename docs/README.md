# Guide

[Installation](install.md) · [API reference](../API.md) · [Roadmap](../ROADMAP.md)

## Choose a method

| You have | Use |
| --- | --- |
| As many equations as unknowns | `Lu` |
| The same, and the matrix is a covariance, a kernel or another symmetric, positive definite one | `Cholesky` |
| More equations than unknowns, with noise | `least_squares` |
| Equations that arrive one by one, or too many for memory | `Triangle` |
| Columns that may depend on each other, or fewer equations than unknowns | `Svd` |
| A symmetric matrix, and you want its main directions | `Eigen` |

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

Every step rounds to 64 bits. A matrix that is close to singular can turn
those small errors into large ones. Put the answer back into the equations to
see how well it fits.

```rust
let mut miss = matrix.apply(&answer)?;
let mut i = 0usize;
while i < miss.len() {
    miss[i] -= target[i];
    i += 1;
}
println!("{}", norm(&miss) / norm(&target));
```

A result near `1e-16` is as good as it gets. If it is much larger, look at the
units of your columns or at columns that nearly repeat each other.

## Handle columns that depend on each other

`least_squares` returns `Singular` when one column is a combination of others,
since many answers fit equally well. `Svd` picks the shortest of them. The
[example](../examples/overlap.rt) has the same temperature in two units.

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
