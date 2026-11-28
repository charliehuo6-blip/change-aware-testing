"""Common observation for every benchmark strategy; no reference failures reach selection."""

import json
import re
import time
from pathlib import Path

import pytest


def pytest_addoption(parser):
    parser.addoption("--evidence", required=False)
    parser.addoption("--filename-change", action="append", default=[])


def pytest_configure(config):
    if config.getoption("evidence"):
        config.pluginmanager.register(Evidence(config), "benchmark-evidence")


class Evidence:
    def __init__(self, config):
        self.config = config
        self.rows = []
        self.collected = []
        self.selected = []
        self.started = time.perf_counter()

    @pytest.hookimpl(tryfirst=True)
    def pytest_collection_modifyitems(self, session, config, items):
        self.collected = [item.nodeid for item in items]
        changed = config.getoption("filename_change")
        if not changed:
            return
        stems = {Path(path).stem for path in changed}
        chosen, excluded = [], []
        for item in items:
            test_stem = Path(item.nodeid.split("::")[0]).stem.removeprefix("test_")
            (chosen if test_stem in stems else excluded).append(item)
        items[:] = chosen
        config.hook.pytest_deselected(items=excluded)

    def pytest_collection_finish(self, session):
        self.selected = [item.nodeid for item in session.items]

    def pytest_runtest_logreport(self, report):
        row = {
            "nodeid": report.nodeid,
            "phase": report.when,
            "outcome": report.outcome,
            "duration": report.duration,
        }
        if report.failed:
            failure = report.longreprtext
            failure = failure.replace(str(self.config.rootpath), "<repository>")
            failure = re.sub(
                r"[A-Za-z]:[\\/][^\n]*?(?=Lib[\\/]site-packages)", "<environment>/", failure
            )
            failure = re.sub(r"[A-Za-z]:[\\/]Users[\\/][^\s'\"]+", "<local-path>", failure)
            row["failure"] = failure
        self.rows.append(row)

    def pytest_sessionfinish(self, session, exitstatus):
        result = {
            "collected": self.collected,
            "selected": self.selected,
            "outcomes": self.rows,
            "exitstatus": int(exitstatus),
            "pytest_seconds": time.perf_counter() - self.started,
        }
        Path(self.config.getoption("evidence")).write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
