"""Losslessly compress large records and produce a byte-level manifest."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, default=Path("experiments/local-v1"))
    args = parser.parse_args()
    root = args.run.resolve()
    for path in sorted(root.rglob("*.json")):
        if path.stat().st_size < 100_000:
            continue
        raw = path.read_bytes()
        target = path.with_suffix(".json.gz")
        if target.exists():
            raise FileExistsError(target)
        encoded = gzip.compress(raw, mtime=0)
        assert gzip.decompress(encoded) == raw
        target.write_bytes(encoded)
        assert path.resolve().is_relative_to(root)
        path.unlink()
    manifest = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest[path.relative_to(root).as_posix()] = {
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(len(manifest), "records checksummed")


if __name__ == "__main__":
    main()
