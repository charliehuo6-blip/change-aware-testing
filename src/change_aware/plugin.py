"""Pytest integration. Recording is explicit; selection never silently trains a new baseline."""

import functools
import importlib.metadata
import json
import os
import platform
import subprocess
import time
from pathlib import Path

import pytest

from .model import dependencies, digest, plan, seal, snapshot_entry, unseal


def pytest_addoption(parser):
    group = parser.getgroup("change-aware")
    group.addoption("--cat-record", action="store_true", help="Record a passing full test scope")
    group.addoption("--cat-select", action="store_true", help="Select from a recorded baseline")
    group.addoption("--cat-state", default=".change-aware/state.json")
    group.addoption("--cat-report", default=".change-aware/report.json")
    group.addoption("--cat-context", default="", help="External data/environment version token")


def pytest_configure(config):
    if config.getoption("cat_record") and config.getoption("cat_select"):
        raise pytest.UsageError("Choose --cat-record or --cat-select, not both")
    if config.getoption("cat_record") or config.getoption("cat_select"):
        if config.pluginmanager.hasplugin("xdist") and getattr(config.option, "numprocesses", 0):
            raise pytest.UsageError("Parallel workers are not supported")
        if config.pluginmanager.hasplugin("_cov") or config.pluginmanager.hasplugin("testmon"):
            raise pytest.UsageError("Run coverage/testmon comparisons in separate processes")
        config.pluginmanager.register(Recorder(config), "change-aware-runtime")


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


