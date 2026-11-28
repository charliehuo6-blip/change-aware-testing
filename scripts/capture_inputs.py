"""Export selection inputs without embedding upstream source bodies or local paths."""

import argparse
import copy
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from change_aware.model import unseal  # noqa: E402
from change_aware.plugin import Recorder  # noqa: E402


def compact(files):
    result = copy.deepcopy(files)
    for entry in result.values():
        structure = entry.get("structure")
        if not structure:
            continue
        structure["skeleton"] = hashlib.sha256(structure["skeleton"].encode()).hexdigest()
        for unit in structure["units"].values():
            unit["body"] = hashlib.sha256(unit["body"].encode()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--run", type=Path, default=ROOT / "experiments/local-v1")
    parser.add_argument("--case")
    args = parser.parse_args()
    protocol = json.loads((ROOT / "benchmarks/protocol.json").read_text())
    for case in protocol["cases"]:
        if args.case and case["id"] != args.case:
            continue
        destination = args.run / case["id"] / "selection-inputs.json.gz"
        status = json.loads((destination.parent / "status.json").read_text())
        if status["status"] != "completed":
            continue
        directory = (args.work / case["id"]).resolve()
        state = directory / ".change-aware/state.json"
        raw = state.read_bytes()
        baseline = unseal(json.loads(raw))
        recorder = object.__new__(Recorder)
        recorder.root = directory
        recorder.state = state
        recorder.report_path = destination.resolve()
        recorder.inventory_error = False
        current = recorder.inventory()
        assert not recorder.inventory_error
        baseline["files"] = compact(baseline["files"])
        value = {
            "baseline": baseline,
            "current": compact(current),
            "original_state_sha256": hashlib.sha256(raw).hexdigest(),
            "representation": "AST body and skeleton strings replaced by SHA256; equality and all decision metadata preserved",
        }
        if destination.exists():
            assert json.loads(gzip.decompress(destination.read_bytes())) == value
        else:
            destination.write_bytes(
                gzip.compress(json.dumps(value, sort_keys=True).encode(), mtime=0)
            )
        print(case["id"], "captured")


if __name__ == "__main__":
    main()
