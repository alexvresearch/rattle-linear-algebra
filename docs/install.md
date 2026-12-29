# Use Rattle Linear Algebra in a project

See [the export table](../API.md#choose-a-version) for the differences
between v0.2.1 and main and [the error guide](../API.md#errors) for the
checks each caller needs. A local path override uses the files on disk.
Both revisions declare version `0.2.1`, so the Bazel version alone cannot
tell you which exports you have.

## Try a program with Docker

Use Git, tar and Docker with Linux x86-64 and AVX2 support. On Apple silicon
the Linux container runs under translation. The community macOS port is untested.

```sh
git clone --branch v0.2.1 https://github.com/alexvresearch/rattle-linear-algebra.git
cd rattle-linear-algebra
./run examples/quickstart.rt
```

The [runner](../run) streams the sources to a pinned container and compiles
the program with `--unproved`. Put your own program under `examples/` and pass
its path to `./run`.

If you use `--unproved`, check the inputs to `Matrix::row` and
`Triangle::absorb` yourself. Neither method returns an error for a bad input.

- Before `matrix.row(i)`, check that `i < matrix.rows()`.
- Before `fit.absorb(&mut row)`, check that `row.len() == fit.size() + 1`.
  The last cell holds the response. The call may overwrite cells in the row.

## Use a compiler that you built

By default `./run` uses a [container image](https://github.com/rattle-tools/rattle-toolchain)
that the Rattle community built from
[anthropics/rattle at 3237c14](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56).
You don't have to trust that build. Bootstrap the compiler from the same
revision and point `RATTLE_SOURCE` at the checkout. Then neither the image
nor Docker is used.

This needs x86-64 Linux with AVX2. The [bootstrap](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source)
takes four to six hours on 12 cores and needs 32 GiB of memory, rustup, gcc
and Bazelisk installed as `bazel`.

```sh
git clone https://github.com/anthropics/rattle.git
git -C rattle checkout 3237c1496bb7566637d2bacf51c67d8c984d4e56
(cd rattle/antt && rustup target add x86_64-unknown-linux-musl)
(cd rattle/rattle && ./bootstrap.sh)
export RATTLE_SOURCE=$PWD/rattle
```

This library has only been tested with the container image so far.

From this repository, run a program and check the proofs.

```sh
./run examples/quickstart.rt
./run prove
```

The first run also compiles the standard library, and the first proof check
covers the logic and the standard library too.

## Import the Bazel library

Use an environment that can [build Rattle from source](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source).
The following example assumes three sibling directories.

```text
work/
  upstream/           # anthropics/rattle checkout
    antt/
    rattle/
    x86-model/
  rattle-linear-algebra/    # this repository
  sample/             # your application
    MODULE.bazel
    BUILD.bazel
    src/main.rt
```

Use [upstream revision 3237c14](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56)
for the tested toolchain. Keep the full checkout.
The build loads `//tests:defs.bzl`. The image used by `./run` omits
the upstream tests package. Point the module override at
`upstream/rattle` when importing the library.

In `sample/MODULE.bazel`, declare the local library.

```starlark
module(name = "sample")

bazel_dep(name = "rattle")
bazel_dep(name = "rattle_linear_algebra", version = "0.2.1")
local_path_override(
    module_name = "rattle_linear_algebra",
    path = "../rattle-linear-algebra",
)
```

In `sample/BUILD.bazel`, add the public target to your binary.

```starlark
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "sample",
    proved = False,
    deps = [
        "@rattle_linear_algebra//:linear_algebra",
        "@rattle//library/std",
    ],
)
```

From `sample/`, build the quick start as a separate application.

```sh
mkdir -p src
cp ../rattle-linear-algebra/examples/quickstart.rt src/main.rt
bazel build --override_module=rattle="$PWD/../upstream/rattle" //:sample
./bazel-bin/sample
```

The first line is `currents: 3.000 1.000 -8.000 A`. The module name is
`rattle_linear_algebra`, the target is `@rattle_linear_algebra//:linear_algebra`, and the
import in a Rattle file is `use linear_algebra::Matrix;`.

The sample application uses `proved = False`. The library itself is proved.
Run `./run prove` in the library checkout to check it.

## Call the library from proved code

The [circuit project](../examples/circuit) is a separate Bazel module.
Its [mesh library](../examples/circuit/mesh/src/lib.rt) factors the resistance
matrix, solves for the currents and computes the first voltage drop as a
cross-check. An empty circuit has no first loop, so `measure` returns
`Error::Shape` before calling `row(0)`. The prover checks the row bound
and that success gives one current per loop in a nonempty circuit.

Start in a fresh directory with the full, bootstrapped `upstream/` checkout
described above. Take the application from main. The v0.2.1 tag contains
the library it consumes, but predates this example.

```sh
git clone https://github.com/alexvresearch/rattle-linear-algebra.git source
cp -R source/examples/circuit .
git -C source worktree add --detach ../rattle-linear-algebra v0.2.1
cd circuit
bazel build --override_module=rattle="$PWD/../upstream/rattle" //mesh:mesh //meter:meter
./bazel-bin/meter/meter
```

The successful run prints one line.

```text
currents: 3.000 1.000 -8.000 A
```

The [meter executable](../examples/circuit/meter/src/main.rt) uses
`proved = False` for the runtime assertions and printing. It checks the
three currents and the first drop (30 V) to within 1e-12, and exercises
an empty circuit, a singular system and a short voltage vector. The
numerical tolerances are runtime checks. To repeat with the main library
snapshot, change only the external library checkout and rebuild.

```sh
git -C ../rattle-linear-algebra switch --detach 76855ed7baf02e1182f51e366c855270e6f026d5
bazel build --override_module=rattle="$PWD/../upstream/rattle" //mesh:mesh //meter:meter
./bazel-bin/meter/meter
```

### See the missing bound

From `circuit/`, build the negative fixture in a fresh sibling directory.
The build should fail on the `inside` precondition of `row(0)` because
the matrix could have zero rows.

```sh
(
  set -e
  mkdir ../unguarded
  cp -R MODULE.bazel mesh ../unguarded/
  cp unguarded.rt.txt ../unguarded/mesh/src/lib.rt
  cd ../unguarded
  bazel build --override_module=rattle="$PWD/../upstream/rattle" //mesh:mesh
)
```

The circuit depends only on the public target for linear algebra.
To name terms from the contracts, such as `Rattle.matrices.specs`, also
depend on `@rattle_linear_algebra//matrices`.
