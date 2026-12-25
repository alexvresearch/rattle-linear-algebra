# Roadmap

[LAPACK](https://www.netlib.org/lapack/) and
[nalgebra](https://docs.rs/nalgebra) are the reference for what a complete
library covers.

## Available on main

| Area | Supported today | Limits |
| --- | --- | --- |
| Matrices | Dense `f64` matrices, products, sums, trace, norms | One thread. No views of a part of a matrix |
| Systems | LU with row swaps, Cholesky, inverse, determinant | Not split into blocks, so large sizes make poor use of the cache |
| Least squares | With or without a penalty, whole or one equation at a time | Refuses columns that depend on each other |
| Eigenvalues | Symmetric matrices | Jacobi's method is slow beyond a few hundred rows |

## Next

- Faster eigenvalues: reduce to three diagonals first, then iterate on those.
- Singular values, and with them rank, pseudo-inverse and least squares for
  columns that depend on each other.
- QR factors.

## Later

- Products and factors in blocks, and on several threads.
- Eigenvalues of matrices that are not symmetric.
- Triangular and banded matrices.
- 32-bit floats and complex numbers.
