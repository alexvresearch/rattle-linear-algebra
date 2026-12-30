"""Verify and stage the current strided or historical assembled benchmark."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
parser = ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
parser.add_argument("--assembled", action="store_true", help="read the earlier implementation from Git")
parser.add_argument("--repo", type=Path, default=here.parent, help="local Git checkout for --assembled")
args = parser.parse_args()

main = "check/src/main.rt"
names = [
    "MODULE.bazel", "check/BUILD.bazel", main, "product/BUILD.bazel",
    "product/proofs/Invariants.antt", "product/proofs/Lib.antt",
    "product/specs/Lib.antt", "product/src/lib.rt",
]
if args.assembled:
    revision = "9e09672fe29b3ad5d84c78b5dadff42682ca3ee8"
    files = {name: subprocess.check_output(
        ["git", "show", f"{revision}:examples/tiles/{name}"], cwd=args.repo
    ) for name in names}
    hashes = here / "driver.sha256"
else:
    names.append("product/proofs/Windows.antt")
    files = {name: (here.parent / name).read_bytes() for name in names}
    hashes = here / "strided.sha256"

driver = files[main].decode().replace("fn main() {", "fn comparison() {")
driver = driver.replace("use shared::Pool;",
                        "use shared::Pool;\nuse std::hint::black_box;\nuse std::time::Instant;")
files[main] = driver.encode() + b"\n" + (here / "bench.rt").read_bytes()

manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items()))
if manifest != hashes.read_text():
    raise SystemExit(f"The staged sources differ from {hashes.name}. See benchmark/README.md.")

args.destination.mkdir()
for name, data in files.items():
    path = args.destination / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
print(manifest, end="")
