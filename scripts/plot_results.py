"""Plot observed medians; three timing repeats do not establish confidence intervals."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import NullLocator, ScalarFormatter  # noqa: E402

summary = json.loads(Path("reports/summary.json").read_text())
cases = [c["case"] for c in summary["cases"]]
fig, (ax, count) = plt.subplots(1, 2, figsize=(13, 8), sharey=True, layout="constrained")
colors = {"full": "#64748b", "filename": "#b45309", "change_aware": "#2563eb", "testmon": "#15803d"}
for offset, (strategy, color) in zip((-0.24, -0.08, 0.08, 0.24), colors.items(), strict=True):
    rows = [
        next(r for r in summary["measurements"] if r["case"] == case and r["strategy"] == strategy)
        for case in cases
    ]
    ys = [i + offset for i in range(len(cases))]
    medians = [r["median_seconds"] for r in rows]
    ax.errorbar(
        medians,
        ys,
        xerr=[
            [r["median_seconds"] - min(r["wall_seconds"]) for r in rows],
            [max(r["wall_seconds"]) - r["median_seconds"] for r in rows],
        ],
        fmt="o",
        markersize=4,
        capsize=2,
        color=color,
        label=strategy,
        linewidth=1,
    )
    count.scatter(
        [100 * r["selected_counts"][0] / r["total_tests"] for r in rows], ys, color=color, s=28
    )
ax.set_xscale("log")
ax.set_xticks([2, 5, 10, 20, 40])
ax.xaxis.set_major_formatter(ScalarFormatter())
ax.xaxis.set_minor_locator(NullLocator())
ax.set_xlabel("Wall seconds: median and observed range (3 runs; log scale)")
count.set_xlabel("Selected tests (% of the declared scope)")
count.set_xlim(-3, 103)
ax.set_yticks(
    range(len(cases)),
    [c.replace("more-itertools-", "MI / ").replace("humanize-", "H / ") for c in cases],
)
ax.invert_yaxis()
ax.set_title("Startup, collection and selection costs are included")
count.set_title("Fewer selected tests need not mean a faster run")
for panel in (ax, count):
    panel.grid(axis="x", alpha=0.2)
    panel.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncols=2, frameon=False)
fig.savefig("reports/timing.png", dpi=170, bbox_inches="tight")
plt.close(fig)
