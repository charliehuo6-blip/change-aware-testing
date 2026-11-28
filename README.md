# Change-aware testing

**Run fewer pytest tests when the evidence supports it. Explain the selection and fall back when it does not.**

A small pytest plugin for local Python repositories. It connects changed function bodies
to tests observed executing them, and emits a machine-readable explanation. Changes to
signatures, module structure, tests or other tracked inputs trigger a full-scope run.
It is an experimental developer tool, not a proof that arbitrary Python changes are safe.

[Benchmark results](reports/results.md) · [Method and limits](docs/design.md)
· [Reproduce the experiment](docs/reproduction.md) · [Raw evidence](experiments/local-v1)

## Observed results

**Eight real repairs, twelve workloads, four strategies, 144 measured executions.**
Every workload reproduces a failure, and all four strategies retain the full-run
failure nodes in all three repeats. No additional failure nodes appear. These are
observations on a small, purposive sample, not a general zero-miss guarantee.

The plugin targets affected tests in all four humanize workloads:

| Historical repair | Selected / scope | Full median | Plugin median | Full / plugin |
|---|---:|---:|---:|---:|
| intword carry | 46 / 718 | 2.941 s | 2.324 s | 1.27x |
| metric carry | 69 / 711 | 3.854 s | 3.335 s | 1.16x |
| fraction rounding | 25 / 699 | 2.931 s | 2.441 s | 1.20x |
| far-future time | 285 / 726 | 3.194 s | 4.083 s | 0.78x |

All eight more-itertools workloads fall back to their full scope because of shared
unittest class fixtures, including the subsets without threading tests. This version
does not improve those scopes. Testmon and the file-name baseline outperform this
plugin on median wall time in this sample; the latter benefits from conventionally
named test files. The useful result is a measured account of selection, overhead
and conservative fallback, including where the approach does not pay off.

![Median wall time and selected test percentages](reports/timing.png)

The [full report](reports/results.md) includes all baselines and recording costs.
The [installed-wheel check](reports/installation-smoke.json) verifies automatic plugin
loading and regression selection. An [external-input counterexample](reports/context-counterexample.json)
demonstrates a missed failure when an ignored data file changes without a context token.

## Use it locally

Python 3.11+, Git and pytest are required. Install the wheel from the
[release](https://github.com/charliehuo6-blip/change-aware-testing/releases/tag/v0.1.0),
or install this checkout with `python -m pip install .`. This repository is the source
of the package; it is not published to PyPI.

From the root of the repository you want to test:

```sh
# Establish a passing baseline for this exact scope.
python -m pytest tests --cat-record

# After editing source, run affected tests or the full scope if uncertain.
python -m pytest tests --cat-select
```

Keep `.change-aware/` in that repository's `.gitignore`. The directory contains a local
dependency cache and `report.json`, including selected/deselected node IDs and reasons.
The cache contains source-derived information and is not intended as a public artifact.
Selection does not update the baseline: run `--cat-record` again after accepting a change.
A failed recording never replaces a previously valid baseline.
After recording, check `baseline_written` in `report.json`: passing tests alone do not
mean a baseline was saved if the inventory changed during execution or Git was unavailable.

The same test paths, `-k`/`-m` filters, interpreter, installed package versions and
environment must match. Use `--cat-context=version-token` to invalidate a baseline
when an external database, ignored fixture, service or other untracked input changes.
Without that token, changes to those inputs cannot be detected reliably.

Do not enable pytest-cov, testmon or parallel pytest workers in the same measurement.
They are compared in separate processes in the benchmark. Coverage.py collects the
per-test observations only during `--cat-record`; selection runs without tracing.

## What happens on a change

1. Inventory Git-tracked and non-ignored untracked files, and compare collection/environment fingerprints.
2. Compare Python syntax trees. Only function-body changes with unchanged surrounding structure qualify for targeted selection.
3. Select tests that previously executed any line of each changed function, including observed callers.
4. Fall back to the complete collected scope when dependencies are unknown or execution crosses an unsupported boundary.

“Full scope” means the tests requested on the command line, not every possible test
in the upstream project. The plugin still performs pytest collection before selecting.
Reducing selected tests therefore does not guarantee a reduction in wall time.

## What is measured

The local experiment replays eight historical repairs from **more-itertools** and
**humanize**, yielding twelve explicitly scoped workloads. It retains the repaired
tests and reverses only the production-code patch. No post-reversal outcomes train
either selector.

Four strategies are compared: full execution, a simple file-name heuristic, this
plugin, and pytest-testmon. Three repetitions rotate execution order. Baseline setup
costs are separate, and testmon uses its documented `--testmon-nocollect` option for
the frozen-snapshot selection comparison.

The complete more-itertools scope includes threading tests; its serial subset excludes
three named classes. Humanize's functional scope excludes translation-tool and
performance tests. Both exclusions are explicit in the frozen protocol.

The release includes an installable wheel, auditable records and a standard-library
report auditor. All experiments run on one local Windows computer, without paid APIs,
cloud runners or remote CI.

## Verify the records

```sh
python benchmarks/analyze.py --check
python -m pytest tests
```

The first command reconstructs selection, timing and failure-detection metrics from
the published records without cloning upstream projects or running their tests.
The second exercises the plugin and its fallback behavior in temporary Git repositories.
The release's [validation record](reports/validation.json) contains 18 passing tests
and successful lint/format checks. Measured execution used Python 3.13.2 on Windows;
the declared Python compatibility range has not been tested as a platform matrix.

Apache-2.0. Upstream repositories and dependencies retain their own licenses; see
[attribution](THIRD_PARTY.md).
