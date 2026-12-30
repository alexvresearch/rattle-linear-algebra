"""Validate full run and summarize only observed timing records."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv
import sys

products = [(33, 24, 16), (97, 64, 49), (193, 128, 97), (257, 192, 161)]
steps = [33, 129, 513, 1025]
shapes = [(0, *shape, 8) for shape in products] + [(1, n, n, n, 16) for n in steps]
expected = {(kind, m, k, n, w, g) for kind,m,k,n,g in shapes for w in (1,2,4)}
lines = Path(sys.argv[1]).read_text().splitlines()
markers = ['Cholesky panels match serial factors at budgets 1, 2 and 4',
           'row tiles match serial dot products at budgets 1, 2 and 4',
           '144 paired row tile timings checked']
for marker in markers:
    if lines.count(marker) != 1:
        raise SystemExit('missing or repeated marker: ' + marker)
pairs = defaultdict(dict)
order = []
for line in lines:
    if not line.startswith('tilepair '):
        continue
    kind, m, k, n, w, g, r, count, serial, ready, assembled = map(int, line.split()[1:])
    key = kind, m, k, n, w, g
    planned = 1 if w == 1 or m//g < 2 else min(w*8, m//g)
    if (key not in expected or count != planned or r in pairs[key] or
        not 1 <= r <= 6 or min(serial, ready) <= 0 or ready > assembled):
        raise SystemExit('unexpected pair: ' + line)
    pairs[key][r] = serial, ready, assembled, count
    order.append((key, r))
sequence = [((kind,m,k,n,(1,2,4)[(r+pos)%3],g), r) for kind,m,k,n,g in shapes
            for r in range(1,7) for pos in range(3)]
if order != sequence:
    raise SystemExit('missing, reordered or duplicate sample records')
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow('kernel m k n workers grain tiles input_B output_B serial_payload_B tiled_assembly_payload_B pair_payload_B median_serial_ns median_ready_ns median_assembled_ns paired_ready_x paired_assembled_x min_x max_x serial_first_x tiled_first_x wins_total verdict'.split())
for key in sorted(expected):
    kind,m,k,n,w,g = key
    s,t,a,counts = zip(*(pairs[key][i] for i in range(1,7)))
    payload = 8 * (m*m + m if kind else m*k + k*n)
    out = 8*m*n
    speed = [x/y for x,y in zip(s,a)]
    early = [x/y for x,y in zip(s,t)]
    odd,even = median(speed[::2]),median(speed[1::2])
    wins = sum(x > 1 for x in speed)
    verdict = 'tiled' if wins >= 5 and min(odd,even) > 1 else (
        'serial' if sum(x < 1 for x in speed) >= 5 and max(odd,even) < 1 else 'mixed')
    writer.writerow(['panel' if kind else 'product', m,k,n,w,g,counts[0],
        payload,out,payload+out,payload+2*out,payload+3*out,
        median(s),median(t),median(a),
        *[f'{x:.5f}' for x in [median(early),median(speed),min(speed),max(speed),odd,even]],
        wins,verdict])
