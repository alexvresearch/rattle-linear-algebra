<p align="center">
  <img src="assets/matrix.svg" width="96" alt="">
</p>
<h1 align="center">Linear algebra for Rattle</h1>
<p align="center">Solve equations, fit data and find eigenvalues, with every function proved.</p>
<p align="center">
  <a href="https://github.com/alexvresearch/rattle-linear-algebra/releases/latest"><img src="https://img.shields.io/github/v/release/alexvresearch/rattle-linear-algebra" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/alexvresearch/rattle-linear-algebra" alt="Apache License 2.0"></a>
</p>
<p align="center">
  <strong><a href="#quick-start">Quick start</a></strong> ·
  <a href="docs/README.md">Documentation</a> ·
  <a href="API.md">API reference</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#contributing">Get help</a>
</p>

**rattle-linear-algebra** works on dense and banded matrices of 64-bit
floats in [Rattle](https://github.com/anthropics/rattle).

- **Hermitian Cholesky** with [`ComplexMatrix::cholesky`](API.md#hermitian-cholesky)
- **Complex products and adjoints** with [`ComplexMatrix`](docs/README.md#compare-complex-signals)
- **Square systems** with `Lu`, plus inverses and determinants
- **Banded systems** with row swaps and multiple targets using [`BandLu`](API.md#general-bands) on `main`
- **Complete pivoting** with [`FullPivLu`](API.md#complete-pivoting) on `main`
- **Symmetric Toeplitz systems** from [one column](API.md#symmetric-toeplitz-systems) on `main`
- **Tridiagonal systems** from [three slices](API.md#tridiagonal-systems) with optional row exchanges on `main`
- **Symmetric, positive definite systems** with `Cholesky`
- **Triangular systems** with one or more target columns using
  [dense triangles](API.md#triangular-systems) or [compact bands](API.md#triangular-bands) on `main`
- **Least squares**, all at once, one equation at a time, or reused across
  responses with [`Qr`](API.md#repeated-responses-with-the-same-design) or
  [`BlockedQr`](docs/README.md#reuse-a-fit-as-blocks-arrive) on `main`
- **Singular values**, rank and pseudo-inverse of any matrix, and least squares
  when columns depend on each other
- **Hessenberg reduction** of real square matrices with [`Hessenberg`](API.md#hessenberg-reduction) on `main`
- **Real Schur form** of any real square matrix, with its orthogonal basis, with [`Schur`](API.md#real-schur-form) on `main`
- **Eigenvalues** of matrices already in standard real Schur form with [`schur_values`](API.md#real-schur-eigenvalues) on `main`
- **Eigenvalues and eigenvectors** of symmetric matrices
- **Real matrix exponentials** with [`matrix_exp`](API.md#real-matrix-exponential) on `main`
- **Matrix square roots** of symmetric positive semidefinite matrices with
  [`symmetric_sqrt`](API.md#symmetric-square-root) on `main`
- **Principal square roots** with
  [`Schur::triangular_sqrt`](docs/README.md#split-a-linear-update-into-two-steps)
  when the Schur form is upper triangular with a positive diagonal

Every public function has a [proved contract](CONTRIBUTING.md#proof-coverage).
Coverage varies by function. For example, the single-column complex LU
contract specifies each rounded solution entry. The multi-column contract
covers output dimensions and rejection of a wrong row count. Tests check
numerical accuracy, including [both loads in a three-node network](tests/complex_many.rt).

[Version 0.3.0](CHANGELOG.md) includes the features marked as available on main.

## Quick start

You need Docker with Linux x86-64 and AVX2. On Apple silicon it runs under
translation. You can also [use a compiler that you built](docs/install.md#use-a-compiler-that-you-built).

```sh
git clone --branch v0.3.0 https://github.com/alexvresearch/rattle-linear-algebra.git
cd rattle-linear-algebra
./run
```

The [example](examples/quickstart.rt) finds the currents in a circuit with
three loops that share resistors.

```rust
use linear_algebra::{Lu, Matrix, dot};

fn main() {
    let resistances = Matrix::new(3, 3, vec![
        11.0, -3.0, 0.0,
        -3.0, 6.0, -1.0,
        0.0, -1.0, 3.0,
    ]).unwrap();
    let volts = [30.0, 5.0, -25.0];

    let factor = Lu::new(&resistances).unwrap();
    let amps = factor.solve(&volts).unwrap();

    println!("currents: {:.3} {:.3} {:.3} A", amps[0], amps[1], amps[2]);
    println!("power: {:.3} W", dot(&volts, &amps).unwrap());
    println!("determinant: {:.1}", factor.determinant());
}
```

```text
currents: 3.000 1.000 -8.000 A
power: 295.000 W
determinant: 160.0
```

To use it in a project, [add the Bazel module](docs/install.md#import-the-bazel-library).

## Examples

| Task | Example |
| --- | --- |
| Find the currents in a circuit | [Quick start](examples/quickstart.rt) |
| Find steady temperatures on a plate (main) | [General bands](examples/plate.rt) |
| Solve a tridiagonal system with a zero leading pivot (main) | [Row exchanges](examples/pivoted.rt) |
| Find temperatures along a rod (main) | [Tridiagonal systems](examples/tridiagonal.rt) |
| Recover weekly counts from running totals (main) | [Triangular systems](examples/triangular.rt) |
| Recover daily orders for two shops from rolling totals (main) | [Triangular bands](examples/rolling.rt) |
| Fit a line to the length of a spring | [Trend](examples/trend.rt) |
| Compute a Gram matrix from two selected columns (main) | [Signal cross-products](examples/gram.rt) |
| Average selected sensor readings without copying the table (main) | [Matrix views](examples/window.rt) |
| Fit two sensor trends to the same times (main) | [Two probes](examples/qr.rt) |
| Fit data when two columns say the same thing | [Overlap](examples/overlap.rt) |
| Recover a rate matrix from hourly exchange | [Half-hour exchange](examples/half_step.rt) |
| See whether a circulating flow settles (main) | [Real Schur form](examples/basis.rt) |
| Track water between three tanks in a new basis (main) | [Hessenberg reduction](examples/hessenberg.rt) |
| Find how weights on springs swing | [Axes](examples/axes.rt) |

Run one with `./run examples/trend.rt`. The [guide](docs/README.md#choose-a-method)
helps to choose a method.

## Benchmarks

For a [24-month production forecast](benches/workload-panel-update.md), Rattle
factored a 768-row system and solved for all 24 months in 18.47–18.52 ms.
SciPy took 16.11–16.24 ms. These ranges span the medians of three seven-round
runs. At 1,024 rows Rattle finished ahead of SciPy on both runs.
See the [measurements at five sizes](benches/workload-panel-update.md#other-matrix-sizes)
and [repeated solves](benches/workload-panel-update.md#reusing-the-factors). When reusing
the factors, the 24-column solve took 1.875 ms compared with
1.897 ms in the previous revision. Solves with 48 and 72 columns took
3.660 and 5.568 ms respectively.

The earlier comparisons below use **milliseconds** on one core. NumPy calls OpenBLAS,
which is tuned by hand for each processor.

| Operation | Size | Rattle | NumPy |
| --- | --- | ---: | ---: |
| Multiply | 200 × 200 | 1.17 | 0.59 |
| Solve a square system | 200 × 200 | 0.61 | 0.28 |
| Inverse | 200 × 200 | 1.70 | 0.93 |
| Cholesky factor | 200 × 200 | 0.27 | 0.15 |
| Least squares | 800 × 40 | 1.20 | 2.35 |
| Least squares by singular values | 800 × 40 | 1.25 | 2.26 |
| Singular values and vectors | 200 × 200 | 29.1 | 14.1 |
| Eigenvalues and eigenvectors | 200 × 200 | 12.8 | 7.1 |

NumPy is about twice as fast on square matrices, and up to 4 times as fast for
eigenvalues and singular values of large ones. Least squares on a tall
table is faster here. NumPy always finds singular values for it, so the second
of the two rows is the like-for-like one.

These are the best of 15 runs, or 9 for eigenvalues and singular values, in
Linux x86-64 Docker under Rosetta on an Apple M4 Pro. [Other sizes and how to run them](benches/README.md)

## Documentation

[Guide](docs/README.md) · [API reference](API.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

## Contributing

[Report a bug](https://github.com/alexvresearch/rattle-linear-algebra/issues) or
read the [contribution guide](CONTRIBUTING.md) for local tests and proof checks.

## License

Copyright 2026 [alexvresearch](https://github.com/alexvresearch). Licensed under the [Apache License 2.0](LICENSE).
