# Contributing to Rattle Linear Algebra

## Run the checks

Use Docker with Linux x86-64 and AVX2. On Apple silicon it runs under
translation. The [runner](run) pins the Rattle image and streams the source
into it. To use your own build of the compiler instead, set
[`RATTLE_SOURCE`](docs/install.md#use-a-compiler-that-you-built).

| Command | What it checks |
| --- | --- |
| `./run pivots/tests/main.rt` | One test program |
| `./run test` | All test programs |
| `./run test-optimized` | Run the same tests with `-O3` and check their assertions. |
| `./run prove` | The proofs of the whole library |
| `./run check` | Tests, examples and proofs |
| `./run bench speed` | [Times of each operation](benches/README.md) |

Tests, examples and benchmarks are built without proofs, and the compiler
prints a note about it. Check the exit status of `./run prove` for the library.

## Change or add an operation

1. Write the contract first. It says what the function returns, when it
   fails and with which error. Every public function has one, without exceptions.
2. Test it against a plain loop or a known answer. Cover empty sizes, sizes
   that do not fit, NaN and infinity.
3. Update the [API reference](API.md) and the [changelog](CHANGELOG.md).
4. For a change in speed, run the benchmark before and after on the same machine.

The code is plain Rattle. No file uses the Rust dialect.

## Proof coverage

Every public function has a proved contract. The proofs also rule out bad
indices, integer overflow and panics in the library's own code.

The [public library](proofs/Invariants.antt) and its eight production crates
require termination proofs for every function. The public library includes
matrix views, complex arithmetic and solves. The other proofs cover
[factors](factors/proofs/Invariants.antt),
[matrices](matrices/proofs/Invariants.antt),
[pivots](pivots/proofs/Invariants.antt),
[rotations](rotations/proofs/Invariants.antt),
[squares](squares/proofs/Invariants.antt),
[spectra](spectra/proofs/Invariants.antt),
[singular](singular/proofs/Invariants.antt) and
[single](single/proofs/Invariants.antt). Forward loops count the rows, columns or cells left
to process. Back substitution uses the descending row counter itself.
A solve can still return an error, for example on a singular system.

| Crate | What its contracts say |
| --- | --- |
| [matrices](matrices/src/lib.rt) | Every cell of a sum, product or transpose, as the exact 64-bit operations in their order |
| [pivots](pivots/src/lib.rt) | Which row each round picks and what it leaves in each cell, every entry of an ordinary LU solve or inverse, the determinant and the scaling, rational solve and squaring steps of the matrix exponential |
| [factors](factors/src/lib.rt) | Cholesky, Thomas and pivoted band LU factors, including adjacent pivot bounds and three upper slots per row for pivoted tridiagonal systems and every entry of a `Cholesky::solve`, `TridiagonalLu::solve`, `BandLu::solve`, `solve_lower`, `solve_upper`, `solve_lower_matrix`, `solve_upper_matrix`, `solve_lower_band` or `solve_upper_band` result |
| [squares](squares/src/lib.rt) | Every rotation that takes in an equation, recorded rotations and replay for `Qr` and `BlockedQr`, and every entry of the fit |
| [spectra](spectra/src/lib.rt) | Each Givens rotation, both finite Hessenberg factors and the zeros below the first subdiagonal. For [`Schur`](spectra/src/basis.rt), every sweep and block rotation in both the matrix and the basis. For standard real Schur form, the block checks and the rounded real and imaginary parts in row order. For symmetric matrices, every QR step, the order of the values, the stopping condition and each finite entry of the principal square root |
| [singular](singular/src/lib.rt) | Every rotation, that the values are in order, and that the method stopped because a whole round found nothing to rotate. Also the rank, every entry of a solution and every cell of the pseudo-inverse |
| [rotations](rotations/src/lib.rt) | Every cell after two rows or columns are turned into each other, and an order that has each place once. Only the crates inside use it |

Dense LU packs up to six active columns in a temporary buffer. Pivot
swaps update both the matrix and the buffer. The [proofs](pivots/proofs/Lib.antt)
relate each packed column to the one-at-a-time elimination in the contract.
The [tests](pivots/tests/main.rt) compare the factors bit for bit and check
the row order through swaps and partially filled final panels.

For transpose solves, the contracts cover dimensions and shape errors.
The checked variants also guarantee finite entries on success.
The [transpose tests](tests/transpose_solve.rt) check numerical answers
and the direction of the permutation. The proof does not yet specify
each entry of a transpose solution.

For [complex LU](API.md#complex-lu), `ComplexLu::solve` specifies the
rounded substitution steps for one column. `ComplexLu::solve_matrix`
guarantees the output dimensions on success and `Error::Shape` when the
row count differs from the factor order. The `ComplexMatrix` invariant
ensures both planes have the same shape and finite entries. The
[batch tests](tests/complex_many.rt) check column placement, numerical
answers and rejection of the whole batch on overflow. The batch contract
does not specify each entry or every cause of failure.

The contracts for [dense](API.md#triangular-systems) and
[banded](API.md#triangular-bands) triangular solves cover the rounded
operations on the active entries, finite output and the order of error
checks. They give no bound on the distance from the real-valued solution.

The contracts for `Qr::new`, `replay` and `Qr::solve` cover `start_fault`
checks for penalty validity and `usize` overflow in `size + 1` and
`size * (size + 1)`, exact recorded Givens rotations, replay into a private
copy of the triangle where skipped rotations perform no arithmetic, exact
rounded back substitution, finite output on `Ok`, and the error condition at
the first failing column. They do not check matrix finiteness or rank during
`Qr::new`, and they give no bound on real-valued accuracy, speed or allocator
memory limits.

For [`BlockedQr`](API.md#blocked-qr), the contracts specify which
rotations each push records starting at the previous triangle, the
cumulative row boundaries and the consecutive response slices replayed
in insertion order. The [tests](squares/tests/main.rt) compare the results
with dense QR and reference coefficients from NumPy.

### What is not proved

Even a contract that gives the exact rounded result leaves open how near
it is to the true answer. That depends on the input, and only the tests look at it.
They multiply factors back together and solve for known answers. The proofs do
not cover speed or memory. They rely on the toolchain and its standard library.
