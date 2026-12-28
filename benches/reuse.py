"""Time repeated solves with one factorization per process. See workload-reuse.md."""
import argparse
import hashlib
import json
import os
from pathlib import Path

from measure import rattle, summarize


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source(width):
    """Keep the inputs and printed result identical to the production forecast."""
    template = Path(__file__).with_name("workload.rt").read_text()
    first = "    let b = demand(768, 24);"
    last = "    let mut k = 0usize;"
    if template.count(first) != 1 or template.count(last) != 1:
        raise ValueError("Expected the original production forecast")
    return template[:template.index(first)] + f"""    let b = demand(768, {width});
    let factor = Lu::new(&a).unwrap();
    black_box(factor.solve_matrix(&b).unwrap());
    let start = Instant::now();
    let mut i = 0usize;
    while i < 15 {{
        black_box(factor.solve_matrix(&b).unwrap());
        i += 1;
    }}
    let output = black_box(factor.solve_matrix(&b).unwrap());
    let ns = start.elapsed().as_nanos() / 16;
    println!("{{}}", ns);
""" + template[template.index(last):]


def compare(task, programs, rounds):
    task.setup()
    _, expected = task.peer()
    names = list(programs)
    samples = []
    reference = None
    for i in range(-1, rounds):
        # Warm up once, then rotate both the starting point and direction.
        cycle, offset = divmod(max(i, 0), len(names))
        order = names[offset:] + names[:offset]
        if cycle % 2:
            order.reverse()
        times = {}
        for name in order:
            elapsed, lines = rattle(programs[name])
            if type(elapsed) is not int or elapsed <= 0:
                raise ValueError("Expected a positive time")
            check = task.check(lines, expected)
            result = digest("\n".join(lines).encode()), check
            if reference is None:
                reference = result
            if result != reference:
                raise ValueError("Solutions changed across programs or rounds")
            times[name] = elapsed
        if i >= 0:
            samples.append({"order": order, "elapsed_ns": times})
    timings = {k: [s["elapsed_ns"][k] for s in samples] for k in names}
    return {
        "right_hand_sides": task.MONTHS, "rows": task.N,
        "solves_per_sample": 16, "samples": samples,
        "summary_ns": {k: summarize(t) for k, t in timings.items()},
        "wins": {k: sum(x < y for x, y in zip(timings["after"], t))
                 for k, t in timings.items() if k != "after"},
        "check": reference[1], "output_sha256": reference[0],
        "binary_sha256": {k: digest(path.read_bytes()) for k, path in programs.items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int)
    parser.add_argument("before", type=Path, nargs="?")
    parser.add_argument("after", type=Path, nargs="?")
    parser.add_argument("--source", action="store_true", help="print the solve-only workload")
    parser.add_argument("--prior", type=Path)
    parser.add_argument("--rounds", type=int, default=24)
    args = parser.parse_args()
    if min(args.width, args.rounds) < 1:
        parser.error("Width and rounds must be positive")
    if args.source:
        print(source(args.width), end="")
        raise SystemExit
    if not args.before or not args.after:
        parser.error("Provide both executables or use --source")
    for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS",
                     "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[variable] = "1"
    import workload
    workload.MONTHS = args.width
    programs = {"before": args.before.resolve(), "after": args.after.resolve()}
    if args.prior:
        programs["prior"] = args.prior.resolve()
    print(json.dumps(compare(workload, programs, args.rounds), indent=2, allow_nan=False))
