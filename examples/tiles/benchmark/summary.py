"""Read the benchmark's combined build and executable log, emit CSV to stdout."""
from pathlib import Path
from statistics import median
import csv
import sys
from argparse import ArgumentParser

sizes = [33, 64, 129, 193, 256]
workers = [1, 2, 4]
sequence = [(n, workers[(r + pos) % 3], r) for n in sizes for r in range(1, 7) for pos in range(3)]
markers = [
    'complete tiled Cholesky matches serial at budgets 1, 2 and 4',
    'Cholesky panels match serial factors at budgets 1, 2 and 4',
    'row tiles match serial dot products at budgets 1, 2 and 4',
    '90 paired whole Cholesky timings checked',
]
parser = ArgumentParser(description=__doc__)
parser.add_argument('log', type=Path)
parser.add_argument('--assembled', action='store_true', help='use the earlier assembly storage model')
parser.add_argument('--baseline', type=Path, default=Path(__file__).with_name('sample.txt'),
                    help='assembled run for comparison with a strided run')
args = parser.parse_args()


def read_run(path):
    lines = path.read_text(errors='replace').splitlines()
    for text in markers:
        if lines.count(text) != 1:
            raise SystemExit('missing or repeated marker: ' + text)
    records = []
    peak = None
    for idx, line in enumerate(lines):
        if line.startswith('factor_peak_kib '):
            if peak is not None:
                raise SystemExit('more than one process high-water mark')
            peak = int(line.split()[1])
            if peak < 0:
                raise SystemExit('negative process high-water mark')
            continue
        if not line.startswith('factorpair '):
            continue
        n, w, r, serial, tiled = map(int, line.split()[1:])
        if min(serial, tiled) <= 0:
            raise SystemExit('nonpositive timing: ' + line)
        records.append((idx, n, w, r, serial, tiled))
    if [row[1:4] for row in records] != sequence:
        raise SystemExit('missing, duplicated or reordered measurements')
    if not lines.index(markers[0]) < lines.index(markers[1]) < lines.index(markers[2]) < records[0][0] < records[-1][0] < lines.index(markers[3]):
        raise SystemExit('measurement outside preflight and completion markers')

    return {(n, w, r): (s, t) for _, n, w, r, s, t in records}, peak


def changes(previous, current, old_bytes, new_bytes):
    # Matching round numbers aligns execution order across separate runs.
    serial, tiled = zip(*previous)
    elapsed = [old[1] / new[1] for old, new in zip(previous, current)]
    control = [old[0] / new[0] for old, new in zip(previous, current)]
    relative = [a / b for a, b in zip(elapsed, control)]
    return [median(serial), median(tiled), old_bytes, old_bytes - new_bytes,
            *[f'{median(xs):.7g}' for xs in (elapsed, control, relative, elapsed[::2], elapsed[1::2])]]


records, peak = read_run(args.log)
extra = []
if not args.assembled:
    baseline, _ = read_run(args.baseline)
    if records == baseline:
        raise SystemExit('same timings as the assembled baseline, use --assembled for an assembled run')
    extra = ('assembled_serial_ns assembled_tiled_ns assembled_logical_peak_B logical_reduction_B '
             'old_over_new_tiled_median old_over_new_serial_median relative_gain_median '
             'old_over_new_tiled_serial_first old_over_new_tiled_tiled_first').split()
elif records == read_run(Path(__file__).with_name('strided.txt'))[0]:
    raise SystemExit('remove --assembled for the strided sample')

out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow(('size budget pairs serial_median_ns tiled_median_ns serial_over_tiled_median '
              'min_ratio max_ratio serial_first_ratio tiled_first_ratio tiled_wins verdict '
              'serial_output_B packed_output_B serial_logical_peak_B tiled_logical_peak_B '
              'pair_logical_bound_B updated_cells run_peak_KiB').split() + extra)
for n in sizes:
    packed = n * (n + 1) // 2
    serial_peak = 3 * n * n + n
    assembled_peak = n*n + 3*(n-1)**2 + n
    tiled_peak = assembled_peak if args.assembled else 2*n*n + packed
    pair_peak = 3*n*n + max(serial_peak, tiled_peak)
    cells = n * (n - 1) * (2*n - 1) // 6
    for w in workers:
        samples = [records[n, w, r] for r in range(1, 7)]
        s, t = zip(*samples)
        ratios = [a / b for a, b in samples]
        odd, even = median(ratios[::2]), median(ratios[1::2])
        wins = sum(a > b for a, b in samples)
        losses = sum(a < b for a, b in samples)
        verdict = ('tiled' if wins >= 5 and min(odd, even) > 1 else
                   'serial' if losses >= 5 and max(odd, even) < 1 else 'mixed')
        comparison = []
        if not args.assembled:
            previous = [baseline[n, w, r] for r in range(1, 7)]
            comparison = changes(previous, samples, 8*assembled_peak, 8*tiled_peak)
        out.writerow([n, w, len(samples), median(s), median(t),
                      *[f'{x:.7g}' for x in (median(ratios), min(ratios), max(ratios), odd, even)],
                      wins, verdict, 8*n*n, 8*packed, 8*serial_peak, 8*tiled_peak,
                      8*pair_peak, cells, peak or ''] + comparison)
