"""Read the benchmark's combined build and executable log, emit CSV to stdout."""
from pathlib import Path
from statistics import median
import csv
import sys

sizes = [33, 64, 129, 193, 256]
workers = [1, 2, 4]
sequence = [(n, workers[(r + pos) % 3], r) for n in sizes for r in range(1, 7) for pos in range(3)]
markers = [
    'complete tiled Cholesky matches serial at budgets 1, 2 and 4',
    'Cholesky panels match serial factors at budgets 1, 2 and 4',
    'row tiles match serial dot products at budgets 1, 2 and 4',
    '90 paired whole Cholesky timings checked',
]
lines = Path(sys.argv[1]).read_text(errors='replace').splitlines()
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

out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow(('size budget pairs serial_median_ns tiled_median_ns serial_over_tiled_median '
              'min_ratio max_ratio serial_first_ratio tiled_first_ratio tiled_wins verdict '
              'serial_output_B packed_output_B serial_logical_peak_B tiled_logical_peak_B '
              'pair_logical_bound_B updated_cells run_peak_KiB').split())
for n in sizes:
    packed = n * (n + 1) // 2
    serial_peak = 3 * n * n + n
    tiled_peak = max((m+1)**2 + 3*m*m + packed - m*(m+1)//2 for m in range(n))
    pair_peak = 3*n*n + max(serial_peak, tiled_peak)
    cells = n * (n - 1) * (2*n - 1) // 6
    for w in workers:
        samples = [(s, t) for _, dim, budget, _, s, t in records if (dim, budget) == (n, w)]
        s, t = zip(*samples)
        ratios = [a / b for a, b in samples]
        odd, even = median(ratios[::2]), median(ratios[1::2])
        wins = sum(a > b for a, b in samples)
        losses = sum(a < b for a, b in samples)
        verdict = ('tiled' if wins >= 5 and min(odd, even) > 1 else
                   'serial' if losses >= 5 and max(odd, even) < 1 else 'mixed')
        out.writerow([n, w, len(samples), median(s), median(t),
                      *[f'{x:.7g}' for x in (median(ratios), min(ratios), max(ratios), odd, even)],
                      wins, verdict, 8*n*n, 8*packed, 8*serial_peak, 8*tiled_peak,
                      8*pair_peak, cells, peak or ''])
