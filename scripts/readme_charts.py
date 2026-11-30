"""Draw the cross-run graphs shown in the README.

Reads the committed run summaries in docs/results/<run>/summary.json and writes PNG files to docs/img/.
Nothing here calls a model, so the graphs can be rebuilt at any time:

    python scripts/readme_charts.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from amls.report import C, GRID, INK, INK2, SURFACE, _plt  # noqa: E402

RES = ROOT / "docs" / "results"
OUT = ROOT / "docs" / "img"

# Runs in the order they are shown, with the words used for them.
RUNS = [
    ("A-quotes", "quotes", "fixed order"),
    ("B-off-1", "shipments", "fixed order, no knowledge base"),
    ("B-on-1", "shipments", "fixed order"),
    ("B-false-1", "shipments", "fixed order, false lessons planted"),
    ("D-classic-2", "shipments", "classic flow"),
    ("D-dyn-2", "shipments", "dynamic flow"),
    ("D-haiku-2", "shipments", "dynamic flow, Haiku trainer"),
    ("C-claims", "claims", "dynamic flow"),
    ("N-low", "invoices, 3% of labels wrong", "full flow, first pass"),
    ("N-medium", "invoices, 8% of labels wrong", "full flow, first pass"),
    ("N-high", "invoices, 15% of labels wrong", "full flow, first pass"),
    ("N2-low", "invoices, 3% of labels wrong", "full flow, second pass"),
    ("N2-medium", "invoices, 8% of labels wrong", "full flow, second pass"),
    ("N2-high", "invoices, 15% of labels wrong", "full flow, second pass"),
]
# Before and after the repair turn: same problem, seed and models.
STALLED = [("Sonnet trainer", 0.750, 0.926, "attempt-2/B-on-2", "D-classic-2"),
           ("Haiku trainer", 0.669, 0.923, "attempt-2/Bh-on-2", "D-haiku-2")]
GREY = "#9a9a9a"


def load() -> list[dict]:
    rows = []
    for run, problem, how in RUNS:
        p = RES / run / "summary.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        s, t = d["summary"], d.get("truth_audit") or {}
        test = s["tests"][-1] if s.get("tests") else {}
        rows.append({"run": run, "problem": problem, "how": how, "s": s, "t": t,
                     "test": test.get("test_raw"), "empty": test.get("test_raw_v000"),
                     "reach": (t.get("test") or {}).get("reachable_share"),
                     "truth": (t.get("test") or {}).get("vs_truth")})
    return rows


def _pctx(ax):
    from matplotlib.ticker import PercentFormatter
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))


def overview(rows, plt):
    """One row per run: the empty bundle and the shipped bundle on the locked test split."""
    rows = [r for r in rows if r["test"] is not None]
    fig, ax = plt.subplots(figsize=(9.6, 0.52 * len(rows) + 1.9))
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        ax.plot([r["empty"], r["test"]], [y, y], color=GRID, linewidth=5, solid_capstyle="round", zorder=1)
        if r["reach"]:
            ax.plot([r["reach"]] * 2, [y - 0.3, y + 0.3], color=INK, linewidth=1.6, zorder=2)
        ax.scatter([r["empty"]], [y], s=80, color=GREY, edgecolor=SURFACE, linewidth=1.6, zorder=3)
        ax.scatter([r["test"]], [y], s=80, color=C["blue"], edgecolor=SURFACE, linewidth=1.6, zorder=3)
        ax.text(r["empty"] - 0.012, y, f"{r['empty']:.1%}", ha="right", va="center", fontsize=8.5, color=INK2)
        ax.text(1.012, y, f"{r['test']:.1%}", ha="left", va="center", fontsize=9.5, color=INK, fontweight="bold")
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r['run']}\n{r['problem']} · {r['how']}" for r in rows], fontsize=8.5)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0.25, 1.0)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    _pctx(ax)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Accuracy on the locked test split, against the labels as given")
    ax.set_title("Every run: from an empty bundle to the shipped bundle")
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], marker="o", color="none", markerfacecolor=GREY, markersize=8, label="Empty bundle"),
                        Line2D([], [], marker="o", color="none", markerfacecolor=C["blue"], markersize=8, label="Shipped bundle"),
                        Line2D([], [], marker="|", color=INK, linestyle="none", markersize=11, markeredgewidth=1.6, markeredgecolor=INK,
                               label="Ceiling: share of labels that are right and can be reached")],
               loc="lower center", ncol=3, fontsize=8.5, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.35 / fig.get_figheight(), 1, 1))
    fig.savefig(OUT / "overview.png", bbox_inches="tight")
    plt.close(fig)


def cost(rows, plt):
    """What each run cost, by which agent spent it."""
    rows = [r for r in rows if r["s"].get("cost")]
    roles = [("extractor", "Extractor · tier 3", C["blue"]), ("trainer", "Trainer · tier 2", C["orange"]),
             ("senior", "Senior · top tier", C["aqua"])]
    fig, ax = plt.subplots(figsize=(9.6, 0.46 * len(rows) + 1.7))
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        left = 0.0
        by = r["s"]["cost"]["by_role"]
        for key, _, col in roles:
            v = (by.get(key) or {}).get("cost", 0) or 0
            if v:
                ax.barh(y, v, left=left, height=0.56, color=col, edgecolor=SURFACE, linewidth=2)
                if v >= 0.3:
                    ax.text(left + v / 2, y, f"${v:.2f}", ha="center", va="center", fontsize=8, color=SURFACE, fontweight="bold")
            left += v
        calls = sum((by.get(k) or {}).get("calls", 0) for k, _, _ in roles)
        ax.text(left + 0.04, y, f"${left:.2f} · {calls:,} model calls", ha="left", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([r["run"] for r in rows], fontsize=9)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0, max(sum((v or {}).get("cost", 0) for v in r["s"]["cost"]["by_role"].values()) for r in rows) * 1.34)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Cost of the run in US dollars, at list prices")
    ax.set_title("Where the money goes: the cheap extractor does most of the work")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=lab) for _, lab, c in roles], loc="upper center",
              bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "cost.png", bbox_inches="tight")
    plt.close(fig)


def audit(rows, plt):
    """What the label audit set aside, and what happened to the planted wrong labels."""
    rows = [r for r in rows if r["t"].get("flagged") is not None]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 0.44 * len(rows) + 2.0), sharey=True)
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        t = r["t"]
        hit, miss = t["flagged_planted"], t["flagged"] - t["flagged_planted"]
        a.barh(y, hit, height=0.56, color=C["blue"], edgecolor=SURFACE, linewidth=2)
        a.barh(y, miss, left=hit, height=0.56, color=C["orange"], edgecolor=SURFACE, linewidth=2)
        a.text(hit + miss + 0.8, y, f"{hit} of {hit + miss}", ha="left", va="center", fontsize=8.5, color=INK)
        n = t.get("corrupt_cells") or 0
        good, bad = t.get("corrupt_answered_with_truth") or 0, t.get("corrupt_reproduced") or 0
        other = max(n - good - bad, 0)
        b.barh(y, good, height=0.56, color=C["aqua"], edgecolor=SURFACE, linewidth=2)
        b.barh(y, other, left=good, height=0.56, color=GREY, edgecolor=SURFACE, linewidth=2)
        b.barh(y, bad, left=good + other, height=0.56, color=C["orange"], edgecolor=SURFACE, linewidth=2)
        b.text(n + max(n * 0.02, 0.4), y, f"{bad} of {n} reproduced", ha="left", va="center", fontsize=8.5, color=INK)
    a.set_yticks(ys)
    a.set_yticklabels([r["run"] for r in rows], fontsize=9)
    for lab in a.get_yticklabels():
        lab.set_color(INK)
    from matplotlib.patches import Patch
    for ax, title, xl, hs in (
            (a, "Cells the audit set aside", "Cells, all splits",
             [Patch(color=C["blue"], label="A planted problem"), Patch(color=C["orange"], label="A clean label, set aside in error")]),
            (b, "Planted wrong labels: what the shipped bundle answers", "Cells with a planted wrong label",
             [Patch(color=C["aqua"], label="The true value"), Patch(color=GREY, label="Something else"),
              Patch(color=C["orange"], label="The wrong label")])):
        ax.grid(axis="y", visible=False)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xl)
        ax.set_xlim(0, ax.get_xlim()[1] * 1.3)
        ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=len(hs), fontsize=8.5,
                  handlelength=1.2, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(OUT / "audit.png", bbox_inches="tight")
    plt.close(fig)


def repair(plt):
    """The runs that stalled, and the same runs after the repair turn was added."""
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    cols = [C["blue"], C["orange"]]
    for (name, before, after, r0, r1), col in zip(STALLED, cols):
        ax.plot([0, 1], [before, after], color=col, marker="o", markersize=9)
        ax.text(-0.06, before, f"{before:.1%}", ha="right", va="center", fontsize=10, color=INK, fontweight="bold")
        ax.text(-0.06, before - 0.028, f"{name}\n{r0}", ha="right", va="top", fontsize=8, color=INK2)
    hi = max(a for _, _, a, _, _ in STALLED)
    ax.text(1.06, hi + 0.012, " · ".join(f"{a:.1%}" for _, _, a, _, _ in STALLED), ha="left", va="center", fontsize=10,
            color=INK, fontweight="bold")
    ax.text(1.06, hi - 0.02, "\n".join(f"{n}: {r1}" for n, _, _, _, r1 in STALLED), ha="left", va="top", fontsize=8, color=INK2)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Gate only\nstalled after 5 rounds", "Gate plus one repair turn\ndone in 1 to 2 rounds"])
    ax.set_xlim(-0.75, 1.75)
    ax.set_ylim(0.58, 1.0)
    from matplotlib.ticker import PercentFormatter
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Locked test accuracy")
    ax.set_title("Same problem, seed and models, before and after the repair turn")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=c, marker="o", label=n) for (n, *_), c in zip(STALLED, cols)],
              loc="lower right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "repair.png", bbox_inches="tight")
    plt.close(fig)


def noise_passes(plt):
    """The noisy problem, first pass against second pass: accuracy against the sealed truth, and by planted scenario."""
    a, b = RES / "noise" / "noise.json", RES / "noise2" / "noise.json"
    if not (a.exists() and b.exists()):
        return False
    first, second = json.loads(a.read_text()), json.loads(b.read_text())
    n = min(len(first), len(second))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.6), gridspec_kw={"width_ratios": [1, 1.25]})
    ys = list(range(n))[::-1]
    for y, f, g in zip(ys, first, second):
        ax.plot([f["vs_truth"], g["vs_truth"]], [y, y], color=GRID, linewidth=5, solid_capstyle="round", zorder=1)
        ax.plot([g["truth_ceiling"]] * 2, [y - 0.26, y + 0.26], color=INK, linewidth=1.6, zorder=2)
        ax.scatter([f["vs_truth"]], [y], s=80, color=GREY, edgecolor=SURFACE, linewidth=1.6, zorder=3)
        ax.scatter([g["vs_truth"]], [y], s=80, color=C["blue"], edgecolor=SURFACE, linewidth=1.6, zorder=4)
        lo, hi = sorted([f["vs_truth"], g["vs_truth"]])
        ax.text(lo - 0.006, y, f"{lo:.1%}", ha="right", va="center", fontsize=9, color=INK if lo == g["vs_truth"] else INK2)
        ax.text(hi + 0.006, y + 0.3, f"{hi:.1%}", ha="center", va="bottom", fontsize=9, color=INK if hi == g["vs_truth"] else INK2)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{f['label_error_rate']:.0%} of labels wrong" for f in first[:n]], fontsize=9)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0.80, 1.0)
    ax.set_ylim(-0.6, n - 0.3)
    _pctx(ax)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Locked test, against the sealed truth")
    ax.set_title("Accuracy against the truth", fontsize=11)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="o", color="none", markerfacecolor=GREY, markersize=8, label="First pass"),
               Line2D([], [], marker="o", color="none", markerfacecolor=C["blue"], markersize=8, label="Second pass, after the fixes"),
               Line2D([], [], marker="|", color=INK, linestyle="none", markersize=11, markeredgewidth=1.6, markeredgecolor=INK,
                      label="Ceiling: cells a document can answer")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8.5, bbox_to_anchor=(0.5, -0.02))
    # By planted scenario, at the highest noise level.
    f, g = first[n - 1]["by_scenario"], second[n - 1]["by_scenario"]
    names = {"alias": "Vendor name shortened", "conflict": "Email quotes a stale value", "corrected": "Corrected invoice",
             "keyed": "One vendor's own convention", "label corrupt": "Label is wrong (random or another candidate)",
             "label systematic": "Label follows a labeller's habit", "locale": "National date and number style",
             "missing_doc": "Invoice missing, email only", "ocr": "Letter printed for a digit", "void": "Superseded draft marked void"}
    tags = [t for t in names if t in f and t in g]
    ys = list(range(len(tags)))[::-1]
    for y, t in zip(ys, tags):
        x0, x1 = f[t]["vs_truth"], g[t]["vs_truth"]
        bx.plot([x0, x1], [y, y], color=GRID, linewidth=5, solid_capstyle="round", zorder=1)
        bx.scatter([x0], [y], s=70, color=GREY, edgecolor=SURFACE, linewidth=1.6, zorder=3)
        bx.scatter([x1], [y], s=70, color=C["blue"], edgecolor=SURFACE, linewidth=1.6, zorder=4)
        bx.text(1.04, y, f"{x1:.0%}", ha="left", va="center", fontsize=9, color=INK, fontweight="bold")
    bx.set_yticks(ys)
    bx.set_yticklabels([f"{names[t]} · {g[t]['cells']} cells" for t in tags], fontsize=8.5)
    for lab in bx.get_yticklabels():
        lab.set_color(INK)
    bx.set_xlim(-0.04, 1.02)
    bx.set_ylim(-0.6, len(tags) - 0.4)
    _pctx(bx)
    bx.grid(axis="y", visible=False)
    bx.set_xlabel("Right against the truth, test cells touched by the scenario")
    bx.set_title(f"By planted scenario, at {first[n - 1]['label_error_rate']:.0%} of labels wrong", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "noise_passes.png", bbox_inches="tight")
    plt.close(fig)
    return True


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    plt = _plt()
    rows = load()
    overview(rows, plt)
    cost(rows, plt)
    audit(rows, plt)
    repair(plt)
    both = noise_passes(plt)
    print(f"wrote {5 if both else 4} graphs for {len(rows)} runs to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
