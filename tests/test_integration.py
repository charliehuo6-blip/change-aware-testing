import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "src"


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "pytest.ini").write_text("[pytest]\n")
    (tmp_path / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n.change-aware/\n")
    (tmp_path / "maths.py").write_text(
        "def add(a, b):\n    return a + b\n\ndef sub(a, b):\n    return a - b\n"
    )
    (tmp_path / "test_maths.py").write_text(
        "from maths import add, sub\ndef test_add():\n    assert add(2, 3) == 5\n"
        "def test_sub():\n    assert sub(5, 3) == 2\n"
    )
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    return tmp_path


def run(repo, mode, *extra):
    env = {
        **os.environ,
        "PYTHONPATH": str(SOURCE),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    process = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "change_aware.plugin", "-q", mode, *extra],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    path = repo / ".change-aware/report.json"
    assert path.exists(), process.stdout + process.stderr
    return process, json.loads(path.read_text())


def test_record_select_detects_regression_and_skips_unrelated(repo):
    process, report = run(repo, "--cat-record")
    assert process.returncode == 0, process.stdout + process.stderr
    assert report["baseline_written"]
    text = (repo / "maths.py").read_text().replace("return a + b", "return a * b")
    (repo / "maths.py").write_text(text)
    process, report = run(repo, "--cat-select")
    assert process.returncode == 1
    assert report["selection"]["selected"] == ["test_maths.py::test_add"]
    assert report["selection"]["deselected"] == ["test_maths.py::test_sub"]


def test_no_change_is_success_and_missing_baseline_runs_all(repo):
    process, report = run(repo, "--cat-select")
    assert process.returncode == 0 and report["selection"]["mode"] == "full"
    run(repo, "--cat-record")
    process, report = run(repo, "--cat-select")
    assert process.returncode == 0 and report["selection"]["selected"] == []


def test_failed_record_does_not_replace_baseline(repo):
    run(repo, "--cat-record")
    state = repo / ".change-aware/state.json"
    previous = state.read_bytes()
    (repo / "maths.py").write_text((repo / "maths.py").read_text().replace("a + b", "a * b"))
    process, report = run(repo, "--cat-record")
    assert process.returncode == 1 and not report["baseline_written"]
    assert state.read_bytes() == previous


def test_changed_shared_fixture_falls_back(repo):
    (repo / "conftest.py").write_text(
        "import pytest\n@pytest.fixture(scope='session', autouse=True)\ndef shared():\n    yield 1\n"
    )
    run(repo, "--cat-record")
    (repo / "maths.py").write_text((repo / "maths.py").read_text().replace("a + b", "a * b"))
    _, report = run(repo, "--cat-select")
    assert report["selection"]["mode"] == "full"
    assert "shared fixture" in report["selection"]["reason"]


def test_explicit_external_context_invalidates_baseline(repo):
    run(repo, "--cat-record", "--cat-context=database-v1")
    _, report = run(repo, "--cat-select", "--cat-context=database-v2")
    assert report["selection"]["mode"] == "full"


def test_corrupt_baseline_is_full_fallback(repo):
    run(repo, "--cat-record")
    (repo / ".change-aware/state.json").write_text("not json")
    process, report = run(repo, "--cat-select")
    assert process.returncode == 0 and report["selection"]["mode"] == "full"


def test_threaded_baseline_falls_back(repo):
    (repo / "test_maths.py").write_text(
        (repo / "test_maths.py").read_text()
        + "\ndef test_thread():\n    import threading\n    t = threading.Thread(target=lambda: None)\n"
        "    t.start()\n    t.join()\n"
    )
    _, recorded = run(repo, "--cat-record")
    assert recorded["baseline_written"]
    (repo / "maths.py").write_text((repo / "maths.py").read_text().replace("a + b", "a * b"))
    _, report = run(repo, "--cat-select")
    assert report["selection"]["mode"] == "full"
    assert "concurrent" in report["selection"]["reason"]


def test_added_test_and_data_change_fall_back(repo):
    (repo / "numbers.txt").write_text("2")
    run(repo, "--cat-record")
    (repo / "numbers.txt").write_text("3")
    _, report = run(repo, "--cat-select")
    assert report["selection"]["mode"] == "full"
    assert "non-Python" in report["selection"]["reason"]
    (repo / "test_maths.py").write_text(
        (repo / "test_maths.py").read_text() + "\ndef test_new():\n    pass\n"
    )
    _, report = run(repo, "--cat-select")
    assert report["selection"]["mode"] == "full"
    assert "scope" in report["selection"]["reason"]


def test_ignored_input_counterexample_requires_context(repo):
    # Deliberately demonstrate a documented boundary, not a zero-miss guarantee.
    (repo / ".gitignore").write_text((repo / ".gitignore").read_text() + "external.txt\n")
    (repo / "external.txt").write_text("ready")
    (repo / "test_maths.py").write_text(
        "from pathlib import Path\ndef test_external():\n"
        "    assert Path('external.txt').read_text() == 'ready'\n"
    )
    _, recorded = run(repo, "--cat-record")
    assert recorded["baseline_written"]
    (repo / "external.txt").write_text("broken")
    process, report = run(repo, "--cat-select")
    assert process.returncode == 0 and report["selection"]["selected"] == []
    process, report = run(repo, "--cat-select", "--cat-context=external-v2")
    assert process.returncode == 1 and report["selection"]["mode"] == "full"


def test_passing_but_mutating_run_cannot_record(repo):
    (repo / "tracked.txt").write_text("before")
    (repo / "test_maths.py").write_text(
        "from pathlib import Path\ndef test_mutation():\n"
        "    Path('tracked.txt').write_text('after')\n"
    )
    process, report = run(repo, "--cat-record")
    assert process.returncode == 0
    assert not report["baseline_written"]
    assert not (repo / ".change-aware/state.json").exists()


def test_transitive_call_with_different_test_filename_is_selected(repo):
    (repo / "api.py").write_text("from maths import add\ndef compute():\n    return add(2,3)\n")
    (repo / "test_contract.py").write_text(
        "from api import compute\ndef test_contract():\n    assert compute()==5\n"
    )
    _, recorded = run(repo, "--cat-record")
    assert recorded["baseline_written"]
    (repo / "maths.py").write_text((repo / "maths.py").read_text().replace("a + b", "a * b"))
    process, report = run(repo, "--cat-select")
    assert process.returncode == 1
    assert set(report["selection"]["selected"]) == {
        "test_contract.py::test_contract",
        "test_maths.py::test_add",
    }
    assert report["selection"]["deselected"] == ["test_maths.py::test_sub"]
