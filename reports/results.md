# Local replay results

Generated from archived records and reconstructed selection inputs.

## Scope

12 completed workloads, 8 distinct upstream repairs and 144 measured runs. Three timing repeats are not three independent bugs.

## Selection and wall time

Ratio is full-scope median / strategy median; greater than 1 means faster in this sample.

| Workload | Strategy | Selected / scope | Median seconds | Ratio | Missed failure nodes (each repeat) |
|---|---|---:|---:|---:|---|
| [more-itertools-numeric-range-full](../experiments/local-v1/more-itertools-numeric-range-full) | full | 771 / 771 | 32.057 | 1.00x | 0/0/0 |
| [more-itertools-numeric-range-full](../experiments/local-v1/more-itertools-numeric-range-full) | filename | 626 / 771 | 13.887 | 2.31x | 0/0/0 |
| [more-itertools-numeric-range-full](../experiments/local-v1/more-itertools-numeric-range-full) | change_aware | 771 / 771 | 33.050 | 0.97x | 0/0/0 |
| [more-itertools-numeric-range-full](../experiments/local-v1/more-itertools-numeric-range-full) | testmon | 5 / 771 | 3.624 | 8.85x | 0/0/0 |
| [more-itertools-numeric-range-serial](../experiments/local-v1/more-itertools-numeric-range-serial) | full | 759 / 759 | 28.240 | 1.00x | 0/0/0 |
| [more-itertools-numeric-range-serial](../experiments/local-v1/more-itertools-numeric-range-serial) | filename | 614 / 759 | 9.687 | 2.92x | 0/0/0 |
| [more-itertools-numeric-range-serial](../experiments/local-v1/more-itertools-numeric-range-serial) | change_aware | 759 / 759 | 32.579 | 0.87x | 0/0/0 |
| [more-itertools-numeric-range-serial](../experiments/local-v1/more-itertools-numeric-range-serial) | testmon | 5 / 759 | 3.713 | 7.60x | 0/0/0 |
| [more-itertools-falsey-validator-full](../experiments/local-v1/more-itertools-falsey-validator-full) | full | 768 / 768 | 30.320 | 1.00x | 0/0/0 |
| [more-itertools-falsey-validator-full](../experiments/local-v1/more-itertools-falsey-validator-full) | filename | 620 / 768 | 10.850 | 2.79x | 0/0/0 |
| [more-itertools-falsey-validator-full](../experiments/local-v1/more-itertools-falsey-validator-full) | change_aware | 768 / 768 | 33.416 | 0.91x | 0/0/0 |
| [more-itertools-falsey-validator-full](../experiments/local-v1/more-itertools-falsey-validator-full) | testmon | 10 / 768 | 2.714 | 11.17x | 0/0/0 |
| [more-itertools-falsey-validator-serial](../experiments/local-v1/more-itertools-falsey-validator-serial) | full | 756 / 756 | 25.878 | 1.00x | 0/0/0 |
| [more-itertools-falsey-validator-serial](../experiments/local-v1/more-itertools-falsey-validator-serial) | filename | 608 / 756 | 7.591 | 3.41x | 0/0/0 |
| [more-itertools-falsey-validator-serial](../experiments/local-v1/more-itertools-falsey-validator-serial) | change_aware | 756 / 756 | 28.176 | 0.92x | 0/0/0 |
| [more-itertools-falsey-validator-serial](../experiments/local-v1/more-itertools-falsey-validator-serial) | testmon | 10 / 756 | 2.596 | 9.97x | 0/0/0 |
| [more-itertools-chunk-size-full](../experiments/local-v1/more-itertools-chunk-size-full) | full | 767 / 767 | 32.191 | 1.00x | 0/0/0 |
| [more-itertools-chunk-size-full](../experiments/local-v1/more-itertools-chunk-size-full) | filename | 619 / 767 | 13.381 | 2.41x | 0/0/0 |
| [more-itertools-chunk-size-full](../experiments/local-v1/more-itertools-chunk-size-full) | change_aware | 767 / 767 | 36.170 | 0.89x | 0/0/0 |
| [more-itertools-chunk-size-full](../experiments/local-v1/more-itertools-chunk-size-full) | testmon | 8 / 767 | 4.815 | 6.69x | 0/0/0 |
| [more-itertools-chunk-size-serial](../experiments/local-v1/more-itertools-chunk-size-serial) | full | 755 / 755 | 33.378 | 1.00x | 0/0/0 |
| [more-itertools-chunk-size-serial](../experiments/local-v1/more-itertools-chunk-size-serial) | filename | 607 / 755 | 10.852 | 3.08x | 0/0/0 |
| [more-itertools-chunk-size-serial](../experiments/local-v1/more-itertools-chunk-size-serial) | change_aware | 755 / 755 | 32.899 | 1.01x | 0/0/0 |
| [more-itertools-chunk-size-serial](../experiments/local-v1/more-itertools-chunk-size-serial) | testmon | 8 / 755 | 3.122 | 10.69x | 0/0/0 |
| [more-itertools-iterator-error-full](../experiments/local-v1/more-itertools-iterator-error-full) | full | 742 / 742 | 29.142 | 1.00x | 0/0/0 |
| [more-itertools-iterator-error-full](../experiments/local-v1/more-itertools-iterator-error-full) | filename | 597 / 742 | 10.551 | 2.76x | 0/0/0 |
| [more-itertools-iterator-error-full](../experiments/local-v1/more-itertools-iterator-error-full) | change_aware | 742 / 742 | 31.899 | 0.91x | 0/0/0 |
| [more-itertools-iterator-error-full](../experiments/local-v1/more-itertools-iterator-error-full) | testmon | 7 / 742 | 3.396 | 8.58x | 0/0/0 |
| [more-itertools-iterator-error-serial](../experiments/local-v1/more-itertools-iterator-error-serial) | full | 730 / 730 | 25.122 | 1.00x | 0/0/0 |
| [more-itertools-iterator-error-serial](../experiments/local-v1/more-itertools-iterator-error-serial) | filename | 585 / 730 | 6.198 | 4.05x | 0/0/0 |
| [more-itertools-iterator-error-serial](../experiments/local-v1/more-itertools-iterator-error-serial) | change_aware | 730 / 730 | 26.763 | 0.94x | 0/0/0 |
| [more-itertools-iterator-error-serial](../experiments/local-v1/more-itertools-iterator-error-serial) | testmon | 7 / 730 | 2.288 | 10.98x | 0/0/0 |
| [humanize-intword-carry-functional](../experiments/local-v1/humanize-intword-carry-functional) | full | 718 / 718 | 2.941 | 1.00x | 0/0/0 |
| [humanize-intword-carry-functional](../experiments/local-v1/humanize-intword-carry-functional) | filename | 241 / 718 | 1.715 | 1.72x | 0/0/0 |
| [humanize-intword-carry-functional](../experiments/local-v1/humanize-intword-carry-functional) | change_aware | 46 / 718 | 2.324 | 1.27x | 0/0/0 |
| [humanize-intword-carry-functional](../experiments/local-v1/humanize-intword-carry-functional) | testmon | 46 / 718 | 1.962 | 1.50x | 0/0/0 |
| [humanize-metric-carry-functional](../experiments/local-v1/humanize-metric-carry-functional) | full | 711 / 711 | 3.854 | 1.00x | 0/0/0 |
| [humanize-metric-carry-functional](../experiments/local-v1/humanize-metric-carry-functional) | filename | 240 / 711 | 1.919 | 2.01x | 0/0/0 |
| [humanize-metric-carry-functional](../experiments/local-v1/humanize-metric-carry-functional) | change_aware | 69 / 711 | 3.335 | 1.16x | 0/0/0 |
| [humanize-metric-carry-functional](../experiments/local-v1/humanize-metric-carry-functional) | testmon | 69 / 711 | 2.564 | 1.50x | 0/0/0 |
| [humanize-fraction-rounding-functional](../experiments/local-v1/humanize-fraction-rounding-functional) | full | 699 / 699 | 2.931 | 1.00x | 0/0/0 |
| [humanize-fraction-rounding-functional](../experiments/local-v1/humanize-fraction-rounding-functional) | filename | 232 / 699 | 2.080 | 1.41x | 0/0/0 |
| [humanize-fraction-rounding-functional](../experiments/local-v1/humanize-fraction-rounding-functional) | change_aware | 25 / 699 | 2.441 | 1.20x | 0/0/0 |
| [humanize-fraction-rounding-functional](../experiments/local-v1/humanize-fraction-rounding-functional) | testmon | 25 / 699 | 2.227 | 1.32x | 0/0/0 |
| [humanize-far-future-functional](../experiments/local-v1/humanize-far-future-functional) | full | 726 / 726 | 3.194 | 1.00x | 0/0/0 |
| [humanize-far-future-functional](../experiments/local-v1/humanize-far-future-functional) | filename | 395 / 726 | 2.881 | 1.11x | 0/0/0 |
| [humanize-far-future-functional](../experiments/local-v1/humanize-far-future-functional) | change_aware | 285 / 726 | 4.083 | 0.78x | 0/0/0 |
| [humanize-far-future-functional](../experiments/local-v1/humanize-far-future-functional) | testmon | 285 / 726 | 3.364 | 0.95x | 0/0/0 |

