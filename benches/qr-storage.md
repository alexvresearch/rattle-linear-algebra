# Peak memory for reusable QR

For 262,144 rows and eight columns, fitting three responses from
[1,024-row blocks](qr_blocks.rt) used **16,000 KiB less peak resident
memory** than [building the full design](qr_dense.rt). The difference
was 15.625 MiB, about 4.8% of the dense process peak.

| Program | Input rows live at once | Peak RSS in KiB for runs 1–5 | Median KiB |
| --- | ---: | --- | ---: |
| `Qr` | 262,144 | 330764, 330764, 330764, 330764, 330764 | 330,764 |
| `BlockedQr` | 1,024 | 314764, 314764, 314764, 314764, 314764 | 314,764 |

Each of ten fresh processes printed the same 24 coefficient bit patterns.
The SHA-256 digest of stdout was
`88a64cf27d31de8ebc1db64186037588b3005ca5fdf3796462df4392abdb5325`.
The input and execution order within each program were deterministic.
The five identical high-water marks per binary show repeatability for
this one workload. They give no estimate of variability across other
data, shapes, allocators or machines. Peak RSS includes the whole process,
including runtime overhead. The difference cannot be attributed to a
specific allocation. We measured no timing or throughput here.

## What stays in memory

Both programs factor the same design with an unpenalized intercept and
a penalty of 0.125 on the seven other coefficients. They solve for three
responses in succession. Each program releases its input design before
building the first response.

- Dense QR holds 2,097,152 input `f64` cells (16 MiB) during construction.
  Blocked QR holds 8,192 at a time (64 KiB) and retains 256 descriptors,
  each with the end row and the vector of turns for that block.
- Both keep **2,097,152 rotation slots** across all rows, including slots
  for skipped rotations. Both use 72 triangle cells and a nine-cell scratch
  row during construction. A solve copies the triangle and reads a
  262,144-entry response (2 MiB).
- For a single response supplied with the rows, [`Triangle`](../docs/README.md#fit-one-equation-at-a-time)
  keeps the same 72 triangle cells and needs a nine-cell row. It stores
  no rotation history. Fitting a new response later requires reading
  the design again. We did not measure its RSS.

Blocking helps when you can discard each input block as soon as you
push it. Keeping the entire design for an SVD fallback removes that
advantage. The stored rotations still grow in proportion to rows times
columns. See the [fit guide](../docs/README.md#reuse-a-fit-as-blocks-arrive).

## Reproduce the comparison

Use a checkout containing both linked programs on `main` after 0.2.1.
We used the compiler image pinned in [toolchain.sh](../toolchain.sh)
(digest beginning `63a26ab8cb51`) and `-O3`. Build both executables
from the repository root in a temporary copy so the existing workload
stays intact.

```sh
work=$(mktemp -d)
git archive HEAD | tar -xf - -C "$work"
for name in qr_dense qr_blocks
do
    cp "$work/benches/$name.rt" "$work/benches/workload.rt"
    (cd "$work" && ./run build-workload) > "$work/$name"
    chmod +x "$work/$name"
done
```

Run the binaries in the same Linux x86-64 environment with AVX2.
The measured host was an Apple M4 Pro running a Linux AMD64 container
with Python 3.12, CPU affinity set to CPU 0, a 1,200 MiB memory limit
and an executable 800 MiB temporary filesystem. Compilation took place
separately. With both binaries in the current directory, this Python
snippet reports each child's Linux `ru_maxrss` and checks stdout. Reverse
the order every other pair to alternate which program runs first.

```python
import os
import subprocess
import tempfile

names = ("qr_dense", "qr_blocks")
reference = None
for pair in range(5):
    for name in (names if pair % 2 == 0 else names[::-1]):
        with tempfile.TemporaryFile() as output:
            with subprocess.Popen(["./" + name], stdout=output) as child:
                pid, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
                assert pid == child.pid and child.returncode == 0
                output.seek(0)
                result = output.read()
                if reference is None:
                    reference = result
                assert len(result.splitlines()) == 24 and result == reference
                print(name, usage.ru_maxrss)
```
