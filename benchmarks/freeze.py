"""Seal a reviewed benchmark protocol before regression replay."""

import hashlib
import importlib.metadata
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sources():
    return {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(
            p.read_text(encoding="utf-8").encode()
        ).hexdigest()
        for folder in ("src", "benchmarks")
        for p in sorted((ROOT / folder).rglob("*.py"))
        if p.name != "analyze.py"
    }


def main():
    path = ROOT / "benchmarks/protocol.json"
    protocol = json.loads(path.read_text())
    if protocol["stage"] == "frozen":
        raise FileExistsError("Protocol is already frozen")
    protocol.update(
        stage="frozen",
        frozen_utc=datetime.now(timezone.utc).isoformat(),
        sources=sources(),
        environment={
            "python": platform.python_version(),
            "platform": platform.system(),
            "machine": platform.machine(),
            "packages": {d.metadata["Name"]: d.version for d in importlib.metadata.distributions()},
        },
    )
    path.write_text(json.dumps(protocol, indent=2) + "\n", encoding="utf-8")
    print("Frozen", len(protocol["cases"]), "workloads")


if __name__ == "__main__":
    main()
