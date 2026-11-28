import copy

from change_aware.model import dependencies, plan, seal, snapshot_entry, unseal


def entry(text):
    return snapshot_entry(text.encode(), "maths.py")


def baseline():
    files = {
        "maths.py": entry("def add(a, b):\n    return a + b\n\ndef sub(a, b):\n    return a - b\n")
    }
    contexts = {"maths.py": {2: ["test_add"], 5: ["test_sub"]}}
    return {
        "schema": 1,
        "files": files,
        "nodeids": ["test_add", "test_sub"],
        "fingerprint": "env",
        "test_files": [],
        "shared_fixtures": [],
        "dependencies": dependencies(files, contexts),
    }


def test_function_change_selects_callers():
    b = baseline()
    now = {
        "maths.py": entry("def add(a, b):\n    return a - b\n\ndef sub(a, b):\n    return a - b\n")
    }
    p = plan(b, now, b["nodeids"], "env")
    assert p["selected"] == ["test_add"]
    assert p["explanations"]["test_add"] == ["maths.py::add"]


def test_no_change_selects_none():
    b = baseline()
    assert plan(b, b["files"], b["nodeids"], "env")["selected"] == []


def test_signature_and_module_changes_fall_back():
    b = baseline()
    for text in ["def add(a, b=1):\n return a+b\n", "X = 3\n"]:
        assert plan(b, {"maths.py": entry(text)}, b["nodeids"], "env")["mode"] == "full"


def test_environment_collection_and_corruption():
    b = baseline()
    assert plan(b, b["files"], b["nodeids"], "other")["mode"] == "full"
    assert plan(b, b["files"], ["new"], "env")["mode"] == "full"
    assert plan(None, {}, b["nodeids"], "env")["mode"] == "full"
    assert unseal(seal(b)) == b
    corrupted = seal(b)
    corrupted["fingerprint"] = "modified"
    import pytest

    with pytest.raises(ValueError):
        unseal(corrupted)


def test_shared_unknown_and_missing_coverage():
    b = baseline()
    now = copy.deepcopy(b["files"])
    now["maths.py"] = entry(
        "def add(a, b):\n    return a * b\n\ndef sub(a, b):\n    return a - b\n"
    )
    for variant in ("shared", "uncovered", "fixture", "thread"):
        state = copy.deepcopy(b)
        if variant == "shared":
            state["dependencies"]["maths.py"]["add"]["shared"] = True
        elif variant == "uncovered":
            state["dependencies"]["maths.py"]["add"]["tests"] = []
        elif variant == "fixture":
            state["shared_fixtures"] = ["database"]
        else:
            state["observed_concurrency"] = True
        assert plan(state, now, b["nodeids"], "env")["mode"] == "full"


def test_data_added_deleted_and_test_source():
    b = baseline()
    for current in ({}, {**b["files"], "new.txt": {"sha256": "x"}}):
        assert plan(b, current, b["nodeids"], "env")["mode"] == "full"
    b["files"]["data.txt"] = {"sha256": "a"}
    current = {**b["files"], "data.txt": {"sha256": "b"}}
    assert plan(b, current, b["nodeids"], "env")["mode"] == "full"
    b["test_files"] = ["maths.py"]
    current = {**b["files"], "maths.py": entry("def add(a,b):\n return 0\n")}
    assert plan(b, current, b["nodeids"], "env")["mode"] == "full"


def test_comment_only_change_is_semantically_unchanged():
    b = baseline()
    now = {
        "maths.py": entry(
            "# heading\ndef add(a, b):\n    return a + b\n\ndef sub(a, b):\n    return a - b\n"
        )
    }
    assert plan(b, now, b["nodeids"], "env")["selected"] == []
