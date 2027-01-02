# Changelog

## Unreleased

- Select paired values and vector columns from [symmetric definite eigenproblems](API.md#symmetric-definite-eigenproblems) by inclusive index range or by value in (low, high].

## 0.3.0

- Solve all three [symmetric definite eigenproblems](API.md#symmetric-definite-eigenproblems)
  with `DefiniteEigen`, including metric-normalized columns.

- Compute [principal angles](API.md#principal-angles) between real column
  spaces, including rank-deficient inputs.

- Compute [left and right eigenvectors](API.md#nonsymmetric-eigenvectors)
  of real nonsymmetric matrices with separated roots, including complex
  conjugate pairs.

- Build [polynomial companions, Fiedler distance and Leslie population matrices](API.md#polynomial-distance-and-population-matrices)
  directly from slices of coefficients.

- Construct [Hadamard, full or reduced Helmert and forward Fourier matrices](API.md#transform-matrices)
  with three choices of Fourier normalization.

- Compute [orthonormal bases](API.md#singular-values) for the numerical
  range and right null space from an existing SVD. The current rank cutoff
  determines how many directions each method returns.

- Solve a [real Sylvester equation](API.md#real-sylvester-equation)
  in Schur blocks with up to four unknowns per local solve.

- Factor a real matrix of any shape with [column-pivoted QR](API.md#column-pivoted-qr)
  to look at its numerical rank.

- Solve a dense system with a condition estimate and error estimates per
  column with [`solve_expert`](API.md#expert-solve).

- Factor a real square matrix with [complete pivoting](API.md#complete-pivoting)
  and inspect both permutations.

- Solve a real symmetric Toeplitz system from its first column with
  [`solve_toeplitz`](API.md#symmetric-toeplitz-systems).

- Inspect [bandwidth, symmetry and Hermitian symmetry](API.md#matrix-structure)
  on real and complex matrices, with optional comparison tolerances.

- Factor a Hermitian positive definite matrix into L and its adjoint with
  [`ComplexMatrix::cholesky`](API.md#hermitian-cholesky).

- Check every coefficient and padding cell before factorization with
  [`BandLu::from_scipy_banded_checked`](API.md#import-a-scipy-band-table).
  The original constructor still ignores padding.

- Solve several complex right-hand sides together with
  [`ComplexLu::solve_matrix`](API.md#complex-lu), reusing one factorization.

- Reuse an existing LU factorization to solve Aᵀx = b or AᵀX = B
  with [`Lu::solve_transpose` and `Lu::solve_transpose_matrix`](tests/transpose_solve.rt).
  Both have checked variants that reject nonfinite results.

- Add [`Svd::complete`](API.md#singular-values), which gives both sides a
  whole orthonormal basis when some singular values are zero. `Svd::new`
  still leaves a column of zeros for each of them.

- Approximate the [principal logarithm near identity](API.md#logarithm-near-the-identity)
  with `Schur::triangular_log` for an upper triangular Schur form with
  positive diagonal. See the [half-hour exchange](examples/half_step.rt).

- Compute a [principal square root](API.md#square-root-from-a-schur-form)
  with `Schur::triangular_sqrt` when the Schur form is upper triangular
  with a strictly positive diagonal. The [guide](docs/README.md#split-a-linear-update-into-two-steps)
  shows how to check the result on a nonsymmetric matrix.

- Build a reusable QR factor from [successive blocks of rows](API.md#blocked-qr)
  with `BlockedQr`. The [sensor example](examples/stream_fit.rt) fits two
  responses and shows when to fall back to SVD.

- Compute a [real matrix exponential](API.md#real-matrix-exponential)
  with `matrix_exp`. The [tank example](examples/exchange.rt) applies
  one hour of exchange to an initial distribution of solute.

- Check whether the first Jacobi sweep would leave the rows unchanged
  in `Svd::new` for tall and wide matrices. The [measurements](benches/rectangular.md)
  show faster full-rank cases and the cost of the check on dependent rows.

- Compute the [real Schur form](API.md#real-schur-form) of a square matrix
  with `Schur::new`, including its orthogonal basis and standard 2 × 2
  blocks. See the [flow example](examples/basis.rt).

- Try [double-shift QR](API.md#double-shifts) for conjugate pairs and
  stalled single shifts with `Hessenberg::double_shift_eigenvalues`.

- Compute [nonsymmetric eigenvalues](API.md#bounded-nonsymmetric-eigenvalues)
  with `Hessenberg::eigenvalues` and a caller-supplied QR sweep budget.

- Read [isolated Hessenberg blocks](API.md#isolated-hessenberg-blocks)
  with `hessenberg_values`, including real roots and conjugate pairs
  with unequal diagonal entries.

- Import [SciPy band tables](API.md#import-a-scipy-band-table) with
  `BandLu::from_scipy_banded` or convert them with `pack_scipy_banded`.

- Add [`SingularValues`](API.md#singular-values) for singular values and
  numerical rank without building the Gram matrix or singular vectors.

- Add `symmetric_values` and `symmetric_values_in` for [all or selected
  symmetric eigenvalues](API.md#eigenvalues) without computing eigenvectors.

- Fit a [line from borrowed columns](examples/fit_view.rt) with
  `MatrixView::least_squares`. The design and response can share a table.

- Add `BandLu::from_tridiagonal` for [three diagonals with row exchanges](examples/pivoted.rt).
  Inspect the chosen rows with `pivot_rows` and the upper factor with `upper_band`.

- Multiply two borrowed rectangles with `MatrixView::multiply`. Either
  input can be transposed. See the [Gram matrix example](examples/gram.rt).

- Add `solve_lower_matrix` and `solve_upper_matrix` for [several target
  columns](examples/triangular.rt) with one dense triangular matrix.

- Multiply a borrowed rectangle or transpose by a vector with
  `MatrixView::apply`. Use `MatrixView::to_matrix` for an owned copy.
  See the [sensor example](examples/window.rt).

- Add [`MatrixView`](API.md#matrix-views) to slice, transpose and read
  rectangles without copying cells.

- Add `pack_lower_band` and `pack_upper_band` to extract compact bands
  from square matrices for [band solves with several targets](API.md#triangular-bands).

- Add `Lu::solve_finite` and `Lu::solve_matrix_finite`. Both return
  `Error::NonFinite` for an infinite or NaN answer. The original solves
  keep their behavior. See the [production forecast](examples/forecast.rt).

- Advance through the packed pivot rows during LU factorization.
  Each 36-column update now reads from fixed offsets in the current
  block. The arithmetic order and solver are unchanged.
  [Repeated solves](benches/workload-panel-update.md#reusing-the-factors) compare five
  widths against the two previous revisions.

- Specialize the row stride in 24-column LU solves. Reuse the same
  substitution routine and keep the blocks used for wider batches.
  [Repeated solves](benches/workload-batches.md#reusing-the-factors) compare five
  widths against the two previous revisions.

- Speed up wide solves with reusable LU factors and cache the largest
  magnitude during pivot selection. The public API and order of row
  operations stay the same.
  [Repeated solves](benches/workload-reuse.md#reusing-the-factors) compare five
  widths against the two previous revisions.

- Pack a final group of 16 columns when updating the trailing LU matrix.
  [Measurements across five sizes](benches/workload-pivot-strip.md) include separate
  timings for factorization and solve.

- Reuse the LU panel buffer to group pivot rows for 36-column updates.
  [Measurements across five sizes](benches/workload-pivot-rows.md) include separate
  timings for factorization and solve.

- Update 36 columns at a time in the trailing LU matrix and keep pivot
  selection in a separate function.
  See the [forecast comparison](benches/workload-columns.md) for timing ranges
  across five matrix sizes.

- Pack six active columns together for pivot selection and elimination.
  The [LU comparison](benches/workload-packed.md) shows timings and extra
  workspace at five matrix sizes.

- Handle a remaining block of 24 LU columns with a fixed loop bound.
  See the [forecast comparison](benches/workload-tail.md) at five sizes.

- Apply six LU row updates in blocks of 32 columns with a shorter
  final block. See the [production forecast](benches/workload-panels.md)
  for comparisons at five matrix sizes.

- Use a short loop for the remaining columns in each dense LU panel.
  Check the completed factors for nonfinite values in one pass without
  an early exit. The [production forecast](benches/workload-clear.md)
  compares the same solver at five matrix sizes.

- Carry the first updated entry into the next Givens rotation. Streaming
  least squares and reusable QR keep the same rotation order and still
  skip zero entries. The tests compare both paths across 19 row widths.

- Factor dense square matrices in panels of six columns. Update each
  trailing row in one pass. Forward and backward substitution also group
  six updates without changing arithmetic order. Pivot search keeps the
  leading value and elimination reads the diagonal once per column.
  Equal magnitudes still select the first row.

- Read real eigenvalues and conjugate pairs from [standard real Schur
  form](API.md#real-schur-eigenvalues) with `schur_values`.
  See the [damped oscillator example](examples/schur.rt).

- Compute the principal [symmetric square root](API.md#symmetric-square-root)
  with `symmetric_sqrt`, including matrices with zero eigenvalues.
  See the [sensor covariance example](examples/covariance.rt).
- Reduce a real square matrix to upper [Hessenberg form](API.md#hessenberg-reduction)
  and keep the orthogonal change of basis. See the [tank example](examples/hessenberg.rt).

- Factor compact bands on both sides of the diagonal with
  [`BandLu`](API.md#general-bands). Reuse the row swaps and multipliers
  for several target columns. See the [plate example](examples/plate.rt).
- Solve triangular bands with [`solve_lower_band` and
  `solve_upper_band`](API.md#triangular-bands). Store the diagonal and
  nearby entries in each row and solve for several columns at once.
  See the [rolling totals example](examples/rolling.rt).
- Factor three diagonals with [`TridiagonalLu`](API.md#tridiagonal-systems)
  and reuse the factor for several targets without building a dense matrix.
  See the [rod example](examples/tridiagonal.rt).
- Solve a lower or upper triangular system directly with [`solve_lower` or
  `solve_upper`](API.md#triangular-systems). The unused half of the matrix
  can contain any values. See the [weekly counts example](examples/triangular.rt).
- Reuse a QR factor across repeated responses to the same design with
  [`Qr`](API.md#repeated-responses-with-the-same-design). It stores the upper
  triangle and Givens rotations, exempts the first `free` columns from
  `penalty`, and leaves the factor unchanged across solves. See the
  [two-probe example](examples/qr.rt).

## 0.2.1

- Large matrices are faster, with the same results down to the last bit. At 500
  rows a Cholesky factor takes about a third of the time, solving a square
  system about 60%, and an inverse or a product about 70%.
- Proved code no longer needs a `logic` line in its build file to call the
  library.

## 0.2.0

- `Svd` for the singular values and vectors of any matrix. It also gives the
  rank, the condition number, the pseudo-inverse and the shortest least squares
  solution when columns depend on each other.
- `Eigen` is about 6 times faster at 200 rows and 4 to 5 times at 50. It now
  reduces the matrix to three diagonals and runs QR steps on those, instead of
  Jacobi's method. The last digits of a result can differ, and so can the sign
  of an eigenvector.
- The contract of `Eigen::new` describes the new steps. Proofs that looked
  inside the old `Found` or `Refused` need a change.

## 0.1.0

The first release.

- `Matrix` with sums, products, transposes, trace and norms.
- `Lu` for square systems, inverses and determinants.
- `Cholesky` for symmetric, positive definite systems.
- `least_squares`, with an optional penalty, and `Triangle` to fit one equation
  at a time.
- `Eigen` for the eigenvalues and eigenvectors of symmetric matrices.
- Every public function has a proved contract.
