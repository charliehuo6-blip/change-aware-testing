# Design and limits

## A baseline is evidence, not a guarantee

Coverage.py's dynamic contexts associate executed source lines with pytest node IDs.
During recording, the plugin switches context around each test's setup, call and
teardown. At the end of a successful run, it maps these lines into top-level functions
and class methods. Nested function bodies remain part of their enclosing function.

The current and recorded syntax trees are compared without source locations. Function
bodies are replaced by placeholders to form a module skeleton. A changed skeleton
causes full fallback: this includes added/deleted functions, decorators, default values,
annotations, imports and class/module-level expressions. Body changes select every
test with prior coverage anywhere in the old function, not just on changed lines.
This catches changed branches that were not themselves executed previously, provided
the containing function was exercised.

Comment-only changes and unchanged inputs can select no tests. Pytest's no-tests exit
status is converted to success only when a nonempty test scope was collected and the
selector deliberately excluded every test. Collection errors remain errors.

## Conservative cases

- Missing, corrupt or incompatible cache; environment, implementation or test scope changes.
- Added/removed files, non-Python inputs, test sources and conftest changes.
- Unparseable Python, changed module skeleton, or a changed function without covered tests.
- A changed function executed outside an individual test context during baseline collection.
- Non-function-scoped fixtures used by the baseline, because their lifetime spans tests.
- Observed thread/process launches during the baseline or recognizable dynamic/execution-boundary calls in changed functions.

This version also treats pytest's inherited unittest class fixtures as shared, even
when their setup/teardown implementation is effectively a no-op. Consequently many
unittest-based scopes fall back in their entirety. Removing explicit threading tests
does not remove that separate limitation. Finer fixture analysis is future work,
not an optimization already present in the released implementation.

Thread.start, multiprocessing BaseProcess.start and Popen initialization are temporarily
wrapped during recording, then restored. These are compatibility-oriented observations,
not a security sandbox or complete detector of arbitrary native/concurrent execution.

Snapshots have a checksum to detect accidental corruption. The checksum is not a
signature and does not protect against an adversary who controls the cache. Writes
replace a temporary file atomically. Concurrent recording into one state path is not
supported; give independent processes separate state/report paths.

## Boundaries that remain

The model assumes deterministic, isolated tests and inputs represented in the Git
inventory, interpreter/package/environment fingerprint or explicit context token.
Ignored data, external services, clock/random behavior, order dependencies, monkey
patching, reflection on function metadata/docstrings, import side effects, native extensions and dynamically constructed call
targets can violate those assumptions. Fingerprints are invalidation aids, not a
complete reproducible-build description. Selected tests can behave differently when
run without their original neighbors.

The inventory is scoped to the Git root. Symlinks escaping the root, missing tracked
files or unavailable Git disable recording/selection optimization. Large repositories
pay for hashing and parsing their inventory on each run. Collection is never skipped.
There is no incremental cache update, distributed execution, daemon or IDE integration.
Plugin compatibility checks are not exhaustive. Use an isolated environment or explicitly
disable other test-selection and coverage plugins; unsupported combinations are not part
of the validated contract.
Recording must execute the requested tests; collection-only recording and specialized
runner modes are unsupported. Changes to execution options beyond the documented
scope and `-k`/`-m` selectors require a new baseline or an explicit context token.

The appropriate claim is **no observed misses on the reported replay sample**, if the
records support it, not “zero false negatives” for general Python software.

An executable [external-input counterexample](../reports/context-counterexample.json)
changes an ignored data file after recording. Selection without a new context token
skips the affected test; changing the token forces the full scope and exposes its
failure. This boundary test is separate from the historical repair sample.

## Existing work

[pytest-testmon](https://www.testmon.org/) already uses coverage-derived dependencies
and code changes for test selection. This project does not claim to invent that idea
or replace testmon. Its contribution is a compact implementation with explicit reasons,
conservative fallback behavior and a reproducible comparison, including costs and failures.

[Coverage.py contexts](https://coverage.readthedocs.io/en/latest/contexts.html) provide
the measurement mechanism. The recording run explicitly uses the C tracer because
dynamic contexts are not supported by every coverage core.