Selected counts are shown once when identical across repeats; otherwise all three are listed. Misses are r1/r2/r3. A node can contain many subtest reports.
A zero-miss result on a workload with no reproduced failures is not evidence of regression detection.

## Reference failures and baseline costs

| Workload | Failing nodes | Stable across repeats | Ordinary fixed run s | Record s | Testmon record s |
|---|---:|---|---:|---:|---:|
| more-itertools-numeric-range-full | 2 | True | 29.465 | 137.926 | 129.820 |
| more-itertools-numeric-range-serial | 2 | True | 28.719 | 115.060 | 122.416 |
| more-itertools-falsey-validator-full | 1 | True | 28.301 | 144.900 | 147.731 |
| more-itertools-falsey-validator-serial | 1 | True | 28.086 | 114.114 | 75.092 |
| more-itertools-chunk-size-full | 2 | True | 29.806 | 141.600 | 153.491 |
| more-itertools-chunk-size-serial | 2 | True | 28.571 | 129.526 | 122.904 |
| more-itertools-iterator-error-full | 1 | True | 30.102 | 151.052 | 140.322 |
| more-itertools-iterator-error-serial | 1 | True | 25.967 | 121.334 | 124.175 |
| humanize-intword-carry-functional | 1 | True | 2.990 | 7.261 | 6.703 |
| humanize-metric-carry-functional | 5 | True | 2.916 | 8.082 | 7.453 |
| humanize-fraction-rounding-functional | 5 | True | 5.009 | 12.955 | 9.983 |
| humanize-far-future-functional | 3 | True | 2.864 | 8.567 | 7.714 |

