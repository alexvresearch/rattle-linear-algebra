"""Stage a separate benchmark workspace and verify the measured source hashes."""
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit("usage: python3 stage.py NEW_DIRECTORY")

main = "check/src/main.rt"
files = {name: (here.parent / name).read_bytes() for name in (
    "MODULE.bazel", "check/BUILD.bazel", main, "product/BUILD.bazel",
    "product/proofs/Invariants.antt", "product/proofs/Lib.antt",
    "product/specs/Lib.antt", "product/src/lib.rt",
)}
driver = files[main].decode().replace("fn main() {", "fn comparison() {")
driver = driver.replace("use shared::Pool;",
                        "use shared::Pool;\nuse std::hint::black_box;\nuse std::time::Instant;")
files[main] = driver.encode() + b"\n" + (here / "bench.rt").read_bytes()

manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items()))
if manifest != (here / "driver.sha256").read_text():
    raise SystemExit("The staged sources differ from the measured driver. See benchmark/README.md.")

destination = Path(sys.argv[1])
destination.mkdir()
for name, data in files.items():
    path = destination / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
print(manifest, end="")
