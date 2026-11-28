# Reproduce the local comparison

The protocol pins eight upstream commits and parent commits, production patch hashes,
test scopes, repetitions, strategy order and measured implementation fingerprints.
It is frozen before regression replay. It is a local provenance record, not externally
timestamped pre-registration.

## Environment

Use the Python and dependency versions in `benchmarks/protocol.json`. Packages must
already be available locally for a fully offline run. Repository downloads and package
installation use the network; all test execution, analysis and builds are local.
There are no API keys, hosted inference calls or cloud compute dependencies.

Clone these public repositories into a chosen scratch directory:

```sh
git clone https://github.com/more-itertools/more-itertools.git scratch/more-itertools
git clone https://github.com/python-humanize/humanize.git scratch/humanize
```

The runner uses `git archive` to create isolated copies. It never checks out, resets,
modifies or pushes the source clones. Copies become new local Git inventories without
upstream history. Humanize's normally build-generated version module is supplied as
`0+replay`; the tested numeric/time behavior does not depend on version metadata.
No locale is activated in its selected functional scope.

## Execute

From this project's root, with the project dependencies, pytest-testmon and freezegun
installed in the selected Python environment:

```sh
python benchmarks/replay.py --clones scratch --work scratch/runs --output experiments/reproduction
```

Choose new work/output directories. Existing case directories are never overwritten.
Use `--case` with an ID from the protocol to execute a single workload. Do not rerun
the freeze script over the published protocol. The runner checks implementation hashes.

After the complete replay, export the selection inputs and audit the new run:

```sh
python scripts/capture_inputs.py --work scratch/runs --run experiments/reproduction
python scripts/pack_evidence.py --run experiments/reproduction
python benchmarks/analyze.py --run experiments/reproduction
```

The last command replaces the local `reports/summary.json` and `reports/results.md`
with the reproduced results; use a separate checkout to preserve the published report.
To verify the existing release without executing upstream tests or installing dependencies,
run `python benchmarks/analyze.py --check` from an unmodified checkout instead.

For each workload:

1. Run the fixed test scope and require success.
2. Record this project's coverage baseline and testmon's dependency database separately.
3. Reverse only the listed production patch, leaving the repaired tests intact.
4. Run all four strategies three times in rotated order, preserving both selectors' baselines.
5. Compare each run's failures with full-scope failures and retain non-discriminating cases.

`full` runs the requested scope. `filename` selects test files whose stem after removing
`test_` equals a changed production-file stem. `change_aware` invokes `--cat-select`.
`testmon` invokes `--testmon --testmon-forceselect --testmon-nocollect`; force-selection
allows the fixed explicit scopes and `-k` serial filter without silently disabling selection.
This compares selection from frozen databases, not their different incremental maintenance policies.

## Metrics and evidence

Parent-process wall time includes interpreter startup, collection, selection, test
execution and common evidence writing. Clone/extraction is outside the interval.
Baseline collection is measured separately, in a fixed order: the ordinary fixed run,
this project's recorder, then testmon's recorder. Those one-off costs are descriptive
and may reflect cache state. There is no CPU affinity pinning or controlled power
profile; repeated timings describe this workstation, not a general
speedup guarantee. Concurrent background work and filesystem cache can affect results.

Node IDs are the unit of selection and failure recall. Pytest may emit multiple
subtest reports for one node; these are retained without pretending they are independently
selected tests. A full run is required for each repetition, and disagreements between
full-run failure sets are flagged instead of averaged away.

Three repetitions are timing repeats of one patch, not three independent bugs.
The full and serial scopes of one patch are also not independent repairs. The sample
is purposive, limited to two libraries, and cannot estimate ecosystem-wide miss rates.
The selected repairs modify single production files in libraries with conventionally
named test files. That favors the file-name baseline and does not thoroughly exercise
cross-module or integration-test dependencies. Separate controlled integration tests
validate transitive-call selection; they are not counted as additional historical repairs.

Failure recall compares pytest node IDs, not semantic equivalence of exception messages.
The raw records retain failure text for inspecting whether a selected test failed for
the expected reason. Extra failures are also reported instead of counted as improved recall.

Large records are losslessly gzip-compressed. The auditor accepts plain JSON or JSON.gz,
checks the evidence manifest, and replays selection from compact inputs. Function-body
and module-skeleton AST strings in those inputs are hashed rather than redistributed;
their equality relationships, line intervals, coverage links and fallback metadata remain.
The audit confirms that only the declared production files differ from the baseline.

Fixed-state environment preflights, including the initial locale preparation failure,
are [documented separately](../reports/preflight.json) from measured regression runs.
Excluded and incomplete workloads must remain visible in the report.
