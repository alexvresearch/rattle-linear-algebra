"""Replay full forecasts and warmed solves on two revisions and SciPy."""
import argparse
from hashlib import sha256
import json
from math import comb
import os
from pathlib import Path
import platform
from statistics import median
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from measure import rattle, summarize

WIDTHS = (12, 24, 36, 48, 72)
COUNTS = {"fresh": 1, "reuse": 16}
CASES = {f"{mode}-{w}": (mode, w) for w in WIDTHS for mode in COUNTS}
SIDES = ("before", "after", "peer")
ROUNDS = 42
HERE = Path(__file__).resolve().parent


def source(mode, width):
    template = (HERE / "workload.rt").read_text()
    start = "    let b = demand(768, 24);"
    end = "    let mut k = 0usize;"
    if template.count(start) != 1 or template.count(end) != 1:
        raise ValueError("Unexpected forecast template")
    setup = ""
    call = "forecast(&a, &b)"
    if mode == "reuse":
        setup = "    let factor = Lu::new(&a).unwrap();\n"
        call = "factor.solve_matrix(&b).unwrap()"
    # Hold every output through the timer. Compare the whole batch outside it.
    count = COUNTS[mode]
    names = ["output"] + [f"other{i}" for i in range(1, count)]
    solves = "".join(f"    let {name} = black_box({call});\n" for name in names)
    checks = "".join(f"    same(&warm, &{name});\n" for name in names)
    return template[:template.index(start)] + f"""    let b = demand(768, {width});
{setup}    let warm = black_box({call});
    let start = Instant::now();
{solves}    let ns = start.elapsed().as_nanos();
{checks}    println!("{{}}", ns);
    println!("{mode} {width} {count}");
""" + template[template.index(end):] + """
fn same(expected: &Matrix, actual: &Matrix) {
    assert_eq!(actual.data().len(), expected.data().len());
    let mut i = 0usize;
    while i < actual.data().len() {
        assert_eq!(actual.data()[i].to_bits(), expected.data()[i].to_bits());
        i += 1;
    }
}
"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sources():
    return {key: sha256(source(*case).encode()).hexdigest() for key, case in CASES.items()}


def build(revision, out):
    rev = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
        cwd=HERE.parent, text=True).strip()
    out.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        archive = root / "inputs.tar"
        subprocess.run(["git", "archive", "-o", archive, rev], cwd=HERE.parent, check=True)
        subprocess.run(["tar", "-xf", archive], cwd=root, check=True)
        runner = (root / "run").read_text()
        if not all(flag in runner for flag in ("-O3", "--unproved", "compile benches/workload.rt release")):
            raise ValueError("Check release flags and workload entry point")
        compiler = subprocess.check_output(
            ["sh", "-ec", '. ./toolchain.sh; if test -n "${RATTLE_SOURCE-}"; then '
             'echo "$RATTLE_SOURCE/build/rattle"; '
             'else echo "$image"; fi'], cwd=root, text=True).strip()
        if os.getenv("RATTLE_SOURCE"):
            compiler = "sha256:" + digest(Path(compiler))
        if not compiler:
            raise ValueError("Missing compiler identity")
        manifest = {"revision": rev, "compiler": compiler, "flags": ["--unproved", "-O3"],
                    "compile_sha256": sha256(runner.split('case "${1-example}"')[0].encode()).hexdigest(),
                    "source_sha256": sources(),
                    "binary_sha256": {}}
        for key, case in CASES.items():
            (root / "benches/workload.rt").write_text(source(*case))
            path = out / key
            with path.open("wb") as stream:
                subprocess.run(["./run", "build-workload"], cwd=root, stdout=stream, check=True)
            path.chmod(0o755)
            manifest["binary_sha256"][key] = digest(path)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def verify(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    if (not re.fullmatch("[a-f0-9]{40}", manifest["revision"])
            or not manifest["compiler"] or manifest["flags"] != ["--unproved", "-O3"]):
        raise ValueError("Invalid build metadata")
    if manifest["source_sha256"] != sources() or manifest["binary_sha256"] != {
            key: digest(folder / key) for key in CASES}:
        raise ValueError("Source or executable changed, rebuild both revisions")
    return manifest


def order(i):
    cycle, offset = divmod(i, len(SIDES))
    sides = SIDES[offset:] + SIDES[:offset]
    return sides[::-1] if cycle % 2 else sides


def decode(mode, width, lines):
    if not lines or lines[0] != f"{mode} {width} {COUNTS[mode]}":
        raise ValueError("Wrong workload, width or solve count")
    return lines[1:]


def peer(task, mode):
    a, b = task.inputs()
    factor = task.lu_factor(a) if mode == "reuse" else None

    def solve():
        return task.lu_solve(factor if mode == "reuse" else task.lu_factor(a), b)

    warm = solve()
    start = perf_counter_ns()
    outputs = [solve() for _ in range(COUNTS[mode])]
    elapsed = perf_counter_ns() - start
    if any(not task.np.array_equal(x, warm) for x in outputs):
        raise ValueError("Inconsistent SciPy output")
    return elapsed, (a, b, outputs[0])


def trial(task, programs, key, sides):
    mode, task.MONTHS = CASES[key]
    times, printed = {}, {}
    for side in sides:
        if side == "peer":
            times[side], expected = peer(task, mode)
        else:
            times[side], lines = rattle(programs[side] / key)
            printed[side] = decode(mode, task.MONTHS, lines)
        if type(times[side]) is not int or times[side] <= 0:
            raise ValueError("Expected positive batch time")
    if printed["before"] != printed["after"]:
        raise ValueError("Printed production values changed")
    lines = printed["before"]
    return {"order": sides, "elapsed_ns": times, "check": task.check(lines, expected),
            "output_sha256": sha256(("\n".join(lines) + "\n").encode()).hexdigest()}


def stats(samples):
    if len(samples) != ROUNDS:
        raise ValueError("Expected 42 rounds")
    for i, sample in enumerate(samples):
        times = sample["elapsed_ns"]
        if (tuple(sample["order"]) != order(i) or set(times) != set(SIDES)
                or any(type(t) is not int or t <= 0 for t in times.values())):
            raise ValueError("Invalid order or times")
    times = {s: [row["elapsed_ns"][s] for row in samples] for s in SIDES}
    deltas = [a - b for a, b in zip(times["after"], times["before"])]
    wins = sum(d < 0 for d in deltas)
    losses = sum(d > 0 for d in deltas)
    n = wins + losses
    # Exact two-sided paired sign test excluding ties.
    p = min(1, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / 2**n)
    diff = median(times["after"]) - median(times["before"])
    return {"summary_ns": {s: summarize(t) for s, t in times.items()},
            "wins": wins, "losses": losses, "sign_p": p,
            "faster": wins > losses and p < 0.05 and diff < 0,
            "slower": losses > wins and p < 0.05 and diff > 0,
            "possible_slowdown": diff > 0 or losses > wins}


def screen(runs):
    if len(runs) != 2 or any(set(run) != set(CASES) for run in runs):
        raise ValueError("Expected two runs over every width and mode")
    summaries = [{key: stats(samples) for key, samples in run.items()} for run in runs]
    hold, regressions = [], []
    for key in CASES:
        pair = [s[key] for s in summaries]
        if all(r["slower"] for r in pair):
            regressions.append(key)
        elif any(r["possible_slowdown"] for r in pair):
            hold.append(key)
    target = [s["fresh-24"] for s in summaries]
    passed = not hold and not regressions and all(t["faster"] for t in target)
    return {"summary": summaries, "hold": hold, "regressions": regressions,
            "forecast_pass": passed, "matches_peer": passed and all(
                t["summary_ns"]["after"]["median"] <= t["summary_ns"]["peer"]["median"]
                for t in target)}


def environment(task):
    blas = {}
    for module in task.np, task.scipy:
        info = module.__config__.CONFIG["Build Dependencies"]["blas"]
        blas[module.__name__] = {key: info[key] for key in ("name", "version")}
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        pools = None
    else:
        pools = [{k: pool[k] for k in ("internal_api", "version", "num_threads")}
                 for pool in threadpool_info()]
        if any(p["num_threads"] != 1 for p in pools):
            raise ValueError("Expected one thread per pool")
    return {"python": platform.python_version(), "platform": platform.platform(),
            "cpus": os.cpu_count(), "load": os.getloadavg(), "blas": blas,
            "thread_pools": pools, "driver_sha256": {
                name: digest(HERE / name) for name in ("forecast.py", "workload.py", "measure.py")}}


def run(args):
    threads = {name: "1" for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "BLIS_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS")}
    os.environ.update(threads)
    import workload as task
    if not args.host.strip() or not args.translation.strip():
        raise ValueError("Supply host and translation")
    programs = {"before": args.before.resolve(), "after": args.after.resolve()}
    builds = {name: verify(path) for name, path in programs.items()}
    for field in "compiler", "flags", "compile_sha256":
        if builds["before"][field] != builds["after"][field]:
            raise ValueError(f"Builds differ in {field}")
    if not args.smoke and builds["before"]["revision"] == builds["after"]["revision"]:
        raise ValueError("Supply distinct revisions or use --smoke")
    report = {"host": args.host, "translation": args.translation, "threads": threads,
              "builds": builds, "environment": environment(task), "workload": task.describe(),
              "batch_sizes": COUNTS, "runs": [], "smoke": args.smoke}
    report["workload"]["months"] = WIDTHS
    hashes = {}
    for repeat in range(1 if args.smoke else 2):
        samples = {}
        for key in reversed(CASES) if repeat else CASES:
            print(f"Run {repeat + 1} {key}", file=sys.stderr)
            samples[key] = []
            for i in range(-1, 0 if args.smoke else ROUNDS):
                sample = trial(task, programs, key, order(max(0, i)))
                width = CASES[key][1]
                if hashes.setdefault(width, sample["output_sha256"]) != sample["output_sha256"]:
                    raise ValueError("Printed output changed between modes or rounds")
                if args.smoke or i >= 0:
                    samples[key].append(sample)
        report["runs"].append(samples)
    if {name: verify(path) for name, path in programs.items()} != builds:
        raise ValueError("Builds changed during comparison")
    if not args.smoke:
        report["screen"] = screen(report["runs"])
    report["errors"] = 0
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    generate = commands.add_parser("source")
    generate.add_argument("mode", choices=COUNTS)
    generate.add_argument("width", type=int, choices=WIDTHS)
    compile_pair = commands.add_parser("build")
    compile_pair.add_argument("revision")
    compile_pair.add_argument("out", type=Path)
    measure = commands.add_parser("run")
    measure.add_argument("before", type=Path)
    measure.add_argument("after", type=Path)
    measure.add_argument("--host", required=True)
    measure.add_argument("--translation", required=True)
    measure.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.action == "source":
        print(source(args.mode, args.width), end="")
    elif args.action == "build":
        build(args.revision, args.out)
    else:
        report = run(args)
        print(json.dumps(report, indent=2, allow_nan=False))
        if not args.smoke and not report["screen"]["forecast_pass"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
