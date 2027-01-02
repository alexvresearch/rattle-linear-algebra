# Roadmap

[LAPACK](https://www.netlib.org/lapack/) and
[nalgebra](https://docs.rs/nalgebra) are the reference for what a complete
library covers.

## Available on main

The [timings](benches/README.md) compare 500 × 500 matrices on one core
under Rosetta on an Apple M4 Pro.

| Area | Supported today | Limits |
| --- | --- | --- |
| Matrices | Dense `f64` matrices, products, sums, trace, norms and [read-only views](API.md#matrix-views) | One thread. Views support vector and matrix products and [single-response fits](examples/fit_view.rt). Reusable QR takes a dense matrix or [blocks of rows](API.md#blocked-qr). |
| [Polynomial, distance and population matrices](API.md#polynomial-distance-and-population-matrices) | Ordinary and Fiedler companions, pairwise absolute differences and Leslie matrices | Dense storage for real data. Nonfinite inputs and results are rejected. |
| [Transform matrices](API.md#transform-matrices) | Sylvester Hadamard, full and reduced Helmert, and forward DFT with three scales | Dense storage. Hadamard orders must be positive powers of two. |
| Systems | LU with row swaps and [optional finite result checks](API.md#square-systems), an [expert solve](API.md#expert-solve) with error estimates, Cholesky, inverse, determinant | LU uses six-column panels. The expert solve forms the full inverse and does not equilibrate. The [production forecast](benches/workload-tuning.md) still runs faster in SciPy. |
| [General bands](API.md#general-bands) | Reusable pivoted LU for native rows or [SciPy band tables](API.md#import-a-scipy-band-table) with optional whole-table finite checks and multiple target columns | The upper factor reserves room for fill from row swaps. |
| [Tridiagonal systems](API.md#tridiagonal-systems) | Thomas elimination or [pivoted LU from three slices](API.md#pivoted-tridiagonal-systems) | Pivoting exchanges adjacent rows only. Use a one-column target matrix for a single pivoted solve. |
| [Triangular systems](docs/README.md#solve-a-triangular-system) | Solve one or more target columns with dense triangles or [compact bands](API.md#triangular-bands) | Every row of a compact table has the same width, with padding at the edges. |
| Least squares | With or without a penalty, all at once, one equation at a time, or reused across responses with [`Qr`](docs/README.md#fit-several-responses-to-one-design) and [`BlockedQr`](docs/README.md#reuse-a-fit-as-blocks-arrive) | Without a penalty, dependent columns can give `Singular`. Use `Svd` for the shortest solution. Both QR factors store `m * n` rotation slots alongside the triangle. |
| [Column-pivoted QR](API.md#column-pivoted-qr) | `A[:,p] ≈ Q R` for any shape, to look at numerical rank | Forms the square `Q`. No rank threshold, blocking or pivoted solve. |
| [Principal angles](API.md#principal-angles) | Descending angles in radians between real column spaces | Both ranks use the default SVD cutoff. Tiny angles are sensitive to projection rounding. |
| [Range and null space](API.md#singular-values) | Orthonormal columns from the current SVD cutoff, including extra right null directions for wide matrices | Completing the right basis can take quadratic storage and cubic work. |
| Singular values | [Values and rank without vectors](API.md#singular-values), or full factors for condition number and pseudo-inverse | The [500 × 500 comparison](benches/README.md) took 4.0 times as long as NumPy. The [rectangular speedup](benches/rectangular.md) applies to some tall and wide inputs. |
| [Hessenberg reduction](API.md#hessenberg-reduction) | Upper Hessenberg form and the orthogonal change of basis for any real square matrix | Stores both factors as dense matrices. |
| [Bounded nonsymmetric eigenvalues](API.md#bounded-nonsymmetric-eigenvalues) | Real and complex roots by single- or double-shift QR with a caller-supplied sweep cap | Single shifts can stall. |
| [Real Sylvester equation](API.md#real-sylvester-equation) | Solve `A X + X B = C` for rectangular X using real Schur blocks | Near cancellation can amplify rounding. No complex input or condition estimate yet. |
| [Real Schur form](API.md#real-schur-form) | `A ≈ Z T Zᵀ` for a real square matrix, with an orthogonal basis and standard 2 × 2 blocks | No block reordering yet. |
| [Nonsymmetric eigenvectors](API.md#nonsymmetric-eigenvectors) | Normalized left and right columns in real Schur order, including conjugate pairs | Requires separated roots. No repeated or defective spectra or condition estimates. |
| [Isolated Hessenberg blocks](API.md#isolated-hessenberg-blocks) | Real or complex eigenvalues of arbitrary isolated 1 × 1 and 2 × 2 blocks | Larger active blocks return `NoConvergence`. |
| [Real Schur eigenvalues](API.md#real-schur-eigenvalues) | Real values and conjugate pairs in block order | Requires a matrix already in standard real Schur form. |
| [Symmetric definite eigenproblems](API.md#symmetric-definite-eigenproblems) | All three real forms with ordered values and metric-normalized columns | Requires positive definite B. Index and value subsets use the full decomposition. |
| Eigenvalues | [Symmetric matrices](API.md#eigenvalues), with optional vectors or a value interval | Interval queries still compute the full spectrum. This took 3.4 times as long as NumPy. |
| [Real matrix exponential](API.md#real-matrix-exponential) | Scaling, a degree-three Padé solve and squaring | At most 32 halvings to reach a computed Frobenius norm of 1/64 or less. |
| [Matrix square roots](API.md#symmetric-square-root) | Principal root of a real symmetric positive semidefinite matrix | Rejects any negative computed eigenvalue, including small negatives from rounding. |

## Later

- Larger blocks and multiple threads for matrix products and factorizations.
- Reorder real Schur blocks and estimate eigenvector conditioning.
- 32-bit floats and complex numbers.