## Fallback decisions

| Workload | Mode | Reason |
|---|---|---|
| more-itertools-numeric-range-full | full | shared fixture lifetime requires full scope |
| more-itertools-numeric-range-serial | full | shared fixture lifetime requires full scope |
| more-itertools-falsey-validator-full | full | shared fixture lifetime requires full scope |
| more-itertools-falsey-validator-serial | full | shared fixture lifetime requires full scope |
| more-itertools-chunk-size-full | full | shared fixture lifetime requires full scope |
| more-itertools-chunk-size-serial | full | shared fixture lifetime requires full scope |
| more-itertools-iterator-error-full | full | shared fixture lifetime requires full scope |
| more-itertools-iterator-error-serial | full | shared fixture lifetime requires full scope |
| humanize-intword-carry-functional | selected | changed function bodies and recorded callers |
| humanize-metric-carry-functional | selected | changed function bodies and recorded callers |
| humanize-fraction-rounding-functional | selected | changed function bodies and recorded callers |
| humanize-far-future-functional | selected | changed function bodies and recorded callers |

## Upstream repairs

| Repository | Fixed commit |
|---|---|
| more-itertools | [c629214760c7](https://github.com/more-itertools/more-itertools/commit/c629214760c78c0a2235e896d335cccfb3a64466) |
| more-itertools | [67fcf640477c](https://github.com/more-itertools/more-itertools/commit/67fcf640477c78605580f5ee703a54c73c1e7a8a) |
| more-itertools | [f89d7a3331ba](https://github.com/more-itertools/more-itertools/commit/f89d7a3331ba6b5421273e556c0a738e3dd1dd35) |
| more-itertools | [7847d4324a58](https://github.com/more-itertools/more-itertools/commit/7847d4324a581da8d0919734a8e50b2a6573b780) |
| humanize | [ca892b368a53](https://github.com/python-humanize/humanize/commit/ca892b368a535a79cc5e2181d052245b94fd6652) |
| humanize | [e46732ed2350](https://github.com/python-humanize/humanize/commit/e46732ed235019682b7bfc6c44443e247b332e95) |
| humanize | [08cf2c3026cf](https://github.com/python-humanize/humanize/commit/08cf2c3026cfd7c553e397e1d91ea069eb2a4978) |
| humanize | [318888db38ac](https://github.com/python-humanize/humanize/commit/318888db38ac12e5aaf3144546a11b8ebe60555d) |

## Interpretation

The machine-readable summary retains additional failures, missing failure node IDs, timing variation,
warmup overhead and an illustrative repeated-run break-even estimate. That estimate assumes the same
workload and savings repeat; it does not predict a real development history.

The sample is purposive and small. Full and serial scopes can share a patch. Reversing a historical
repair with its tests retained creates a controlled regression; this is not prediction of future CI failures.
The serial scope excludes concurrency classes, and humanize excludes translation and performance tests.
Use [the protocol](../benchmarks/protocol.json) for exact scopes and [design limits](../docs/design.md).

## Exclusions

None.
