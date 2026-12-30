# Seven terms per matrix update

The new [multiply loop](../matrices/src/lib.rt) cut median paired time
by 3.94% to 8.52% for five of the six products we measured. At
63 × 511 × 193, each version won six times. NumPy with OpenBLAS
had a lower median than either version on all six products.

Each pass adds seven terms to the destination row in their original
order. If four to six terms remain, the loop handles four together
before the scalar tail. This saves passes over the destination. For
an inner dimension of 511, the count falls from 130 to 73. The
[tests](../matrices/tests/main.rt) also exercise rounding and empty shapes.

## Measurements

Times are medians in milliseconds. A uses the previous four-term loop
at [d845af7](https://github.com/alexvresearch/rattle-linear-algebra/commit/d845af780842beec2cc1af741ada159c20273a89).
B uses seven terms. N uses NumPy. Change is the median of the twelve
within-round ratios B/A, expressed as a percentage above or below one.
Each product shape gives the rows, inner dimension and columns. The
unchanged Cholesky routines are controls for run-to-run variation.

| Shape | A (ms) | B (ms) | N (ms) | Change | B faster than A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128 × 128 × 128 | 0.2971 | 0.2732 | 0.1803 | -8.52% | 12/12 |
| 257 × 257 × 257 | 2.9013 | 2.7373 | 1.3975 | -4.25% | 12/12 |
| 512 × 512 × 512 | 19.3467 | 18.6494 | 11.1085 | -3.94% | 11/12 |
| 63 × 511 × 193 | 1.0072 | 1.0006 | 0.5874 | -0.05% | 6/12 |
| 769 × 65 × 127 | 0.8964 | 0.8364 | 0.5346 | -6.75% | 11/12 |
| 193 × 66 × 767 | 1.5653 | 1.4652 | 0.8264 | -6.82% | 11/12 |
| Cholesky 129 | 0.1384 | 0.1394 | 0.0596 | +2.13% | 4/12 |
| Cholesky 256 | 0.5644 | 0.5615 | 0.9385 | -1.19% | 7/12 |
| Cholesky 513 | 4.2565 | 4.2581 | 2.2145 | -0.13% | 7/12 |

Short products can cost more. In three separate exploratory runs
at 1,025 × 12 × 127 on the earlier base `032fffc`, the new version
took longer in 23 of 36 pairs. The median paired increase was 2.52%.
Both loops make three passes for that shape, grouping the terms as
7 + 4 + 1 and 4 + 4 + 4 respectively.

## Reproducing the comparison

Build both versions with the same [driver and inputs](dense.md#what-the-timers-include).
Use [dense.rt](dense.rt) in both checkouts and the same
[dense.py](dense.py) fixtures for NumPy. Run each of the six possible
orders once, then repeat in reverse order. Each call has two warm-ups.
Check the entire result on each run. The six product inputs and three
Cholesky inputs stay fixed across rounds.

We used one CPU in a translated Linux x86-64 container on an Apple M4 Pro,
Rattle with `-O3`, Python 3.12.16, NumPy 2.5.5 and one OpenBLAS
0.3.34.237.2 thread. These numbers describe this machine and workload.

<details>
<summary>All 324 measured times in nanoseconds</summary>

The values in each row follow the table above. The second column
records the order of the three programs that round.

```csv
round,order,program,p128,p257,p512,p63,p769,p193,c129,c256,c513
1,ABN,A,348209,2967678,20016614,1015171,912295,1567547,141126,585503,4343099
1,ABN,B,279792,2836969,19083611,1087004,870587,1524422,133626,556211,4311432
1,ABN,N,178000,1377796,11216374,581252,530710,812836,64626,1021170,2339634
2,ANB,A,294251,2810052,19893948,1012087,895336,1562589,138001,564586,4291474
2,ANB,N,180251,1392338,11114832,600877,551585,834420,59375,928836,2213425
2,ANB,B,272334,2726302,18576484,1002337,834378,1459131,254209,574127,4287974
3,BAN,B,271959,2747510,18545359,1016754,832837,1488630,139084,566252,4227307
3,BAN,A,298167,2864927,19349695,1005754,894795,1643339,136292,564085,4235640
3,BAN,N,180000,1398797,11102124,586502,538044,823128,59417,929253,2215633
4,BNA,B,274460,2746968,18686568,1006503,835795,1451214,138042,567585,4303515
4,BNA,N,180292,1395339,11062415,606085,537835,829587,59792,1008046,2432884
4,BNA,A,305626,2844427,19436738,1004920,903129,1575255,137834,565002,4238349
5,NAB,N,210084,1393755,11198791,608419,547043,845754,70000,943337,2678801
5,NAB,A,299251,2996261,23905379,1010046,893628,1606672,146625,564252,4274599
5,NAB,B,277084,2777969,18647943,1040087,860795,1499630,149876,551753,4391099
6,NBA,N,180875,1481422,11117874,588210,536044,925878,64042,960712,2783094
6,NBA,B,269835,2857260,18722527,1079379,913753,1471339,139042,563961,4292224
6,NBA,A,294959,2904344,19343654,1007545,895629,1744507,150334,635544,4300266
7,NBA,N,180084,1459422,11188749,608794,540336,865795,60917,1020587,2207383
7,NBA,B,273210,2734135,18666818,994462,861545,1458922,143334,577252,4306182
7,NBA,A,294251,2846886,19334320,992837,883128,1551297,134418,555293,4118973
8,NAB,N,181584,1396130,10964582,577960,530252,812587,58251,924295,2154424
8,NAB,A,302210,2898344,19023069,1048129,897212,1563089,138709,578294,4291724
8,NAB,B,273210,2740551,18650818,980462,823378,1434130,143250,557252,4134391
9,BNA,B,281043,2717010,18406984,992295,824712,1441297,158543,559002,4223016
9,BNA,N,184042,1455547,10880290,584919,530377,813003,57875,933754,2155174
9,BNA,A,295626,2953594,18991319,994920,883920,1550214,134793,570377,4204890
10,BAN,B,257918,2691468,18501067,974795,825795,1621089,137001,556252,4112849
10,BAN,A,308417,2931803,19356112,993254,897753,1591256,149001,563627,4162766
10,BAN,N,182125,1402589,10869789,579210,530877,812670,58417,916753,2156757
11,ANB,A,293793,2822552,19067862,1006795,898878,1553464,134500,557002,4125098
11,ANB,N,177251,1387796,11813335,585085,533210,852461,59292,962337,2364842
11,ANB,B,274710,2733844,18301650,987795,859170,1484630,139667,573336,4228182
12,ABN,A,296126,2906927,19333320,1048546,930170,1549797,141917,560586,4330475
12,ABN,B,270918,2729010,22185706,998837,837003,1441672,136625,554544,4188890
12,ABN,N,180084,1493172,10881081,641669,531461,817378,61001,927003,2160550
```

</details>
