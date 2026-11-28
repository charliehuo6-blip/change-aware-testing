"""Pure selection model. Unknown structure or provenance means run the full scope."""

import ast
import copy
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def structure(text):
    tree = ast.parse(text)
    units = {}

    def visit(body, prefix=""):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                if name in units:
                    raise ValueError("duplicate function definition")
                units[name] = {
                    "body": ast.dump(ast.Module(body=node.body, type_ignores=[])),
                    "start": node.body[0].lineno,
                    "end": node.end_lineno,
                    "execution_risk": any(
                        isinstance(child, ast.Call)
                        and (
                            isinstance(child.func, ast.Name)
                            and child.func.id
                            in {"exec", "eval", "__import__", "Popen", "Thread", "Process"}
                            or isinstance(child.func, ast.Attribute)
                            and child.func.attr
                            in {
                                "start",
                                "submit",
                                "Popen",
                                "system",
                                "fork",
                                "spawn",
                                "run",
                                "import_module",
                            }
                        )
                        for statement in node.body
                        for child in ast.walk(statement)
                    ),
                }
                node.body = [ast.Pass()]
            elif isinstance(node, ast.ClassDef):
                visit(node.body, prefix + node.name + ".")

    visit(tree.body)
    return {"skeleton": ast.dump(tree), "units": units}


def snapshot_entry(data, name):
    entry = {"sha256": hashlib.sha256(data).hexdigest()}
    if name.endswith(".py"):
        try:
            import io
            import tokenize

            encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
            text = data.decode(encoding)
            entry["structure"] = structure(text)
            # Such execution is outside per-test, in-process tracing guarantees.
            nodes = ast.walk(ast.parse(text))
            entry["concurrency_risk"] = any(
                isinstance(n, (ast.Import, ast.ImportFrom))
                and any(
                    name.split(".")[0]
                    in {"subprocess", "multiprocessing", "threading", "concurrent"}
                    for name in (
                        [n.module or ""]
                        if isinstance(n, ast.ImportFrom)
                        else [a.name for a in n.names]
                    )
                )
                for n in nodes
            )
        except (SyntaxError, UnicodeError, ValueError):
            entry["structure"] = None
    return entry


def plan(baseline, current, nodeids, fingerprint):
    all_ids = list(nodeids)

    def full(reason, changed=()):
        return {
            "mode": "full",
            "reason": reason,
            "changed": sorted(changed),
            "selected": all_ids,
            "deselected": [],
            "explanations": {},
        }

    if not baseline or baseline.get("schema") != 1:
        return full("missing or incompatible baseline")
    if baseline["fingerprint"] != fingerprint:
        return full("environment or invocation changed")
    if baseline["nodeids"] != all_ids:
        return full("collected test scope changed")
    old = baseline["files"]
    changed = sorted(p for p in old.keys() | current.keys() if old.get(p) != current.get(p))
    if not changed:
        return {
            "mode": "selected",
            "reason": "no tracked input changes",
            "changed": [],
            "selected": [],
            "deselected": all_ids,
            "explanations": {},
        }
    if baseline.get("shared_fixtures"):
        return full("shared fixture lifetime requires full scope", changed)
    if baseline.get("observed_concurrency"):
        return full("concurrent or subprocess execution may escape tracing", changed)
    reasons = {}
    for path in changed:
        before, after = old.get(path), current.get(path)
        if not before or not after:
            return full("file added or removed", changed)
        if not path.endswith(".py"):
            return full("non-Python input changed", changed)
        if path in baseline["test_files"] or path.endswith("conftest.py"):
            return full("test or fixture source changed", changed)
        a, b = before.get("structure"), after.get("structure")
        if not a or not b or a["skeleton"] != b["skeleton"]:
            return full("module structure, signature or declaration changed", changed)
        for name, unit in a["units"].items():
            if unit["body"] == b["units"][name]["body"]:
                continue
            if unit.get("execution_risk") or b["units"][name].get("execution_risk"):
                return full(
                    "changed function contains dynamic or execution-boundary calls", changed
                )
            coverage = baseline["dependencies"].get(path, {}).get(name, {})
            if coverage.get("shared"):
                return full("changed function executed outside a test context", changed)
            ids = coverage.get("tests", [])
            if not ids:
                return full("changed function has no recorded test coverage", changed)
            for nodeid in ids:
                reasons.setdefault(nodeid, []).append(f"{path}::{name}")
    selected = [n for n in all_ids if n in reasons]
    return {
        "mode": "selected",
        "reason": "changed function bodies and recorded callers",
        "changed": changed,
        "selected": selected,
        "deselected": [n for n in all_ids if n not in reasons],
        "explanations": reasons,
    }


def dependencies(files, contexts):
    result = {}
    for path, entry in files.items():
        result[path] = {}
        for name, unit in (entry.get("structure") or {}).get("units", {}).items():
            labels = set()
            for line, values in contexts.get(path, {}).items():
                if unit["start"] <= int(line) <= unit["end"]:
                    labels.update(values)
            result[path][name] = {
                "shared": "" in labels,
                "tests": sorted(label for label in labels if label),
            }
    return result


def seal(value):
    result = copy.deepcopy(value)
    result["integrity"] = digest(value)
    return result


def unseal(value):
    result = dict(value)
    checksum = result.pop("integrity")
    if digest(result) != checksum:
        raise ValueError("baseline checksum mismatch")
    return result
