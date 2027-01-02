# API reference

Import from `linear_algebra`. Each function's [contract](CONTRIBUTING.md#proof-coverage)
is in the source next to it. Cells are `f64` and are stored row by row. Rows
and columns count from zero.

On main, the optional [single-precision pilot](single/README.md) provides
`single::Matrix` for products with binary32 storage and accumulation.

## Choose a version

The table compares v0.2.1 with the current main branch.
For the release see the [v0.2.1 reference](https://github.com/alexvresearch/rattle-linear-algebra/blob/v0.2.1/API.md).
These are the public names in [`src/lib.rt`](src/lib.rt). Import them
from `linear_algebra`. Main includes all the v0.2.1 names.

| Available from | Task | Imports |
| --- | --- | --- |
| v0.2.1 | [Matrices](#matrix) and [errors](#errors) | `Matrix`, `dot`, `norm`, `Error` |
| v0.2.1 | [Square systems](#square-systems) | `Lu`, `determinant`, `Cholesky` |
| v0.2.1 | [Least squares](#least-squares) and decompositions | `least_squares`, `Triangle`, `Svd`, `Eigen` |
| Unreleased | [Polynomial, distance and population matrices](#polynomial-distance-and-population-matrices) | `Matrix` |
| Unreleased | [Transform matrices](#transform-matrices) | `Matrix`, `ComplexMatrix`, `DftScale` |
| Unreleased | [Complex products and adjoints](#complex-matrices) | `ComplexMatrix` |
| Unreleased | [Expert solve](#expert-solve) | `solve_expert` |
| Unreleased | [Complete pivoting](#complete-pivoting) | `FullPivLu` |
| Unreleased | [Column-pivoted QR](#column-pivoted-qr) | `PivotedQr` |
| Unreleased | [Symmetric Toeplitz systems](#symmetric-toeplitz-systems) | `solve_toeplitz` |
| Unreleased | [Matrix structure](#matrix-structure) | `bandwidth`, `issymmetric`, `ishermitian`, `issymmetric_tol`, `ishermitian_tol`, `ComplexMatrix` |
| Unreleased | [Hermitian Cholesky](#hermitian-cholesky) | `ComplexMatrix::cholesky` |
| Unreleased | [Complex square systems](#complex-lu) | `ComplexLu` |
| main | [Views](#matrix-views) and [repeated fits](#repeated-responses-with-the-same-design) | `MatrixView`, `Qr` |
| main | [Add design rows in blocks](#blocked-qr) | `BlockedQr` |
| main | [Tridiagonal](#tridiagonal-systems) and [banded](#general-bands) systems | `TridiagonalLu`, `BandLu`, `pack_scipy_banded` |
| main | [Dense triangles](#triangular-systems) | `solve_lower`, `solve_upper`, `solve_lower_matrix`, `solve_upper_matrix` |
| main | [Triangular bands](#triangular-bands) | `pack_lower_band`, `pack_upper_band`, `solve_lower_band`, `solve_upper_band` |
| main | [Singular values](#singular-values) and [symmetric spectra](#eigenvalues) | `SingularValues`, `symmetric_values`, `symmetric_values_in`, `symmetric_sqrt` |
| main | [Nonsymmetric spectra](#hessenberg-reduction) | `Hessenberg`, `Schur`, `hessenberg_values`, `schur_values` |
| Unreleased | [Symmetric definite eigenproblems](#symmetric-definite-eigenproblems) | `DefiniteEigen`, `DefiniteSubset` |
| Unreleased | [Nonsymmetric eigenvectors](#nonsymmetric-eigenvectors) | `NonsymmetricEigen` |
| Unreleased | [Real Sylvester equation](#real-sylvester-equation) | `solve_sylvester` |
| Unreleased | [Square root from a Schur form](#square-root-from-a-schur-form), [order two](#square-root-at-order-two) and [order three](#square-root-at-order-three) | `Schur` |
| Unreleased | [Logarithm near the identity](#logarithm-near-the-identity) | `Schur` |
| Unreleased | [Two-state logarithm](#two-state-logarithm) | `Schur::log_2x2` |
| Unreleased | [Three-state logarithm](#three-state-logarithm) | `Schur::log_3x3` |
| main | [Real matrix exponential](#real-matrix-exponential) | `matrix_exp` |

A shared type can gain methods on main. For example, both versions have
`Lu::solve` and `Lu::solve_matrix`. Only main has `Lu::solve_finite` and
`Lu::solve_matrix_finite`. The [external circuit](docs/install.md#call-the-library-from-proved-code)
uses the shared API.

## Matrix

| Call | Result |
| --- | --- |
| `Matrix::new(rows, cols, values)` | A matrix from its cells, row after row. `Shape` if their number is not `rows * cols`. |
| `Matrix::identity(size)` | Ones on the diagonal and zeros elsewhere. `Shape` if the number of cells overflows. |
| `rows()`, `cols()` | The size. |
| `data()` | All cells as one slice, row after row. |
| `get(row, col)` | One cell, or `None` outside the matrix. |
| `row(i)` | One row as a slice. `i` has to be less than `rows()`. |
| `transpose()` | Rows and columns swapped. |
| `add(&other)`, `subtract(&other)` | Cell by cell. `Shape` if the sizes differ. |
| `scale(by)` | Each cell times one number. |
| `multiply(&other)` | The matrix product. `Shape` if `self.cols() != other.rows()`. |
| `apply(&vector)` | The matrix times a column. `Shape` if the length is not `cols()`. |
| `trace()` | The sum of the diagonal. `Shape` if the matrix is not square. |
| `norm()` | The Frobenius norm: the root of the sum of all squares. |

`row` has a condition instead of an error. Proved code has to show that the
row exists. Without proofs nothing checks it.

Two functions work on slices. `dot(a, b)` adds the products from left to right
and returns `Shape` if the lengths differ. `norm(values)` is the Euclidean
length. Both can overflow for very large numbers.

## Polynomial, distance and population matrices

These [constructors](tests/models.rt) take `&[f64]` slices and return
`Result<Matrix, Error>`. Each result is dense and square.

| Call | Result |
| --- | --- |
| `Matrix::companion(a)` | For a degree-`n` polynomial, row zero contains `-a[j + 1] / a[0]` and the first subdiagonal contains ones. Requires at least two coefficients. |
| `Matrix::fiedler_companion(a)` | A pentadiagonal companion of the same order. Empty input and nonzero constants give a 0 × 0 matrix. |
| `Matrix::fiedler(a)` | The absolute difference between `a[i]` and `a[j]` at row `i`, column `j`. Empty input gives a 0 × 0 matrix. |
| `Matrix::leslie(f, s)` | Fecundities `f` in row zero and survival coefficients `s` on the first subdiagonal. Requires at least two age classes and exactly one fewer survival coefficient. |

Both companions take coefficients in descending powers. For example,
`[1., -3., 2.]` represents x² − 3x + 2. Both forms give rows
`[3., -2.]` and `[1., 0.]`, with eigenvalues 1 and 2. At larger orders
the Fiedler layout keeps the nonzeros within two places of the diagonal.
For `[2., -4., 6., -8., 10.]` its rows are

```text
 2  -3   1   0
 1   0   0   0
 0   4   0  -5
 0   1   0   0
```

For a Leslie matrix, `apply` maps a column of age counts to counts in the
next period. Signed coefficients are allowed. The constructor leaves
biological constraints such as survival between zero and one to the caller.

A zero leading coefficient, invalid lengths or an order of 2³⁰ or larger
give `Error::Shape`. All four constructors reject nonfinite inputs and
nonfinite results with `Error::NonFinite`. Even finite coefficients can
overflow during division or subtraction. The contracts specify the
rounded entries and their positions. They make no numerical guarantees
about roots computed from a companion.

Two edge cases differ from SciPy 1.18.1's
[`fiedler_companion`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.fiedler_companion.html).
For an empty slice Rattle returns a 0 × 0 matrix, while SciPy returns a
one-dimensional empty array. For `[-0.0, 5.0]` Rattle rejects the zero
leading coefficient with `Error::Shape`. SciPy returns a 1 × 1 matrix
containing positive infinity.

## Transform matrices

These [constructors](tests/transforms.rt) return dense matrices.

| Call | Result |
| --- | --- |
| `Matrix::hadamard(n)` | Sylvester matrix of order `n`. Its entries are ±1 and its rows have squared length `n`. The order must be a positive power of two. |
| `Matrix::helmert(n, true)` | An orthonormal basis for positive `n`. The first row is constant at 1/√n. Row `k > 0` starts with `k` ones followed by `-k` and zeros, all divided by √(k(k+1)). |
| `Matrix::helmert(n, false)` | The same contrasts with the first row removed. At order one the result has zero rows and one column. |
| `ComplexMatrix::dft(n, scale)` | Forward Fourier matrix with entry exp(−2πi·row·col/n) divided by the selected scale. Order zero returns an empty 0 × 0 matrix. |

Choose `DftScale::Unscaled`, `DftScale::SqrtN` or `DftScale::N` to divide by
1, √n or n. The implementation reduces the index product modulo n before
converting to floating point. The DFT checks both planes for nonfinite
results and returns `Error::NonFinite` on failure.

Invalid orders and orders of 2³⁰ or larger return `Error::Shape`. That
limit keeps a square plane of eight-byte cells within the signed 64-bit
byte range. Available memory can impose a much lower limit. Each plane
uses quadratic storage.

## Complex matrices

Unreleased. `ComplexMatrix` owns two dense `Matrix` values of the same
shape. Each entry is the corresponding real value plus *i* times the
imaginary value. See [Compare complex signals](docs/README.md#compare-complex-signals)
for a complete Gram matrix example.

| Call | Result |
| --- | --- |
| `ComplexMatrix::new(real, imag)` | Takes ownership of both parts. Checks dimensions first (`Error::Shape`), then rejects any infinity or NaN (`Error::NonFinite`). |
| `z.real()`, `z.imag()` | Borrow the corresponding `&Matrix`. Read the dimensions with `z.real().rows()` and `z.real().cols()`. |
| `z.adjoint()` | Returns a new matrix with both parts transposed and the transposed imaginary part multiplied by −1, including a sign change for zero. |
| `z.multiply(&w)` | Returns the ordinary matrix product without conjugating either input. Incompatible inner dimensions or overflow of the output cell count give `Error::Shape`. |

Construction, adjoint and multiplication return `Result<ComplexMatrix, Error>`.
Both result parts must be finite. Empty dimensions are valid. An *m* × 0
matrix times a 0 × *n* matrix gives an *m* × *n* matrix of complex zeros
when the output fits.

For inputs A + iB and C + iD, the implementation forms AC and BD, subtracts
BD from AC, then forms AD and BC and adds them. Each real product uses
`Matrix::multiply` with binary64 sums in increasing inner-index order.
Rounding each real dot product before combining them can change cancellation
and overflow. For example, multiplying the row [10²⁰ + 10²⁰i, 1] by the
column [1 + i, 1] gives real part 0 because 10²⁰ + 1 rounds to 10²⁰ before
the subtraction. Combining each complex term first would give 1.
A nonfinite result in either part returns `Error::NonFinite`.
Use [complex LU](#complex-lu) for square systems.

## Matrix structure

Check the stored entries in both triangles before choosing a solver. The
[caller](tests/structure.rt) checks real and complex examples.

| Real matrix | Complex matrix | Result |
| --- | --- | --- |
| `bandwidth(&a)` | `a.bandwidth()` | `(lower, upper)` as two `usize` values |
| `issymmetric(&a)` | `a.issymmetric()` | Compare with the transpose |
| `ishermitian(&a)` | `a.ishermitian()` | Compare with the conjugate transpose |
| `issymmetric_tol(&a, atol, rtol)` | `a.issymmetric_tol(atol, rtol)` | Compare with the transpose within tolerance |
| `ishermitian_tol(&a, atol, rtol)` | `a.ishermitian_tol(atol, rtol)` | Compare with the conjugate transpose within tolerance |

Bandwidth counts the furthest occupied diagonal on each side. Either
component can make a cell nonzero. Both signs of zero count as zero.
Real NaNs and infinities count as nonzero. An empty matrix gives `(0, 0)`.
Rectangular matrices include all rows and columns, so the row `[0, 0, 3]`
gives `(0, 2)`.

Each comparison returns `Result<bool, Error>`. Rectangular inputs return
`Error::Shape` and the empty square passes. For example, `[[1, i], [-i, 2]]`
has bandwidth `(1, 1)` and is Hermitian. Its transpose differs from it.
Exact Hermitian symmetry requires a real diagonal on complex input.

Two zero tolerances select exact comparison. For real matrices the exact
tests ignore the diagonal. Equal infinities match and off-diagonal NaNs
fail. `ComplexMatrix::new` already rejects nonfinite components.

With either tolerance nonzero, each ordered pair must compare equal or
satisfy `|x - y| <= atol + rtol * |y|` for finite reference entry `y`.
This includes the diagonal, so a real diagonal NaN fails. The bound uses
complex magnitudes and the Hermitian test conjugates `y` first. Supply
nonnegative finite tolerances for ordinary use. The library evaluates
the bound in binary64 without clamping or rejecting tolerance values.

## Hermitian Cholesky

Unreleased. For a Hermitian positive definite matrix A, `a.cholesky()`
returns `Result<ComplexMatrix, Error>`. The factor L has a positive real
diagonal and zeros above it. Reconstruct A up to rounding with
`l.multiply(&l.adjoint().unwrap())`. For example, the
[reconstruction tests](tests/hermitian.rt) factor [[2, i], [−i, 2]].
The lower left entry of L is −i/√2.

The strict lower triangle and the real part of the diagonal define A.
The upper triangle is understood to be the conjugate transpose of the
lower triangle. The method ignores stored values above the diagonal
and any imaginary diagonal components. `ComplexMatrix::new` still
requires finite values in both planes, including those positions.

The factorization visits rows in order. At (i, j) with j ≤ i, subtract
Lᵢₖ times the conjugate of Lⱼₖ for each k from 0 through j − 1. Divide
by Lⱼⱼ below the diagonal. On the diagonal take the positive square
root of the real remainder. Each real operation rounds in binary64.

The 0 × 0 matrix gives an empty factor. A nonsquare input gives
`Error::Shape`. A finite zero or negative pivot gives `Error::NotPositive`.
A nonfinite pivot or factor entry gives `Error::NonFinite`.

## Complex LU

Unreleased. [Solve a complex network](docs/README.md#solve-a-complex-network)
shows how to reuse one factor for several inputs.

| Call | Result |
| --- | --- |
| `ComplexLu::new(&a)` | `Result<ComplexLu, Error>` for a square `ComplexMatrix`. A nonsquare input gives `Error::Shape`. |
| `lu.solve(&b)` | `Result<ComplexMatrix, Error>` for one n × 1 complex column, including 0 × 1 at order zero. Other shapes give `Error::Shape`. A failed solve leaves the factor reusable. |
| `lu.solve_matrix(&b)` | `Result<ComplexMatrix, Error>` for an n × p target. The result has the same shape, including n × 0 and 0 × p. A row mismatch gives `Error::Shape`. A nonfinite step in any column gives `Error::NonFinite` for the entire batch and leaves the factor reusable. |
| `lu.permutation()` | A borrowed `&[usize]`. Entry i gives the original row now at factor row i. |
| `lu.packed_real()`, `lu.packed_imag()` | Borrowed row-major `&[f64]` slices. The strict lower triangle stores L with its unit diagonal implicit. The diagonal and upper triangle store U. |

In each active column, the first remaining row maximizing
`max(abs(real), abs(imag))` wins. For example, 1 and 1 + i tie even though
their Euclidean magnitudes differ. A zero maximum gives `Error::Singular`.
There is no near-zero tolerance. To check the factorization, compare LU
with A reordered by `permutation()`. Pass the original right-hand side
to `solve` or `solve_matrix`. Both apply the permutation internally.

Updates round the complex product components before subtracting them.
Forward substitution visits columns in increasing order and backward
substitution in decreasing order. Division scales both operands by the
denominator's pivot score before using the normalized denominator's
squared magnitude. This avoids squaring large components directly.
Scaling the numerator can still overflow even for a finite quotient,
as in `1e308 / (0.5 + 0.5i)`. A nonfinite entry after an elimination or
substitution step gives `Error::NonFinite`. Tiny components can round to zero.

## Matrix views

On `main` after 0.2.1, use a read-only `MatrixView` to inspect a rectangle
without copying its cells. [The sensor example](examples/window.rt) reads
each sensor across several times.

| Call | Result |
| --- | --- |
| `MatrixView::new(&matrix)` | A view of the entire matrix. |
| `slice(row, col, rows, cols)` | A rectangle starting at the given row and column of this view. Both sizes are counts. |
| `transpose()` | A view with the two axes exchanged. |
| `rows()`, `cols()` | The current dimensions. |
| `get(row, col)` | The corresponding source value, or `None` outside the view. |
| `apply(&vector)` | Multiply by a column without copying the matrix. Return `Shape` if the vector length differs from `cols()`. |
| `multiply(&other)` | Multiply two views directly and return a new `Matrix`. |
| `least_squares(&target, penalty)` | Fit a single response column to the visible design rows. |
| `to_matrix()` | Copy the visible cells in logical row order into a new, independent `Matrix`. |

`slice` returns `Error::Shape` if either extent runs past the current
boundary, including when the sum of a start and a count would overflow.
A zero count can start exactly at the end of its axis. Slicing after
transposition uses the exchanged coordinates. For example, after
`slice(1, 2, 3, 4)` and transposition, cell (2, 0) is source cell (1, 4).
`to_matrix()` preserves the dimensions even when one is zero. Use it when
a solver needs a `Matrix` or the result should outlive the original data.

`apply` produces one entry per visible row. Like `Matrix::apply`, it starts
each sum at positive zero, multiplies and adds from left to right in
logical column order, and rounds each operation to `f64`. An empty row
gives zero. NaN and infinity propagate without an error. A transposed view
reads down the original columns. Values outside the view never enter the sum.

For two views with sizes `m × k` and `k × n`, `multiply` allocates the
`m × n` result and reads both inputs in place. It returns `Shape` if the
inner dimensions differ or if `m * n` overflows `usize`. Each dot product
uses the same rounded operations in the same order as `Matrix::multiply`.
When `k` is zero every entry is positive zero. A zero outer dimension
gives an empty matrix with the requested shape.

To compare columns of one view, use
`signals.transpose().multiply(&signals)`. The [Gram matrix example](examples/gram.rt)
excludes timestamps and computes sums of squares and cross-products
without storing a transposed copy.

The [cooling example](examples/fit_view.rt) fits a line using two feature
columns and a response from the same log. Either view can be transposed.
`design.least_squares(&target, penalty)` checks that `target` has exactly
one column and the same row count as `design`, returning `Shape` on a
mismatch before checking the penalty. It then follows the same rotations,
penalty on every coefficient and pivot test as dense `least_squares`.
For `n` features it reuses a buffer of `n + 1` values alongside the
`n × (n + 1)` triangle. It never copies either input in full.

The [copy equivalence proofs](specs/Copies.antt) compare the operations
above with dense inputs from `to_matrix()`.

- `copied-product-fault` gives the same error check for all dimensions,
  including incompatible inputs and a result too large to store.
  `copied-product-results` compares the dimensions and every rounded cell
  of successful products. The arithmetic model treats all NaNs alike.
- For a one-column response with matching rows, `copied-fit` gives the
  same QR state after each row. `copied-fit-success` shows that the
  returned coefficients satisfy the dense solver’s acceptance and solution
  contracts. `copied-fit-failure` carries the same error into the dense
  refusal contract, including when the response has the wrong row count.
  A response with multiple columns has no corresponding target vector.

See the [optional DataFrame and Tensor examples](examples/imports/README.md)
for nullable measurements and strided feature columns.

## Square systems

`Lu` works for any square matrix that is not singular. It chooses
the first remaining row with the largest absolute value in each pivot
column. Factorization uses a temporary buffer of six columns. Keep the
factor to solve several systems with the same coefficients.

| Call | Result |
| --- | --- |
| `Lu::new(&matrix)` | Factor a matrix. `Shape` if it is not square, `Singular` if a column has no pivot, `NonFinite` if a cell is or becomes infinite or NaN. |
| `solve(&target)` | The vector whose product with the matrix is `target`. `Shape` if the length is wrong. |
| `solve_matrix(&target)` | The same for every column of a matrix at once. |
| `solve_finite(&target)` | Like `solve`, with a finite result check on `main` after 0.2.1. |
| `solve_matrix_finite(&target)` | Like `solve_matrix`, with a finite result check on every column on `main` after 0.2.1. |
| `solve_transpose(&target)` | Solve Aᵀx = target with the factors of A. Returns `Shape` for a wrong length. |
| `solve_transpose_matrix(&target)` | Solve AᵀX = target for every column. Returns `Shape` for a wrong row count. |
| `solve_transpose_finite(&target)`, `solve_transpose_matrix_finite(&target)` | Check every entry of the transpose solution for finiteness. |
| `inverse()` | The inverse. To solve a system, `solve` is faster and more exact. |
| `determinant()` | The product of the pivots, with the sign of the row swaps. |
| `size()`, `order()` | The number of rows, and the row of the matrix that each row came from. |
| `data()` | Both triangles in one table. The lower one's diagonal is all ones and is not stored. |

`Lu::solve`, `Lu::solve_matrix` and `Lu::inverse` can return infinite or NaN
entries without an error. The `NonFinite` check in `Lu::new` covers only
the factorization.

On `main`, the transpose methods reuse PA = LU. They solve Uᵀy = b,
then Lᵀz = y and put row i of z into row `order()[i]` of the answer.
They never form Aᵀ. Like ordinary solves, unchecked transpose solves
can return infinite or NaN entries. See [the example cases](tests/transpose_solve.rt).

The checked solves return `Shape` first if the target length or row
count differs from `size()`. They scan the result once and return
`NonFinite` if any entry is infinite or NaN, even if all inputs were
finite. A failure in one column rejects the entire batch. On success,
every bit matches the corresponding unchecked solve. Empty results keep
their original dimensions. See the [forecast example](examples/forecast.rt).

`determinant(&matrix)` is a shortcut that also gives `0.0` for a singular
matrix. Rounding can hide that a matrix is singular, so a tiny pivot or a very
large answer deserves a second look.

## Expert solve

On `main`, `solve_expert(&a, &b)` solves AX = B and reports how far to
trust the answer.

```rust
use linear_algebra::{solve_expert, Matrix};

let a = Matrix::new(2, 2, vec![2., 0., 0., 4.]).unwrap();
let b = Matrix::new(2, 1, vec![4., 4.]).unwrap();
let found = solve_expert(&a, &b).unwrap();
assert_eq!(found.solution().data(), &[2., 1.]);
assert_eq!(found.rcond(), 0.5);
assert!(!found.warning());
```

| Call | Result |
| --- | --- |
| `solution()` | X, with the shape of B. |
| `rcond()` | 1 / (‖A‖₁ ‖A⁻¹‖₁), with both norms taken in full from A and the computed inverse. |
| `warning()` | `rcond()` is below the unit roundoff 2⁻⁵³. The answer is still returned. |
| `backward_errors()` | For each column, the largest \|b − Ax\|ᵢ / (\|A\|\|x\| + \|b\|)ᵢ, guarded against tiny denominators. |
| `forward_errors()` | For each column, an estimate of the largest error in x relative to its largest magnitude. |

A is factored once with [`Lu`](#square-systems), without equilibration.
Each column gets up to five residual corrections, while its backward
error is above 2⁻⁵³ and at least halves. Residuals use ordinary `f64`
arithmetic. For each row let d = \|A\|\|x\| + \|b\|, using componentwise
absolute values. When d is at most (n+1)·2⁻¹⁰²² / 2⁻⁵³, the guard adds
(n+1)·2⁻¹⁰²² to the numerator and denominator of the backward ratio.
The same guard is added to the forward weight \|r\| + (n+1)·2⁻⁵³·d.
A row with only structurally zero terms has zero weight and zero ratio.

The forward estimate takes the largest row sum of the absolute computed
inverse times those weights. Each contribution is normalized by the largest
\|x\|ᵢ unless the solution column is zero. This avoids losing the numerator
when the solution itself is subnormal.

The checked contracts describe how to calculate the diagnostics from
the returned columns and a shared LU solve against the identity. They
do not establish convergence, an exact real solution or a bound on the
true error. A computed inverse of a nearly singular matrix can be far
from the true one. SciPy's `dgesvx` estimates ‖A⁻¹‖ and its `rcond` can
differ from the full-norm result.

This costs O(n³ + n² w) operations for w columns and O(n² + n w) extra
cells. Use `Lu` directly if the diagnostics are not needed.

A matrix that is not square, or a B with another row count, gives
`Error::Shape`. A computed zero pivot gives `Error::Singular`, even with
no columns. Non-finite input, and overflow in a norm, the inverse, a
solution or a diagnostic, give `Error::NonFinite`. The empty square has
`rcond()` 1 and zero errors. See [the cases](tests/expert_solve.rt).

## Complete pivoting

Use `FullPivLu::new(&matrix)` on `main` when the pivot search needs to
consider every entry in the trailing square. Each step moves the entry
of largest absolute value into the pivot position. Ties go to the first
entry in the current row-major order.

```rust
use linear_algebra::{FullPivLu, Matrix};

let a = Matrix::new(2, 2, vec![1., 9., 2., 3.]).unwrap();
let f = FullPivLu::new(&a).unwrap();
assert_eq!(f.data()[0], 9.);
assert_eq!(f.column_order(), &[1, 0]);
```

For order `n = f.size()`, read the packed factors in row-major order.
The strict lower triangle stores L below its unit diagonal. The upper
triangle, including the diagonal, stores U. To [check the factorization](tests/full_pivot.rt),
compare entry `(i, j)` of LU with the original matrix at
`(f.row_order()[i], f.column_order()[j])`. This accounts for both
permutations in PAQ = LU. Arithmetic is rounded at every step.

The empty square has empty factors. A nonsquare matrix gives
`Error::Shape`, a computed zero pivot gives `Error::Singular` and
nonfinite input or arithmetic gives `Error::NonFinite`. This factorization
uses no numerical rank threshold. For solving systems with partial
pivoting, see [`Lu`](#square-systems).

## Column-pivoted QR

Use `PivotedQr::new(&matrix)` on `main` to look at the numerical rank of a
real matrix of any shape. For an `m × n` matrix `A` it gives a permutation
`p`, an `m × m` orthogonal `Q` and an `m × n` upper triangular `R` with
`A[:,p] ≈ Q R`.

```rust
use linear_algebra::{Matrix, PivotedQr};

// The columns are [1,0,0] and [0,4,0].
let a = Matrix::new(3, 2, vec![1., 0., 0., 4., 0., 0.]).unwrap();
let f = PivotedQr::new(&a).unwrap();
assert_eq!(f.permutation(), &[1, 0]);
```

Column `j` of `Q R` approximates column `f.permutation()[j]` of `A`. Each step
takes the column whose part from the diagonal down has the largest 2-norm.
The norms are built with `hypot`, so no sum of squares is formed, and they
are computed afresh at every step. Of equal computed norms the first wins, in
the order left by earlier exchanges. Givens rotations clear the entries below
the diagonal. When the norm of the two entries of a rotation is subnormal, its
cosine and sine are normalized a second time, because that norm has few
digits. The diagonal of `R` keeps the rounded norm. The diagonal of `R` can be
negative, and signs can differ from those of a Householder factorization.

To estimate rank, count diagonal entries of `R` whose absolute values
exceed a threshold appropriate for your data. Column pivoting can make
rank easier to estimate, but the estimate can be sensitive to the threshold.

A non-finite input, a trailing column norm that overflows or a non-finite
result of a step gives `Error::NonFinite`. A square factor or permutation
that would exceed the vector byte limit gives `Error::Shape` before
allocation. Available memory can impose a smaller limit. With no columns,
`Q` is the identity. With no rows, the permutation keeps the original order.

The factorization takes O(min(m, n) m (m + n)) operations and
O(m² + m n + n) cells. `Q` is always square, so a very tall matrix needs much
more room than its own.

The contract names the rounded operations and their order, each pivot choice,
every entry of `Q` and `R` on success and that `p` is a permutation. It does
not bound `QᵀQ - I` or `A[:,p] - Q R`, and it does not state that the entries
below the diagonal are zero. [Tests](tests/pivoted_qr.rt) check those.

## Symmetric Toeplitz systems

On `main`, `solve_toeplitz(column, rhs)` solves a real symmetric system
whose entry at row `i` and column `j` is `column[abs(i - j)]`. Pass only
the first column and one right-hand side. For example, the column
`[2, 1, 0]` puts twos on the diagonal and ones on the two adjacent bands.

```rust
use linear_algebra::solve_toeplitz;

let x = solve_toeplitz(&[2., 1., 0.], &[3., 4., 3.]).unwrap();
for v in x {
    assert!((v - 1.).abs() < 1e-12);
}
```

The Levinson recurrence takes quadratic time and linear working space.
It does not build a dense matrix or pivot. A zero leading pivot gives
`Error::Singular` even when the full matrix is invertible. For example,
the column `[0, 1]` gives an invertible matrix that needs a row exchange.
Use [LU](#square-systems) with a dense matrix when pivoting is necessary.

Two empty inputs give an empty solution. Unequal lengths give
`Error::Shape`. Nonfinite inputs or arithmetic give `Error::NonFinite`.

A tiny leading pivot can cause cancellation even when the whole system
is well-conditioned. With column `[1e-20, 1]` and right-hand side `[1, 1]`,
the recurrence returns `[0, 1]` and the second equation misses by 1.
The proof covers the rounded recurrence. Check the residual against
your tolerance and use [pivoted LU](#square-systems) if it is too large.

The [caller tests](tests/toeplitz.rt) include a signed
four-row system and a singular leading block.

## Tridiagonal systems

Available on `main` after `0.2.1`. The [rod example](examples/tridiagonal.rt)
solves twice with one factor. A tridiagonal matrix has entries only on the
diagonal and the two bands immediately beside it.

| Call | Result |
| --- | --- |
| `TridiagonalLu::new(&lower, &diagonal, &upper)` | The two bidiagonal factors, computed by Thomas elimination without row swaps. |
| `size()` | The length of the diagonal. |
| `solve(&target)` | A new solution vector. The factor and target stay unchanged. |

For size `n`, pass `n` diagonal entries and `n - 1` entries on each side.
Entry `k` of `lower` is at row `k + 1`, column `k`. Entry `k` of `upper` is
at row `k`, column `k + 1`. There is no padding. For `n = 0` all slices
are empty and the solution is empty. For `n = 1` only the diagonal and
target have an entry. Storage and work are linear in `n` for both calls.

Use this method when elimination can proceed without row exchanges, for
example on a strictly diagonally dominant matrix. The factorization checks
the band lengths first (`Shape`). It sets `p[0] = diagonal[0]`, then computes
the multiplier `m[k] = lower[k] / p[k]` and the next pivot
`p[k + 1] = diagonal[k + 1] - m[k] * upper[k]`. The first invalid pivot
in row order determines the error. Infinity or NaN gives `NonFinite`,
either signed zero gives `Singular`. A nonsingular matrix can still require
a row exchange. Use [the pivoted constructor](#pivoted-tridiagonal-systems)
in that case. A tiny finite pivot passes the zero check and can amplify
rounding error.

`solve` checks the target length first (`Shape`). Forward substitution starts
with `y[0] = target[0]` and computes `y[k + 1] = target[k + 1] - m[k] * y[k]`.
Back substitution divides the last `y` by its pivot, then computes
`x[k] = (y[k] - upper[k] * x[k + 1]) / p[k]` in reverse row order.
Each arithmetic operation rounds to `f64`. Any infinite or NaN entry of
the solution gives `NonFinite`.

### Pivoted tridiagonal systems

On `main` after 0.2.1, `BandLu::from_tridiagonal(&lower, &diagonal, &upper)`
accepts the same three slices. The result is a reusable [`BandLu`](#general-bands).
Pass a target `Matrix` to `solve`, with one column per right-hand side.
See the [row exchange example](examples/pivoted.rt).

The constructor returns `Shape` for incorrect band lengths or if `3 * n`
overflows `usize`. Each pivot search compares the current row with the
next one when it exists. The larger absolute value wins, with ties going
to the current row. A nonfinite candidate gives `NonFinite`. A column
with no nonzero candidate gives `Singular`. After elimination, a nonfinite
upper factor gives `NonFinite`.

A swap can move a coefficient two columns above the diagonal. The factor
keeps three upper slots per row for the diagonal and its next two entries,
plus one multiplier slot and one pivot index per row. Factorization and
storage are linear in `n`. Each solve takes linear work per target column.
Zero rows and zero target columns are supported.

## General bands

Available on `main` after `0.2.1`. The [plate example](examples/plate.rt)
solves a five-diagonal system for two columns of edge temperatures.

| Call | Result |
| --- | --- |
| `BandLu::new(&bands, lower)` | Reusable factors with partial pivoting inside the band. |
| `BandLu::from_scipy_banded(&ab, lower, upper)` | Import a SciPy `solve_banded` table and factor it for repeated solves. |
| `BandLu::from_scipy_banded_checked(&ab, lower, upper)` | Reject nonfinite values anywhere in the table before factorization. |
| `pack_scipy_banded(&ab, lower, upper)` | Convert the diagonal table into native rows without factoring. |
| `BandLu::from_tridiagonal(&lower, &diagonal, &upper)` | Factor three unpadded slices with adjacent row exchanges. |
| `pivot_rows()` | Zero-based row selected at each step in the current row order, before that swap. |
| `upper_band()` | Borrow the upper factor in [upper band layout](#triangular-bands), with its diagonal at offset zero. |
| `size()` | The number of equations. |
| `solve(&target)` | One solution per column, with the same shape as the target. The factors and target stay unchanged. |

For an `n` by `n` system with `lower` diagonals below the main diagonal and
`upper` above it, use `n` rows of width `w = lower + 1 + upper`. In row `i`,
store `A[i, j]` in slot `lower + j - i`. Slots increase from left to right.
With two lower bands and one upper band the table looks like this.

```text
  -    -   a00  a01
  -   a10  a11  a12
 a20  a21  a22  a23
 a31  a32  a33   -
```

A dash marks an unused slot. Padding can hold anything, including NaN.
The diagonal must be inside the row (`lower < w`) or `new` returns `Shape`.
An empty `0` by `0` table with `lower = 0` also works.

At column `k`, search rows `k` through `min(n - 1, k + lower)` in order.
A non-finite candidate gives `NonFinite`. If all are zero, return `Singular`.
Otherwise swap in the first candidate of largest absolute value. Divide
each entry below it in that range by the pivot and subtract that multiplier
times the pivot row from the remaining columns. The upper factor has room
for up to `w - 1` diagonals above its diagonal, including any fill from row
swaps. After the last pivot, a non-finite upper entry gives `NonFinite`.

`solve` first checks for `n` target rows (`Shape`). Zero columns are allowed.
It repeats each swap and subtraction on the target columns in pivot order,
then solves the [upper band](#triangular-bands) from the last row up.
A non-finite solution entry gives `NonFinite`. Each arithmetic operation
rounds to `f64`.

Factorization takes `O(n * w * (lower + 1))` work and `O(n * w)` space.
For `r > 0` target columns, a solve takes `O(n * w * r)` work and
`O(n * r)` extra space.

### Import a SciPy band table

For `scipy.linalg.solve_banded((lower, upper), ab, b)`, pass the same
`ab` rows to `Matrix::new`. The table has `lower + 1 + upper` rows and
`n` columns. Its diagonal is row `upper`. Each coefficient `A[i, j]` is
in `ab[upper + i - j, j]`. For the four-row system above the input is

```text
  -   a01  a12  a23
 a00  a11  a22  a33
 a10  a21  a32   -
 a20  a31   -    -
```

For example, this five-equation system has a zero first diagonal entry.
The first pivot comes from row 2. Both target columns use the same swaps.

```rust
use linear_algebra::{BandLu, Error, Matrix};

fn main() {
    let ab = Matrix::new(4, 5, vec![
        f64::NAN, 2., 1., 1., 1.,
        0., 3., 5., 6., 7.,
        1., 1., 1., 1., f64::INFINITY,
        4., 2., 1., f64::NAN, f64::NAN,
    ]).unwrap();
    let b = Matrix::new(5, 2, vec![1., 0., 2., 3., 4., -2., -1., 5., 6., 1.]).unwrap();
    assert_eq!(BandLu::from_scipy_banded_checked(&ab, 2, 1).unwrap_err(), Error::NonFinite);
    let factor = BandLu::from_scipy_banded(&ab, 2, 1).unwrap();
    assert_eq!(factor.pivot_rows()[0], 2);
    let answer = factor.solve(&b).unwrap();
    assert!((answer.data()[2] - 0.5).abs() < 1e-9);
}
```

All three calls first return `Shape` if the row count differs from
`lower + 1 + upper`, including when that sum would overflow. Zero columns
describe an empty system. The diagonal row is required even then.
A bandwidth can extend past the edge of the matrix.

Use `from_scipy_banded_checked` for the whole-table finite check used by
SciPy by default. A NaN or infinity anywhere in `ab`, including padding,
returns `NonFinite` before the first pivot search. This check covers the
coefficient table only. Supply the right-hand side separately to `solve`.

Use `from_scipy_banded` to ignore padding. Both constructors use
`pack_scipy_banded`, which copies active entries unchanged and fills native
padding with positive zero. They pass the same packed rows to `BandLu::new`
on finite inputs. Packing uses one compact table of the same size as `ab`,
with no dense expansion.

## Symmetric, positive definite systems

`Cholesky` does about half the work of `Lu`. It reads the lower triangle only,
so it does not notice a matrix that is not symmetric.

| Call | Result |
| --- | --- |
| `Cholesky::new(&matrix)` | The lower triangle whose product with its own transpose is the matrix. `Shape` if it is not square, `NotPositive` if a pivot is not a positive finite number. |
| `solve(&target)` | `Shape` if the length differs from `size()`. Otherwise the solution, which can contain infinity or NaN. |
| `size()`, `data()` | The number of rows, and the triangle with zeros above it. |

## Triangular systems

Available on `main` after `0.2.1`. See the [weekly counts example](examples/triangular.rt). `solve_lower` and `solve_upper` solve a
square triangular system directly from a stored `Matrix` and a target slice.
They are separate from `Cholesky::solve` and from `Triangle` for least squares.

| Call | Result |
| --- | --- |
| `solve_lower(&matrix, &target)` | Solves using the diagonal and the cells below it. Ignores the cells above the diagonal. |
| `solve_upper(&matrix, &target)` | Solves using the diagonal and the cells above it. Ignores the cells below the diagonal. |

For several right-hand sides, put each one in a column of a target
`Matrix`. Use `solve_lower_matrix(&matrix, &target)` or
`solve_upper_matrix(&matrix, &target)` to solve all columns directly from
the dense coefficients. The result has the target's dimensions. Each
column follows the corresponding vector solve. The solver checks the
diagonal once and uses two temporary vectors of the system's size at a
time. There is no need to pack a full-width band.

All four functions accept an empty system with a matching target. They
validate in the same order.

1. Return `Shape` unless the coefficients are square and the target length
   or row count matches the system size.
2. Check the diagonal from row zero, even for an upper triangle or a
   target with zero columns.
   The first bad entry decides the error, returning `NonFinite` if it is
   infinite or NaN and `Singular` if it is `0.0` or `-0.0`.
3. Forward or backward substitution in `f64`, subtracting each product from the target
   entry in increasing column order before dividing by the diagonal entry.
   `NonFinite` if any entry of the computed solution is infinite or NaN.

One nonfinite entry rejects the entire batch. The unused triangle can
contain NaN or infinite values. All four calls return
only finite entries on `Ok`. `Cholesky::solve` checks the target length
and can return nonfinite entries.

## Triangular bands

Available on `main` after `0.2.1`. The [rolling totals example](examples/rolling.rt)
solves for two columns at once.

Pass an `n × w` matrix of coefficients and an `n × p` target matrix. Each
column of the target is one right-hand side. The result is a new `n × p`
matrix with the corresponding solutions. Use one column for a vector.

| Call | What row `i` of `bands` stores at offset `d` |
| --- | --- |
| `solve_lower_band(&bands, &target)` | `A[i, i - d]` when `d <= i` |
| `solve_upper_band(&bands, &target)` | `A[i, i + d]` when `d < n - i` |

Offset zero always holds the diagonal. The next cell holds its nearest
neighbour, and so on. Offsets that run past the edge are padding and may
contain any value, including NaN. Entries beyond the stored band are zero.
For example, the lower row `[4, 3, 2]` at index 3 represents `[0, 2, 3, 4]`
in a four-row system.

1. Return `Shape` for different row counts, or for zero band columns when
   there are rows. With zero rows any widths are valid.
2. Check the diagonal from the top, even for an upper band or a target
   with no columns. The first invalid pivot gives `NonFinite` for infinity
   or NaN and `Singular` for either signed zero.
3. Solve in forward or reverse row order. Within a row, subtract each
   active product from the target in increasing column order in `A`, then
   divide by the diagonal. Each operation rounds to `f64`. Return
   `NonFinite` if any solution entry is infinite or NaN.

To extract a band from a square dense matrix on `main` after `0.2.1`,
call `pack_lower_band(&matrix, width)` or `pack_upper_band(&matrix, width)`.
The result has one row per input row and `width` columns in the layout
above, with positive zero in every padding cell. Width includes the
diagonal. Use `1` for the diagonal alone or `matrix.rows()` for the whole
triangle.

Both return `Shape` for a nonsquare matrix, a width larger than the row
count or a zero width on a nonempty matrix. A 0 × 0 matrix accepts width
zero. Packing copies the selected entries, including signed zeros and
nonfinite values. It ignores all other entries, even nonzero coefficients
farther from the diagonal. Choose a width that covers every coefficient
you need. The solver checks the diagonal and solution when you use the band.

The coefficient table uses `n * w` cells. The solver allocates just the
`n * p` result cells. Work is linear in `n` for fixed `w` and `p`.

## Least squares

| Call | Result |
| --- | --- |
| `least_squares(&matrix, &target, penalty)` | The vector whose product with the matrix is nearest to `target`. `penalty` times each squared entry counts as error too, as in ridge regression. Pass `0.0` for none. |
| `Triangle::new(size, free, penalty)` | The same, one equation at a time, for data that does not fit in memory. The first `free` unknowns have no penalty. |
| `absorb(&mut row)` | Take in one equation: a factor for each unknown, then the response. |
| `solve(rows)` | The best fit so far. `rows` is the number of equations taken in. |

`absorb` needs a row of `size + 1` cells. Like `Matrix::row`, it has that as a
condition for proved code and not as an error.

`Triangle::new` and `least_squares` return `Shape` for sizes that do not fit
and `InvalidPenalty` for a negative or non-finite penalty. `Triangle::solve`
and `least_squares` return `Singular` if a pivot is too close to zero, or
`NonFinite` for a non-finite entry in the triangle or the solution.

### Repeated responses with the same design

Available on `main` after `0.2.1`. The [two-probe example](examples/qr.rt)
fits two trends against the same time points.

| Call | Result |
| --- | --- |
| `Qr::new(&matrix, free, penalty)` | Store the upper triangle and Givens rotations. The first `free` columns have no penalty. The size and penalty checks match `Triangle::new`. |
| `qr.solve(&target)` | Replay the rotations and solve for one coefficient per column. Returns `Shape` if the response count differs from the row count. |

A factor for an m × n design uses O(mn + n²) storage. Each solve uses a
private copy of the triangle and takes O(mn + n²) work. Reuse it only when
the design, row weights and penalty are unchanged.

Rank and arithmetic checks run during the solve. In reverse column order,
a non-finite entry in the upper triangle gives `NonFinite`. A pivot with
magnitude at most `f64::EPSILON * max(m, n)` times the largest magnitude
in its column gives `Singular`. A non-finite coefficient gives `NonFinite`.
As with `Triangle`, a rotation skipped for a zero entry does no arithmetic.
An all-zero row can therefore discard a non-finite response. Returned
coefficients are finite. The pivot test gives no bound on the fitting error.

### Blocked QR

On `main` after 0.2.1, a `BlockedQr` accepts the same design in successive
row blocks. Use the [streaming guide](docs/README.md#reuse-a-fit-as-blocks-arrive)
for an example with two response vectors.

| Call | Result |
| --- | --- |
| `BlockedQr::new(size, free, penalty)` | Start a reusable factor with `size` columns. The penalty, exemptions and size checks match `Triangle::new`. |
| `factor.push(&block)` | Fold another matrix into the triangle and store its rotations. A column count different from `size` or an overflow in the cumulative row count gives `Shape` and leaves the factor unchanged. Empty blocks are allowed. |
| `factor.solve(&target)` | Fit one response for every row pushed so far. A length mismatch gives `Shape` before replay. The singularity and finiteness checks match `Qr::solve`. |

The factor owns the triangle and rotation blocks. It does not borrow the
input matrices. Each block records its exclusive end row. Replay starts
at row zero and uses the preceding end as the next start. Solving writes
into a private copy of the triangle. You can append more blocks or fit
another response after a failed solve.

For m observations, n columns and b pushes, the factor keeps
`n * (n + 1)` triangle cells, `m * n` rotation slots and b block
descriptors. A solve needs the complete response and a private copy of
the triangle. See the [peak memory comparison](benches/qr-storage.md).

## Singular values

Use `SingularValues::new(&matrix)` when only the spectrum or numerical
rank is needed. It provides `values()`, `cutoff()`, `with_cutoff(cutoff)`
and `rank()` with the rules below. For example, the two identical largest
values in `[2, 2, 1]` both count at cutoff `1` and neither counts at `2`.
Changing the cutoff leaves all values intact. An empty matrix gives an
empty spectrum, zero cutoff and rank zero.

The values-only route scales the input, transposes tall inputs and applies
one-sided Jacobi rotations to the shorter set of rows or columns. It uses
dense work buffers proportional to the input size. It skips the Gram
matrix and stores no singular vectors or rotation table. The full
decomposition uses a Gram eigensolve to choose its initial rotations.
The starting points differ, so rounding, rank near a cutoff and convergence
can differ too. `SingularValues::new` reports `NonFinite` on nonfinite input
or an overflowing value and `NoConvergence` if all 60 sweeps made rotations.

`Svd` splits any matrix into `left` times the values times `right` transposed.

On `main`, when the short side is at least 16 and the long side is at
least four times as large, `Svd::new` probes two rotated rows before
checking whether a complete Jacobi sweep would change anything. The
[rectangular SVD benchmark](benches/rectangular.md) explains when this
saves time and when the extra work can slow a decomposition down.

| Call | Result |
| --- | --- |
| `Svd::new(&matrix)` | The parts of a matrix of any shape. |
| `values()` | The singular values, largest first. As many as the smaller side of the matrix. |
| `left()`, `right()` | Matrices whose column `j` belongs to value `j`. A zero singular value can leave a zero column on the longer side. `complete` replaces it. |
| `complete()` | The same parts with a whole orthonormal basis on both sides, as LAPACK and NumPy give. On `main` after `0.2.1`. |
| `cutoff()`, `with_cutoff(cutoff)` | Values up to this one count as zero in the calls below. It starts as the largest value times 2^-52 times the longer side. |
| `rank()` | How many values are above the cutoff. |
| `orth()` | An orthonormal basis for the numerical range, with one column per retained value. On `main`. |
| `null_space()` | An orthonormal basis for the numerical right null space, including directions beyond the thin SVD. On `main`. |
| `condition()` | The largest value divided by the smallest. Infinity if that is zero, `None` for a matrix without cells. |
| `solve(&target)` | The vector whose product with the matrix is nearest to `target`, and the shortest one if there are several. `Shape` if the length is wrong. |
| `pseudo_inverse()` | The Moore-Penrose inverse. |

For an `m` by `n` matrix of numerical rank `r`, `svd.orth()?` returns the
first `r` left columns, with shape `m` by `r`. `svd.null_space()?` extends
the first `r` right columns to a square basis and returns the remaining
`n - r` columns, each of length `n`. For example, a full row rank 2 by 5
matrix has three null directions. A zero matrix or one with no rows
has all `n`. Both calls use the current cutoff and need no `complete`.
Use a finite nonnegative cutoff when setting one yourself. If you want
to retain smaller singular values than the default allows, set the cutoff
on the original decomposition and skip `complete`. Completion replaces
directions below or at the default cutoff. Lowering the cutoff afterward
can select a replacement direction unrelated to the original matrix.

Both calls check the column products with the tolerance used by
`complete` and return `NoConvergence` on failure. The null space can
require quadratic storage and cubic work in `n`. An unrepresentable
workspace size gives `Shape`.

A zero value has no direction of its own on the longer side of the matrix.
`Svd::new` leaves a column of zeros there, and a value that is only rounding
gives a column that need not stand at right angles to the others.
`complete` keeps the columns above the usual cutoff and replaces the rest,
whatever `with_cutoff` was given. It takes the axes in turn and removes
their parts along the columns so far, twice. The values, the cutoff and the
other side stay the same. The product of the parts moves by no more than
the replaced values. `solve` and `pseudo_inverse` need no `complete`.

`complete` checks its own answer and returns `NoConvergence` if a product
of two columns of that side misses one or zero by more than 2^-49 times
their length. Usually the work is the longer side times the square of the
shorter one, like the rest of the decomposition. At worst it is the shorter
side times the square of the longer one.

`Svd::new` returns `NonFinite` if a cell is infinite or NaN or a value
overflows, and `NoConvergence` if the rounds of rotations do not settle. Both
`solve` and `pseudo_inverse` return `NonFinite` if the answer has an
infinite or NaN entry.

## Principal angles

On `main`, `subspace_angles(&a, &b)?` returns a `Vec<f64>` of angles between
the real column spaces in descending order, in radians from zero to π/2.
The number of angles is the smaller numerical rank under the default
`Svd::new` cutoffs. A zero rank gives an empty vector. The inputs may have
different widths but unequal row counts give `Error::Shape`.

For example, a line through (1, 0, 1) meets the xy-plane at π/4.

```rust
use linear_algebra::{Matrix, subspace_angles};

let plane = Matrix::new(3, 2, vec![1., 0., 0., 1., 0., 0.]).unwrap();
let line = Matrix::new(3, 1, vec![1., 0., 1.]).unwrap();
let angles = subspace_angles(&plane, &line).unwrap();
assert!((angles[0] - 0.7853981633974483).abs() < 1e-13);
```

Let P and Q be the orthonormal range bases with Q the narrower one.
The singular values of PᵀQ give the cosines in reverse angle order.
Those of Q − P(PᵀQ) give the sines in angle order. Pairing them with
a two-argument arctangent retains small angles even when a cosine
rounds to one. In the mixed case in [the angle tests](tests/angles.rt),
the angles are π/2 and approximately 1e-10 radians. SciPy 1.18.1 reports
zero for the smaller angle there. We sort the rounded angles because
arctangent rounding can reverse two nearly equal neighbours.

Rounding in the bases and projection can still dominate
tiny angles. Near a rank cutoff even the number of angles can change.
The contracts specify the rounded computation and finite output without
a bound on angular error. Nonfinite data or results give `NonFinite`.
The SVD and basis checks can return `NoConvergence`.

## Hessenberg reduction

Available on `main` after `0.2.1`. The [tank example](examples/hessenberg.rt)
applies the same flow matrix twice in a new basis.

| Call | Result |
| --- | --- |
| `Hessenberg::new(&matrix)` | Reduce a real square matrix using both triangles. |
| `h()` | The upper Hessenberg matrix. Entry `(i, j)` is exactly zero when `j + 1 < i`. |
| `q()` | The orthogonal change of basis in `A ≈ Q H Qᵀ`. |

Both matrices have the size of the input. Starting at the first column,
Givens rotations combine the first entry below the diagonal with each
lower entry in turn. Each rotation acts on the rows, then the columns.
A zero entry needs no rotation. After the sweep, the entries below the
first subdiagonal are set to zero. If the input already has this form,
including sizes zero through two, `Q` is the identity.

A nonsquare matrix gives `Shape` first. An infinite or NaN entry in the
input or either table after the sweep gives `NonFinite`. For an n × n
matrix, the reduction uses O(n³) work and O(n²) storage. It stops at
Hessenberg form. The diagonal need not contain the eigenvalues.

### Bounded nonsymmetric eigenvalues

Use `let modes = Hessenberg::new(&flow)?.eigenvalues(80)?;` to allow up to
80 real single-shift QR sweeps across the entire matrix. The method consumes
the reduction and returns one `(real, imaginary)` pair per row in final
block order. The [tank example](examples/hessenberg.rt) has multipliers
near 1, 0.637 and 0.463. The unit multiplier corresponds to conserved volume.

Exact subdiagonal zeros separate blocks. A sweep targets the last block
with at least three rows, shifts by its last diagonal entry and chases
the bulge with Givens rotations. Within that block, consider adjacent
rows with diagonal entries `a`, `d`, upper entry `b` and lower entry `c`.
Set `s = max(|a|, |d|)` and let `ε` be binary64 machine epsilon. A sweep
sets `c` to zero only when both of the following inequalities hold.

- `|c| ≤ ε s`
- `sqrt(|b|) sqrt(|c|) ≤ sqrt(ε) s`

The second test guards against splitting a strongly coupled pair when
`b` is large. Each sweep costs O(n²) time and O(n²) scratch space.
It returns values only. [`Schur`](#real-schur-form) also keeps the basis. The iteration can stall,
for example on a three-cycle permutation with zero diagonal. The budget
bounds work and gives no accuracy guarantee for ill-conditioned roots.

A nonfinite sweep output gives `NonFinite`. When no large block remains
or the budget runs out, the [block reader](#isolated-hessenberg-blocks)
returns the roots or its first error, including `NoConvergence` for an
unresolved block. A zero budget goes straight to that reader.

#### Double shifts

Try `Hessenberg::new(&flow)?.double_shift_eigenvalues(80)?` for conjugate
pairs or when the single-shift iteration stalls. Both calls consume the
reduction. Clone it before the first attempt if you want to retry.

This variant forms the first column of `p(B)` for the active block `B`,
where `p` is the characteristic polynomial of its trailing 2 × 2 block.
It scales the entries used in that calculation by their largest absolute
value. Two real rotations start the sweep, even for complex shifts. When
the first two components of that column both round to zero, it instead
starts with a real shift equal to the leading diagonal plus the magnitude
of the first subdiagonal entry. This breaks the cycle in the
[tank example](examples/hessenberg.rt), giving 1 and −0.5 ± 0.866i.

A double-shift sweep costs one unit of budget. Both methods use the same
split tests, O(n²) work and scratch per sweep, output order and error
rules. Either method can still exhaust its budget.

[A comparison](benches/shifts.rt) runs both on 672 matrices of 3 to 40
rows with a budget of 30 sweeps per row. They include entries near 1e150
and 1e-150, companion matrices, graded rows and near-permutations. Double
shifts returned every spectrum, within 5e-15 of NumPy relative to the
largest absolute row sum. Single shifts stalled on 303 of them. No proof
covers convergence.

### Real Schur form

Available on `main` after `0.2.1`. `Schur::new(&flow, 90)?` writes a real
square matrix as `A ≈ Z T Zᵀ` with an orthogonal `Z`, using at most 90
[double-shift](#double-shifts) sweeps. The [flow example](examples/basis.rt)
uses it to see whether three connected tanks settle.

| Call | Result |
| --- | --- |
| `Schur::new(&matrix, budget)` | Reduce to Hessenberg form, sweep, then bring each 2 × 2 block to standard form. |
| `Hessenberg::new(&matrix)?.schur(budget)` | The same from a reduction that you already have. |
| `t()` | Upper triangular except for 2 × 2 blocks. |
| `z()` | The orthogonal basis. Its first columns span an invariant subspace when they end at a block boundary. |
| `eigenvalues()` | One `(real, imaginary)` pair per row, in the order of T's diagonal. |

Every 2 × 2 block that remains has a constant diagonal and off-diagonal
entries of opposite sign, so it holds one conjugate pair. A block with real
roots is split into two rows. [`schur_values`](#real-schur-eigenvalues)
checks this for the returned `T`, and its reading is what `eigenvalues()` gives.

The order of the eigenvalues is the order in which they converged. There is no
reordering. For both sets of eigenvectors use [NonsymmetricEigen](#nonsymmetric-eigenvectors).
The error is `Shape` for a
nonsquare matrix, `NonFinite` for a nonfinite input or result and
`NoConvergence` when a block of three or more rows is left after the last
sweep. A budget of 30 sweeps per row was enough for every matrix in the tests.

The contract gives each rotation in order, in both tables. It gives no bound
on rounding. The [tests](spectra/tests/main.rt) rebuild 240 awkward matrices of
up to 19 rows from `Z T Zᵀ`, within 5e-14 of the largest entry.

### Nonsymmetric eigenvectors

`NonsymmetricEigen::new(&a, budget)` (unreleased) computes the ordinary
left and right eigenvectors of a real square matrix with well separated
eigenvalues. It uses the same sweep budget and order as [real Schur
form](#real-schur-form).

```rust
use linear_algebra::{Matrix, NonsymmetricEigen};

let a = Matrix::new(2, 2, vec![1., 8., 0., 3.]).unwrap();
let eig = NonsymmetricEigen::new(&a, 0).unwrap();
assert_eq!(eig.eigenvalues()[1], (3., 0.));
let v = eig.right().real().data();
// The second right eigenvector is proportional to (4, 1).
assert!((v[1] - 4. * v[3]).abs() < 1e-12);
```

- `eigenvalues()` returns one `(real, imaginary)` pair per row in Schur
  order. A conjugate pair starts with the positive imaginary part.
- `right()` returns a `&ComplexMatrix` whose column v at index j satisfies
  A v ≈ λⱼ v. `left()` returns a `&ComplexMatrix` whose corresponding
  column u satisfies Aᵀ u ≈ conjugate(λⱼ) u, or uᴴ A ≈ λⱼ uᴴ.
- Each column has Euclidean norm one up to rounding. Signs and complex
  phases are arbitrary. A 0 × 0 input gives empty planes and values.

The solver traverses the diagonal blocks of T backwards for right vectors
and those of Tᵀ forwards for left vectors. It solves one or two equations
at a time, applies Z and normalizes both planes together. After the Schur
reduction this takes O(n³) work and O(n²) space.

The working scale is the largest absolute entry of A or T, or one if
both are zero. After Schur reduction the solver checks all roots for
finiteness, then checks separation before solving either side. Two
computed roots within 1e-12 in both scaled components give `Singular`,
as does a zero divisor. Repeated and defective spectra are unsupported.
Rounding may split a multiple root enough to evade this test. A large spread in
magnitudes can hide small couplings, and growth during substitution can
overflow. Nonfinite arithmetic gives `NonFinite`. The usual Schur errors
apply. A column whose norm differs from one by more than 1e-10 or whose
real or imaginary residual component exceeds 1e-10 at the working scale
gives `NoConvergence`.

The success contract relates the ordered values to the Schur reduction
and covers dimensions, finite planes, rounded column norms and the
residual bound on the stored vectors. For each row the check starts
with the scaled eigenvalue times the vector entry, then subtracts the
scaled matrix products in increasing index order. It uses Aᵀ and the
conjugated eigenvalue on the left. The bound applies to these rounded
operations. Small residuals cannot guarantee accurate eigenvectors for
ill-conditioned problems. See the [caller](tests/eigenvectors.rt) for mixed blocks, a
dense reduction and failure cases.

### Square root from a Schur form

`Schur::triangular_sqrt(&self) -> Result<Matrix, Error>` (unreleased)
uses the [real Schur form](#real-schur-form) already computed for `A`.
It returns the principal square root in the original basis. The input
can be nonsymmetric. The computed `T` must be upper triangular with
strictly positive diagonal entries. Repeated entries are allowed.
The empty form gives an empty matrix.

| Error from `triangular_sqrt()` | What to check |
| --- | --- |
| `Shape` | A nonzero entry below the diagonal signals an unsupported 2 × 2 block. A real square root may still exist. |
| `NotPositive` | A computed diagonal entry is negative or zero. There is no tolerance or clipping. For a symmetric positive semidefinite input, [`symmetric_sqrt`](#symmetric-square-root) allows zero. |
| `NonFinite` | Check the scale of the entries. Even finite inputs can overflow during the recurrence or the two basis products. |

The method takes positive scalar roots on the diagonal of `R`, then
fills successive superdiagonals. For each `i < j`, start with `T[i,j]`,
subtract `R[i,k] * R[k,j]` for increasing `k` strictly between the two
indices, then divide by `R[i,i] + R[j,j]`. Return `(Z R) Zᵀ`.
The [contract](spectra/src/basis.rt) specifies the rounded operations
and their order. It gives no bound on the residual. See the
[guide](docs/README.md#split-a-linear-update-into-two-steps) for a check.

### Square root at order two

`Schur::sqrt_2x2(&self) -> Result<Matrix, Error>` (unreleased) accepts
a conjugate pair or two strictly positive real eigenvalues. It returns
the principal root in the original basis. Other orders give `Shape`.
For a triangular form it uses [the triangular recurrence](#square-root-from-a-schur-form).
A real eigenvalue on the nonpositive axis gives `NotPositive`, including
zero. A conjugate pair can have negative real part.

For a standard block with diagonal a and off-diagonals b and c, set
w = √|b| √|c| and h = √((hypot(a, w) + |a|) / 2). The implementation
scales by max(|a|, w) before squaring. It takes u = h when a ≥ 0 and
u = w / (2h) otherwise to avoid cancellation. The root has diagonal u
and off-diagonals b / (2u) and c / (2u). Two matrix products restore
the original basis. Nonfinite results give `NonFinite`, including when
u underflows to zero and the off-diagonal divisions overflow. If all four
entries are finite but u is subnormal, the method gives `NoConvergence`
before the basis products. Dividing by a rounded subnormal can lose most
of the significant digits even when every input is normal. The smallest
positive normal binary64 value (2⁻¹⁰²²) is accepted.

The [contract](spectra/specs/Lib.antt) describes the binary64 operations
on the computed Schur form. Near the branch cut, small perturbations can
change the selected branch or whether a real root is accepted. Check the
[squaring residual](docs/README.md#split-a-linear-update-into-two-steps).

### Square root at order three

`Schur::sqrt_3x3(&self) -> Result<Matrix, Error>` (unreleased) accepts
a positive scalar before or after a [conjugate pair](#square-root-at-order-two).
Three positive real eigenvalues use the [triangular recurrence](#square-root-from-a-schur-form).
For a coupled update, check that applying the half step twice recovers the
original update.

```rust
let a = Matrix::new(3, 3, vec![-3., -8., 12., 2., -3., -2., 0., 0., 9.]).unwrap();
let half = Schur::new(&a, 120).unwrap().sqrt_3x3().unwrap();
let twice = half.multiply(&half).unwrap();
assert!(twice.subtract(&a).unwrap().norm() < 1e-11);
```

Let B be the principal root of the pair, s the positive scalar root and
F the coupling in the Schur form. When the pair comes first the missing
column X solves `(B + sI) X = F`. When the scalar comes first the missing
row solves `X (B + sI) = F`. The second case transposes the equation.
The solver divides the coefficients and right side by the largest absolute
coefficient, then uses the two-by-two determinant formula. Two checked
products return the root in the original basis.

Other orders give `Shape`. A nonpositive real eigenvalue gives
`NotPositive`. A scaled determinant below the smallest positive normal
binary64 value gives `NoConvergence`, even if the exact system is
invertible. The same [pair diagonal check](#square-root-at-order-two)
applies in both block orders. A subnormal pair root diagonal in an
otherwise finite Schur root gives `NoConvergence`, even if the scaled
determinant is normal. Nonfinite coefficients, solutions or basis
products give `NonFinite`. A finite answer can still be sensitive to
roundoff.
The [contract](spectra/specs/Lib.antt) specifies the ordered arithmetic
on the computed Schur form. Compare the [example](examples/schur_mixed.rt)
with SciPy's principal root and NumPy solves in both orientations.

```sh
./run examples/schur_mixed.rt | python3 benches/schur_mixed.py
```

### Logarithm near the identity

`Schur::triangular_log(&self) -> Result<Matrix, Error>` (unreleased)
approximates the real principal logarithm of `A` in the original basis.
It uses the [Schur form](#real-schur-form) already computed for `A`.
The [half-hour exchange](examples/half_step.rt) recovers a rate matrix
from a small hourly change and checks two half steps against that change.

The computed `T` must be upper triangular with strictly positive diagonal.
The empty form gives an empty matrix. A remaining conjugate block gives
`Shape`, a zero or negative diagonal gives `NotPositive`. Either can be
detected before evaluating the series.

Set `X = T − I`. The computed Frobenius norm of `X` must be at most ¼.
A larger finite norm gives `NoConvergence` even when a logarithm exists.
Increasing the Schur sweep budget cannot widen this range. A nonfinite
norm, series iterate or basis product gives `NonFinite`.

Starting with `H = 0 X`, take `k` from 28 down to 1. Round `1/k`, then
form `H = (1/k) X − X H`. Return `(Z H) Zᵀ`. This evaluates the first
28 terms of the [logarithm series](https://nhigham.com/2020/11/17/what-is-the-matrix-logarithm/)
without dividing by differences of diagonal entries, so equal or close
entries need no separate formula. The [contract](spectra/src/basis.rt)
specifies the rounded operations. The [tests](spectra/tests/logarithm.rt)
compare selected results with SciPy and check that
[`matrix_exp`](#real-matrix-exponential) recovers the input. These checks
give no general error bound.

### Two-state logarithm

`Schur::log_2x2(&self) -> Result<Matrix, Error>` (unreleased) approximates
the real principal logarithm in the original basis. For example, recover a
unit-time generator from a transition with eigenvalues −3 ± 4i.

```rust
let a = Matrix::new(2, 2, vec![-3., -8., 2., -3.]).unwrap();
let generator = Schur::new(&a, 120).unwrap().log_2x2().unwrap();
```

For a standard Schur block `T = [[a,b],[c,a]]`, set
`w = sqrt(|b|) sqrt(|c|)` and `θ = atan2(w,a)`. The logarithm in this basis
has diagonal `log(hypot(a,w))` and off-diagonal entries `b (θ/w)` and
`c (θ/w)`. Scaling by the larger of `|a|` and `w` avoids squaring large
entries. Repeated square roots reduce each scalar logarithm to an atanh
series. Two half-angle steps reduce atan. Both use 18 odd terms.

- Other orders give `Shape`. For two real eigenvalues the
  [triangular restrictions](#logarithm-near-the-identity) still apply,
  including `NotPositive` on the nonpositive real axis.
- A computed frequency or angle below the smallest normal binary64 value
  or an angle rounding to π gives `NoConvergence`. Nonfinite output gives
  `NonFinite`. Near the branch cut even small input errors can change
  the result sharply.
- The [contract](spectra/specs/Lib.antt) specifies the rounded calculation
  and basis products. It gives no forward error bound. Compare the
  [example](examples/schur_log.rt) against SciPy's principal logarithm
  and exponential with NumPy and SciPy installed.

```sh
./run examples/schur_log.rt | python3 benches/schur_log.py
```

### Three-state logarithm

`Schur::log_3x3(&self) -> Result<Matrix, Error>` (unreleased) approximates
the real principal logarithm in the original basis. For a unit-time
transition, recover the continuous generator and check the round trip.

```rust
let a = Matrix::new(3, 3, vec![0.25, 1., 0.5, 0., 0.5, 0.25, 0., -0.125, 0.5]).unwrap();
let generator = Schur::new(&a, 120).unwrap().log_3x3().unwrap();
let rebuilt = matrix_exp(&generator).unwrap();
assert!(rebuilt.subtract(&a).unwrap().norm() < 2e-11);
```

When a conjugate block B precedes a positive scalar s, the missing column
X solves `(B − sI) X = (log B − log(s) I) F`, where F is the coupling.
For a leading scalar, transpose the row equation. Both sides are scaled
by the largest absolute entry m of the Schur form. The solver computes
the difference of the diagonal logarithms using B/m and s/m to cancel
the common log m before rounding.

Other orders give `Shape`. Three real eigenvalues use the
[near-identity domain](#logarithm-near-the-identity). A nonpositive real
eigenvalue gives `NotPositive`. The mixed solve uses the
[two-state angle checks](#two-state-logarithm) and gives `NoConvergence`
outside the following conservative range, even if a logarithm exists.

- The scalar s is normal. Both s/m and the imaginary magnitude w/m are
  at least 2⁻¹⁰. The latter is checked against an upper bound of 2.
- Each nonzero coupling entry and nonzero diagonal of B has magnitude
  at least 1e−40 after scaling.
- The computed determinant of the scaled shifted block is at least 2⁻²⁰.

Nonfinite output gives `NonFinite`. The [contract](spectra/specs/Lib.antt)
specifies rounded operations and error paths without an accuracy guarantee.
Compare the [example](examples/schur_mixed_log.rt) with SciPy and check
both coupling orientations independently.

```sh
./run examples/schur_mixed_log.rt | python3 benches/schur_mixed_log.py
```

### Isolated Hessenberg blocks

Use `hessenberg_values(&h)` for an upper Hessenberg matrix whose diagonal
blocks are already isolated by exact zeros. It accepts arbitrary 2 × 2
blocks, including unequal diagonals and real or repeated roots. The
[spring example](examples/spring.rt) reads a conjugate pair and a real
decay rate. Pass `factor.h()` to try this after `Hessenberg::new`.

The result is one `(real, imaginary)` pair per row in block order.
A signed zero on the subdiagonal separates blocks. A singleton gives
its diagonal value. In a 2 × 2 block with diagonals `a` and `d` and
off-diagonals `b` and `c`, the roots have midpoint `(a + d) / 2`
and squared displacement `((a - d) / 2)² + b * c`. The computation
scales the half-difference and the geometric mean of the off-diagonal
magnitudes before squaring. For real roots it computes a correction to
each diagonal, returning the root associated with `a` first (the larger
root first for equal diagonals). For a complex pair the positive imaginary
part comes first. Both copies of a repeated root are retained. Rounding
can change the classification near a repeated root.

A nonsquare input gives `Shape` before the check for nonfinite cells
(`NonFinite`). The routine then visits rows in order. A nonzero entry
below the first subdiagonal gives `Shape`. Two consecutive nonzero
subdiagonal entries give `NoConvergence`, even if one is very small.
A nonfinite computed root gives `NonFinite`. No partial result is returned.
The check takes O(n²) time with O(n) output space. It performs no QR
steps and cannot split larger active blocks.

## Real Sylvester equation

Use `solve_sylvester(&a, &b, &c, budget)` to solve `A X + X B = C` over the
reals. If A and B are square of orders m and n, C and X have m rows and
n columns. The sweep limit applies independently to each Schur reduction.
A zero budget works when the factors already have standard Schur form.

```rust
use linear_algebra::{solve_sylvester, Matrix};

let a = Matrix::new(2, 2, vec![1., 0., 0., 2.]).unwrap();
let b = Matrix::new(1, 1, vec![3.]).unwrap();
let c = Matrix::new(2, 1, vec![8., 15.]).unwrap();
let x = solve_sylvester(&a, &b, &c, 0).unwrap();
assert_eq!(x.data(), &[2., 3.]);
```

The solver transforms C into the two Schur bases. It visits block rows
from bottom to top and block columns from left to right. Each local LU
solve has at most four unknowns. The sweep costs O(mn(m + n)) arithmetic
operations and avoids forming a matrix of order mn. The two Schur
reductions have separate costs.

Each block adds the diagonal terms before scaling to preserve cancellation.
If a sum overflows, the solver scales the terms first. Other operations,
including the changes of basis, can still overflow. Shape errors precede
value checks. Nonfinite values, failure of a Schur iteration and a zero
local pivot can return `NonFinite`, `NoConvergence` or `Singular`.

A unique solution requires that no eigenvalue of A cancels an eigenvalue
of B. Nearly cancelling eigenvalues can amplify roundoff. Check the
residual against the original matrices. The result contract guarantees
compatible dimensions and finite entries on success. Local contracts
describe rounded arithmetic. The [tests](tests/sylvester.rt) exercise
numerical recovery, scaling, singularity and nonconvergence. Accuracy
and conditioning remain numerical checks.

## Real Schur eigenvalues

On `main` after `0.2.1`, `schur_values(&matrix)` reads a matrix already
in standard real Schur form. It returns a `Result<Vec<(f64, f64)>, Error>`
with one `(real, imaginary)` pair per row in block order. A 0 × 0 matrix
gives an empty vector. See the [damped oscillator](examples/schur.rt).

The diagonal consists of single entries and isolated 2 × 2 blocks.
Single entries give real eigenvalues. A block `[[a, b], [c, a]]` with
nonzero `b` and `c` of opposite signs gives `(a, w)` then `(a, -w)`.
Computing `w = sqrt(abs(b)) * sqrt(abs(c))` avoids overflow or underflow
in the intermediate product `b * c`. Entries above the blocks may have
any finite values.

A nonsquare matrix gives `Shape` first. Any infinite or NaN entry gives
`NonFinite` next. The function then returns `Shape` for a nonzero entry
below the first subdiagonal, consecutive nonzero subdiagonal entries,
or a 2 × 2 block that fails the rules above. Comparisons are exact, with
either sign of zero accepted. Checking the whole input takes O(n²) time.
The output uses O(n) space. Reducing a general [Hessenberg matrix](#hessenberg-reduction)
to Schur form remains separate work.

## Symmetric definite eigenproblems

Unreleased. `DefiniteEigen::new(&a, &b, kind)` uses the lower triangles
of two real symmetric matrices of the same size. B must be positive
definite. `values()` gives all eigenvalues in ascending order, including
repeats. Column j of `vectors()` belongs to value j.

| `kind` | Equation | Normalization | Reduced matrix for B = LLᵀ | Recover X from reduced columns Y |
| --- | --- | --- | --- | --- |
| 1 | Ax = λBx | XᵀBX ≈ I | L⁻¹AL⁻ᵀ | Solve LᵀX = Y |
| 2 | ABx = λx | XᵀBX ≈ I | LᵀAL | Solve LᵀX = Y |
| 3 | BAx = λx | XᵀB⁻¹X ≈ I | LᵀAL | X = LY |

For A = diag(6, −4) and B = diag(4, 9), type 1 gives −4/9 and 3/2.
Types 2 and 3 both give −36 and 24, with different column lengths.
The [caller](tests/definite.rt) checks the equations and the full
normalization matrix, including a pair for which AB and BA differ.

Select from a completed decomposition with either method below. Both
return `Result<DefiniteSubset, Error>` and preserve the computed order.
For m matches, `values()` has length m and `vectors()` is n × m.
Each selected column is copied from the same position as its value.

| Method | Selection | Returns `Shape` when |
| --- | --- | --- |
| `subset_by_index(low, high)` | Zero-based positions low through high, inclusive | low > high or high ≥ n |
| `subset_by_value(low, high)` | Every computed λ with low < λ ≤ high | low ≥ high or either bound is NaN |

For computed values [2, 2, 7], index bounds (1, 2) give [2, 7].
The interval (2, +∞] gives [7], and (−∞, 2] keeps both copies of 2.
Infinite endpoints are allowed. A valid interval with no matches gives
an n × 0 matrix. The [subset caller](tests/definite_subset.rt) checks
both selections against the original columns for all three forms.

A problem number outside 1 through 3, unequal sizes or a nonsquare
matrix gives `Shape`. Both inputs must be finite, including their unused
upper triangles. Nonfinite input gives `NonFinite`. A nonpositive or
nonfinite computed Cholesky pivot gives `NotPositive`. Empty pairs
return an empty spectrum and a 0 × 0 basis.

The solver uses triangular solves for type 1 and forms no inverse.
The contracts describe the rounded reduction, [symmetric eigensolver](#eigenvalues)
and column recovery, including finite results and ordering. Accuracy
depends on conditioning. The symmetric iteration can return
`NoConvergence`. Repeated values can give different bases of the same
eigenspace.

## Eigenvalues

| Call | Result |
| --- | --- |
| `symmetric_values(&matrix)` | All computed eigenvalues in ascending order, including repeats. |
| `symmetric_values_in(&matrix, low, high)` | Every computed value `x` with `low < x && x <= high`, in the same order. |
| `Eigen::new(&matrix)` | Eigenvalues and eigenvectors of a symmetric matrix. Only the lower triangle is read. |
| `values()` | The eigenvalues, smallest first. |
| `vectors()` | A matrix whose column `j` belongs to value `j`. Each has length one, and its sign can be either. |

Both values-only functions read the diagonal and lower triangle.
They skip the rotation table and eigenvector updates. The reduction still
uses a dense square workspace. Interval selection runs the full QR iteration
and sorts all values before filtering. Bounds apply to rounded values, so
near an endpoint rounding can affect which values are included.

For example, if the values are `[1, 2, 2]`, the interval `(1, 2]` returns
`[2, 2]`. Infinite bounds are allowed. Equal bounds select no values but
still run the solver. Reversed bounds or a NaN bound return `Shape` before
the matrix is examined.

All three solvers report `Shape` for a nonsquare matrix and `NonFinite`
if a lower-triangle cell or a computed value is infinite or NaN.
`NoConvergence` means that 30 QR steps did not separate the next eigenvalue.

## Symmetric square root

`symmetric_sqrt(&matrix)` returns the principal square root of a real
symmetric positive semidefinite matrix. For the result `root`,
`root.multiply(&root)` recovers the input up to rounding. For example, the
root of `[[5, -5], [-5, 10]]` is `[[2, -1], [-1, 3]]`.

The function calls [`Eigen::new`](#eigenvalues). It reads the diagonal and
the cells below it and treats the upper triangle as their mirror image.
Even NaN and infinity in the supplied upper triangle are ignored.

With eigenvectors `V` and eigenvalues `d`, the result is
`V diag(√d) Vᵀ`. For each `i ≤ j`, the sum starts at zero and adds
`(V[i,k] * sqrt(d[k])) * V[j,k]` in increasing order of `k`. Each operation
rounds to 64 bits. Copying the upper triangle to the lower makes the result
exactly symmetric. A 0 × 0 input gives a 0 × 0 result.

The eigensolver checks the shape first and can return `Shape`, `NonFinite`
or `NoConvergence`. Zero eigenvalues are allowed. Any negative computed
eigenvalue gives `NotPositive`, even if rounding made it slightly negative.
There is no cutoff. A nonfinite entry in the result gives `NonFinite`.

See the [sensor covariance example](examples/covariance.rt).

## Real matrix exponential

On `main` after 0.2.1, `matrix_exp(&a)` returns a dense approximation
to the matrix exponential. For constant rates in a linear system
`y' = A y`, evaluate `matrix_exp(&a.scale(t))` and apply the resulting
matrix to any number of initial states. The [tank example](examples/exchange.rt)
moves solute between two tanks. The exponential of a zero matrix is
the identity, including for a 0 × 0 input.

The algorithm and error order are as follows.

1. Reject a nonsquare input with `Shape`, then reject any NaN or infinity
   with `NonFinite`.
2. Halve every entry until the computed Frobenius norm is at most 1/64.
   If 32 halvings do not suffice, return `NoConvergence`. This limit
   applies even when the mathematical result would be finite.
3. For the scaled matrix X, form the degree-three Padé terms
   `V = 120 I + 12 X²` and `U = X (60 I + X²)`. Factor `V − U` once and
   solve `(V − U) R = V + U` for every column using checked LU.
   A missing pivot gives `Singular`. Nonfinite factors or answers give
   `NonFinite`.
4. Square R once per halving. Stop with `NonFinite` at the first
   square containing an infinity or NaN.

The contracts specify the rounded operations, scaling limit, solution
order and finite checks. They give no error bound. Repeated squaring
can magnify rounding errors. Underflow to zero is allowed.

## Errors

Both versions export the same six `Error` variants. You can copy and compare
them. The operation determines which checks run and in what order.

| Variant | What to check |
| --- | --- |
| `Shape` | Check dimensions, storage length and whether the cell count fits in `usize`. For `triangular_sqrt` and `triangular_log`, check for 2 × 2 Schur blocks. |
| `NotPositive` | Cholesky needs positive finite pivots. On main, `symmetric_sqrt` allows zero but rejects even a tiny negative computed eigenvalue. `triangular_sqrt`, `sqrt_2x2` and `triangular_log` reject zero eigenvalues. |
| `Singular` | Inspect the pivots or dependent columns. For a rank-deficient fit, consider [`Svd::solve`](#singular-values). |
| `NonFinite` | A checked value was infinite or NaN. Inspect the input and the scale of intermediate results. |
| `InvalidPenalty` | Supply a finite, nonnegative penalty for least squares. |
| `NoConvergence` | An iteration ran out of steps or a matrix function exceeded its range. For [`triangular_log`](#logarithm-near-the-identity), check the distance from identity. |

A successful `Lu::new` only checks the factorization. On both versions,
`Lu::solve` can still return `Ok` with infinite or NaN currents. Inspect
the result if finiteness matters, or use the finite variants on main.
A failed precondition such as an out-of-range `Matrix::row` is outside
this error model. Guard the call or use `Matrix::get` for a single cell.