class Recorder:
    def __init__(self, config):
        self.config = config
        self.root = Path(config.rootpath).resolve()
        self.record = config.getoption("cat_record")
        self.state = Path(config.getoption("cat_state")).resolve()
        self.report_path = Path(config.getoption("cat_report")).resolve()
        self.started = time.perf_counter()
        self.outcomes = []
        self.shared_fixtures = set()
        self.cov = None
        self.files = {}
        self.nodeids = []
        self.selection = None
        self.inventory_error = False
        self.test_files = []
        self.observed_concurrency = False
        self.restore = []

    def guard_execution(self):
        import multiprocessing.process
        import threading

        for owner, name in [
            (threading.Thread, "start"),
            (subprocess.Popen, "__init__"),
            (multiprocessing.process.BaseProcess, "start"),
        ]:
            original = getattr(owner, name)

            def wrap(function):
                @functools.wraps(function)
                def guarded(*args, **kwargs):
                    self.observed_concurrency = True
                    return function(*args, **kwargs)

                return guarded

            self.restore.append((owner, name, original))
            setattr(owner, name, wrap(original))

    def inventory(self):
        try:
            git_root = (
                subprocess.check_output(
                    ["git", "rev-parse", "--show-toplevel"],
                    cwd=self.root,
                    stderr=subprocess.DEVNULL,
                )
                .decode()
                .strip()
            )
            if Path(git_root).resolve() != self.root:
                self.inventory_error = True
                return {}
            names = (
                subprocess.check_output(
                    ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                    cwd=self.root,
                    stderr=subprocess.DEVNULL,
                )
                .decode()
                .split("\0")
            )
        except (OSError, subprocess.CalledProcessError, UnicodeError):
            self.inventory_error = True
            return {}
        result = {}
        for name in sorted(set(filter(None, names))):
            parts = Path(name).parts
            if any(p in {".change-aware", ".pytest_cache", "__pycache__", ".git"} for p in parts):
                continue
            if Path(name).name.startswith((".coverage", ".testmondata")):
                continue
            path = (self.root / name).resolve()
            if path in {self.state, self.report_path}:
                continue
            if not path.is_relative_to(self.root) or not path.is_file():
                self.inventory_error = True
                continue
            result[Path(name).as_posix()] = snapshot_entry(path.read_bytes(), name)
        return result

    def pytest_sessionstart(self, session):
        self.files = self.inventory()
        packages = sorted(
            (d.metadata["Name"], d.version) for d in importlib.metadata.distributions()
        )
        environment = {
            k: v
            for k, v in os.environ.items()
            if k not in {"PYTEST_CURRENT_TEST", "PYTEST_VERSION"}
        }
        self.fingerprint = digest(
            {
                "python": platform.python_version(),
                "platform": platform.system(),
                "packages": packages,
                "environment": digest(environment),
                "args": self.config.args,
                "keyword": self.config.option.keyword,
                "markexpr": self.config.option.markexpr,
                "context": self.config.getoption("cat_context"),
                "implementation": digest(
                    {
                        p.name: p.read_text(encoding="utf-8")
                        for p in Path(__file__).parent.glob("*.py")
                    }
                ),
            }
        )
        if self.record:
            from coverage import Coverage

            self.cov = Coverage(data_file=None, config_file=False, source=[str(self.root)])
            self.cov.set_option("run:core", "ctrace")
            self.cov.start()
            self.guard_execution()

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, session, config, items):
        self.nodeids = [i.nodeid for i in items]
        self.test_files = sorted(
            {Path(i.path).resolve().relative_to(self.root).as_posix() for i in items}
        )
        if self.record:
            self.selection = {
                "mode": "record",
                "reason": "explicit full-scope recording",
                "selected": self.nodeids,
                "deselected": [],
                "changed": [],
                "explanations": {},
            }
            return
        try:
            baseline = unseal(json.loads(self.state.read_text(encoding="utf-8")))
        except (OSError, ValueError, KeyError, TypeError):
            baseline = None
        if self.inventory_error:
            baseline = None
        try:
            self.selection = plan(baseline, self.files, self.nodeids, self.fingerprint)
        except (KeyError, TypeError, ValueError):
            self.selection = plan(None, self.files, self.nodeids, self.fingerprint)
        selected = set(self.selection["selected"])
        removed = [i for i in items if i.nodeid not in selected]
        items[:] = [i for i in items if i.nodeid in selected]
        config.hook.pytest_deselected(items=removed)

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_protocol(self, item, nextitem):
        if self.cov:
            self.cov.switch_context(item.nodeid)
        try:
            return (yield)
        finally:
            if self.cov:
                self.cov.switch_context("")

    @pytest.hookimpl(wrapper=True)
    def pytest_fixture_setup(self, fixturedef, request):
        if fixturedef.scope != "function":
            self.shared_fixtures.add(fixturedef.argname)
        return (yield)

    def pytest_runtest_logreport(self, report):
        self.outcomes.append(
            {
                "nodeid": report.nodeid,
                "phase": report.when,
                "outcome": report.outcome,
                "duration": report.duration,
            }
        )

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session, exitstatus):
        baseline_written = False
        for owner, name, original in self.restore:
            setattr(owner, name, original)
        if self.cov:
            self.cov.stop()
            data = self.cov.get_data()
            contexts = {}
            for name in data.measured_files():
                path = Path(name).resolve()
                if path.is_relative_to(self.root):
                    contexts[path.relative_to(self.root).as_posix()] = data.contexts_by_lineno(name)
            unchanged = self.files == self.inventory()
            if exitstatus == 0 and unchanged and not self.inventory_error and self.nodeids:
                write(
                    self.state,
                    seal(
                        {
                            "schema": 1,
                            "fingerprint": self.fingerprint,
                            "nodeids": self.nodeids,
                            "files": self.files,
                            "test_files": self.test_files,
                            "shared_fixtures": sorted(self.shared_fixtures),
                            "observed_concurrency": self.observed_concurrency,
                            "dependencies": dependencies(self.files, contexts),
                        }
                    ),
                )
                baseline_written = True
        if (
            self.selection
            and not self.record
            and not self.selection["selected"]
            and self.nodeids
            and exitstatus == 5
        ):
            session.exitstatus = 0
        write(
            self.report_path,
            {
                "schema": 1,
                "selection": self.selection,
                "collected": len(self.nodeids),
                "outcomes": self.outcomes,
                "baseline_written": baseline_written,
                "exitstatus": int(session.exitstatus),
                "inventory_error": self.inventory_error,
                "elapsed_seconds": time.perf_counter() - self.started,
            },
        )
