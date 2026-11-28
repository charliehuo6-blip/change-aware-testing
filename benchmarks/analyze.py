"""Audit recorded selection and failures and regenerate descriptive comparisons, offline."""

import argparse
import gzip
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

from freeze import sources

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from change_aware.model import plan  # noqa: E402


def read(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(gzip.decompress(path.with_suffix(path.suffix + ".gz").read_bytes()))


def failed(record):
    return {r["nodeid"] for r in record["outcomes"] if r["outcome"] == "failed"}


def audit(run, allow_partial=False):
    manifest_path = run / "manifest.json"
    if manifest_path.exists():
        manifest = read(manifest_path)
        assert set(manifest) == {
            p.relative_to(run).as_posix()
            for p in run.rglob("*")
            if p.is_file() and p != manifest_path
        }
        for name, item in manifest.items():
            raw = (run / name).read_bytes()
            assert len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"]
    protocol = read(ROOT / "benchmarks/protocol.json")
    assert protocol["stage"] == "frozen" and protocol["sources"] == sources()
    cases = []
    measurements = []
    exclusions = []
    for case in protocol["cases"]:
        folder = run / case["id"]
        if allow_partial and not (folder / "status.json").exists():
            exclusions.append({"case": case["id"], "status": "pending"})
            continue
        assert read(folder / "provenance.json")["case"] == case
        status = read(folder / "status.json")
        if status["status"] != "completed":
            exclusions.append({"case": case["id"], **status})
            continue
        fixed = read(folder / "fixed.json")
        recording = read(folder / "record.json")
        record_report = read(folder / "record-selection.json")
        assert record_report["baseline_written"] and record_report["selection"]["mode"] == "record"
        testmon_record = read(folder / "testmon-record.json")
        assert (
            fixed["process_exit"]
            == recording["process_exit"]
            == testmon_record["process_exit"]
            == 0
        )
        assert not failed(fixed) and not failed(recording) and not failed(testmon_record)
        all_ids = set(fixed["selected"])
        assert all_ids and len(all_ids) == len(fixed["selected"])
        assert all_ids == set(recording["selected"]) == set(testmon_record["selected"])
        inputs = read(folder / "selection-inputs.json")
        baseline = inputs["baseline"]
        assert set(baseline["files"]) == set(inputs["current"])
        changed_bytes = {
            name
            for name, entry in baseline["files"].items()
            if entry["sha256"] != inputs["current"][name]["sha256"]
        }
        assert changed_bytes == set(case["production_files"])
        assert set(baseline["nodeids"]) == all_ids
        assert set(baseline["dependencies"]) == set(baseline["files"])
        for units in baseline["dependencies"].values():
            for unit in units.values():
                assert set(unit["tests"]) <= all_ids
        reconstructed = plan(
            baseline, inputs["current"], baseline["nodeids"], baseline["fingerprint"]
        )
        fulls = [read(folder / f"full-{i}.json") for i in range(protocol["repeats"])]
        stable = all(failed(r) == failed(fulls[0]) for r in fulls)
        full_median = statistics.median(r["wall_seconds"] for r in fulls)
        case_summary = {
            "case": case["id"],
            "repository": case["repository"],
            "workload": case["workload"],
            "commit": case["commit"],
            "upstream_url": case["url"],
            "tests": len(all_ids),
            "reference_failures": sorted(failed(fulls[0])),
            "stable_failure_set": stable,
            "fixed_seconds": fixed["wall_seconds"],
            "record_seconds": recording["wall_seconds"],
            "testmon_record_seconds": testmon_record["wall_seconds"],
        }
        cases.append(case_summary)
        for strategy in protocol["strategies"]:
            records = []
            for repeat in range(protocol["repeats"]):
                record = read(folder / f"{strategy}-{repeat}.json")
                records.append(record)
                assert record["strategy"] == strategy
                selected = set(record["selected"])
                assert len(selected) == len(record["selected"]) and selected <= all_ids
                assert record["process_exit"] in (0, 1, 5), (
                    case["id"],
                    strategy,
                    record["process_exit"],
                )
                assert record["wall_seconds"] > 0
                assert {r["nodeid"] for r in record["outcomes"]} <= selected
                if strategy == "full":
                    assert selected == all_ids
                if strategy == "filename":
                    stems = {Path(p).stem for p in case["production_files"]}
                    assert selected == {
                        n
                        for n in all_ids
                        if Path(n.split("::")[0]).stem.removeprefix("test_") in stems
                    }
                if strategy == "change_aware":
                    report = read(folder / f"selection-{repeat}.json")
                    assert report["selection"] == reconstructed
                    assert selected == set(report["selection"]["selected"])
                    assert not report["baseline_written"]
                    assert selected.isdisjoint(report["selection"]["deselected"])
                    assert selected | set(report["selection"]["deselected"]) == all_ids
            missing = [sorted(failed(fulls[i]) - failed(r)) for i, r in enumerate(records)]
            extra = [sorted(failed(r) - failed(fulls[i])) for i, r in enumerate(records)]
            times = [r["wall_seconds"] for r in records]
            median = statistics.median(times)
            selections = [len(r["selected"]) for r in records]
            saved = full_median - median
            cost = (recording if strategy == "change_aware" else testmon_record)["wall_seconds"]
            warmup_extra = (
                max(0, cost - fixed["wall_seconds"])
                if strategy in {"change_aware", "testmon"}
                else 0
            )
            measurements.append(
                {
                    "case": case["id"],
                    "repository": case["repository"],
                    "workload": case["workload"],
                    "strategy": strategy,
                    "selected_counts": selections,
                    "total_tests": len(all_ids),
                    "wall_seconds": times,
                    "median_seconds": median,
                    "full_over_strategy_ratio": full_median / median,
                    "missing_failures": missing,
                    "additional_failures": extra,
                    "reference_failure_count": len(failed(fulls[0])),
                    "detected_reference_failure_each_repeat": [
                        bool(failed(r) & failed(fulls[i])) for i, r in enumerate(records)
                    ],
                    "fallback_reason": reconstructed["reason"]
                    if strategy == "change_aware"
                    else None,
                    "selection_mode": reconstructed["mode"] if strategy == "change_aware" else None,
                    "extra_warmup_seconds": warmup_extra,
                    "estimated_break_even_repeated_runs": math.ceil(warmup_extra / saved)
                    if saved > 0 and warmup_extra
                    else None,
                }
            )
    summary = {
        "cases": cases,
        "measurements": measurements,
        "exclusions": exclusions,
        "checks": {
            "frozen_sources_match": True,
            "selection_reconstructed": True,
            "completed_workloads": len(cases),
            "measured_runs": len(measurements) * protocol["repeats"],
            "unique_repairs": len(
                {c["commit"] for c in protocol["cases"] if c["id"] in {x["case"] for x in cases}}
            ),
        },
    }
    return summary


def report(summary):
    lines = [
        "# Local replay results",
        "",
        "Generated from archived records and reconstructed selection inputs.",
        "",
        "## Scope",
        "",
        f"{summary['checks']['completed_workloads']} completed workloads, "
        f"{summary['checks']['unique_repairs']} distinct upstream repairs and "
        f"{summary['checks']['measured_runs']} measured runs. Three timing repeats are not three independent bugs.",
        "",
        "## Selection and wall time",
        "",
        "Ratio is full-scope median / strategy median; greater than 1 means faster in this sample.",
        "",
        "| Workload | Strategy | Selected / scope | Median seconds | Ratio | Missed failure nodes (each repeat) |",
        "|---|---|---:|---:|---:|---|",
    ]
    for row in summary["measurements"]:
        counts = (
            str(row["selected_counts"][0])
            if len(set(row["selected_counts"])) == 1
            else ",".join(str(n) for n in row["selected_counts"])
        )
        misses = "/".join(str(len(n)) for n in row["missing_failures"])
        lines.append(
            f"| [{row['case']}](../experiments/local-v1/{row['case']}) | {row['strategy']} | {counts} / {row['total_tests']} | "
            f"{row['median_seconds']:.3f} | {row['full_over_strategy_ratio']:.2f}x | {misses} |"
        )
    lines += [
        "",
        "Selected counts are shown once when identical across repeats; otherwise all three are listed. Misses are r1/r2/r3. A node can contain many subtest reports.",
        "A zero-miss result on a workload with no reproduced failures is not evidence of regression detection.",
        "",
        "## Reference failures and baseline costs",
        "",
        "| Workload | Failing nodes | Stable across repeats | Ordinary fixed run s | Record s | Testmon record s |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for row in summary["cases"]:
        lines.append(
            f"| {row['case']} | {len(row['reference_failures'])} | {row['stable_failure_set']} | "
            f"{row['fixed_seconds']:.3f} | {row['record_seconds']:.3f} | {row['testmon_record_seconds']:.3f} |"
        )
    lines += ["", "## Fallback decisions", "", "| Workload | Mode | Reason |", "|---|---|---|"]
    for row in summary["measurements"]:
        if row["strategy"] == "change_aware":
            lines.append(f"| {row['case']} | {row['selection_mode']} | {row['fallback_reason']} |")
    lines += ["", "## Upstream repairs", "", "| Repository | Fixed commit |", "|---|---|"]
    commits = {}
    for row in summary["cases"]:
        commits.setdefault(row["commit"], row)
    for commit, row in commits.items():
        lines.append(
            f"| {row['repository']} | [{commit[:12]}]({row['upstream_url']}/commit/{commit}) |"
        )
    lines += [
        "",
        "## Interpretation",
        "",
        "The machine-readable summary retains additional failures, missing failure node IDs, timing variation,",
        "warmup overhead and an illustrative repeated-run break-even estimate. That estimate assumes the same",
        "workload and savings repeat; it does not predict a real development history.",
        "",
        "The sample is purposive and small. Full and serial scopes can share a patch. Reversing a historical",
        "repair with its tests retained creates a controlled regression; this is not prediction of future CI failures.",
        "The serial scope excludes concurrency classes, and humanize excludes translation and performance tests.",
        "Use [the protocol](../benchmarks/protocol.json) for exact scopes and [design limits](../docs/design.md).",
        "",
        "## Exclusions",
        "",
    ]
    lines += [json.dumps(x, sort_keys=True) for x in summary["exclusions"]] or ["None."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, default=ROOT / "experiments/local-v1")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    summary = audit(args.run)
    text = report(summary)
    destination = ROOT / "reports"
    if args.check:
        assert read(destination / "summary.json") == summary
        assert (destination / "results.md").read_text(encoding="utf-8") == text
    else:
        destination.mkdir(exist_ok=True)
        (destination / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )
        (destination / "results.md").write_text(text, encoding="utf-8")
    print(json.dumps(summary["checks"]))


if __name__ == "__main__":
    main()
