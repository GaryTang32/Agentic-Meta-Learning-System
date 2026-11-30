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

from amls.report import C, GRID, INK, INK2, SURFACE, _pct, _plt  # noqa: E402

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
    ("G-medium", "invoices, 8% of labels wrong", "full flow, graph and asking in doubt"),
    ("G2-medium", "invoices, 8% of labels wrong", "full flow, graph and asking, re-run"),
    ("G3-medium", "invoices, 8% of labels wrong", "full flow, errors counted by pattern"),
]
# The same data and seed five times, as the design changed.
MEDIUM = [("N-medium", "1 · first\npass"), ("N2-medium", "2 · after the\nfirst fixes"), ("G-medium", "3 · graph\nand asking"),
          ("G2-medium", "4 · re-run"), ("G3-medium", "5 · counted\nby pattern")]
JOURNEY_RUN = "G-medium"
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


def asking(plt):
    """The same problem, noise level and seed, run as the design changed: accuracy, what was spent, and who was asked."""
    runs = []
    for run, label in MEDIUM:
        p = RES / run / "summary.json"
        log = ROOT / "runs" / run / "log"
        if not p.exists() or not (log / "experiments.jsonl").exists():
            continue
        d = json.loads(p.read_text())
        exps = [json.loads(x) for x in (log / "experiments.jsonl").read_text().splitlines() if x.strip()]
        fixes = [e for e in exps if e["kind"] == "fix"]
        consults = [json.loads(x) for x in (log / "consults.jsonl").read_text().splitlines() if x.strip()] if (log / "consults.jsonl").exists() else []
        runs.append({"run": run, "label": label, "truth": d["truth_audit"]["test"]["vs_truth"], "ceiling": d["truth_audit"]["test"].get("answerable_share"),
                     "cost": d["summary"]["cost"]["by_role"], "accepted": sum(e["verdict"] == "accepted" for e in fixes),
                     "no_edit": sum(e["verdict"] == "no_change" for e in fixes),
                     "other": sum(e["verdict"] not in ("accepted", "no_change") for e in fixes),
                     "by_trainer": sum(c.get("opened_by") != "code" for c in consults), "by_code": sum(c.get("opened_by") == "code" for c in consults)})
    if len(runs) < 2:
        return False
    xs = list(range(len(runs)))
    fig, (a, b, c, d) = plt.subplots(1, 4, figsize=(15.6, 4.5))
    from matplotlib.ticker import PercentFormatter
    # 1. accuracy against the truth
    a.bar(xs, [r["truth"] for r in runs], width=0.56, color=C["blue"], edgecolor=SURFACE, linewidth=2)
    for x, r in zip(xs, runs):
        a.text(x, r["truth"] - 0.006, f"{r['truth']:.1%}", ha="center", va="top", fontsize=8.5, color=SURFACE, fontweight="bold")
        if r["ceiling"]:
            a.plot([x - 0.28, x + 0.28], [r["ceiling"]] * 2, color=INK, linewidth=1.8)
    a.set_ylim(0.84, 0.97)
    a.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    a.set_title("Locked test, against the truth", fontsize=10.5)
    a.text(0.02, 0.965, "black line: the ceiling", transform=a.transAxes, fontsize=8, color=INK2, va="top")
    # 2. cost by agent
    roles = [("extractor", "Extractor", C["blue"]), ("trainer", "Trainer", C["orange"]), ("senior", "Senior", C["aqua"])]
    for x, r in zip(xs, runs):
        base = 0.0
        for key, _, col in roles:
            v = (r["cost"].get(key) or {}).get("cost", 0) or 0
            b.bar(x, v, bottom=base, width=0.56, color=col, edgecolor=SURFACE, linewidth=2)
            if v >= 0.45:
                b.text(x, base + v / 2, f"${v:.2f}", ha="center", va="center", fontsize=8, color=SURFACE, fontweight="bold")
            base += v
        b.text(x, base + 0.08, f"${base:.2f}", ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
    b.set_ylim(0, max(sum((v or {}).get("cost", 0) for v in r["cost"].values()) for r in runs) * 1.2)
    b.set_title("Cost of the run, by agent", fontsize=10.5)
    from matplotlib.patches import Patch
    b.legend(handles=[Patch(color=col, label=lab) for _, lab, col in roles], loc="upper left", fontsize=8, handlelength=1.1)
    # 3. what became of the fix proposals
    parts = [("accepted", "Accepted by the gate", C["aqua"]), ("no_edit", "Proposed no edit", GREY), ("other", "Rejected or refused", C["orange"])]
    for x, r in zip(xs, runs):
        base = 0
        for key, _, col in parts:
            v = r[key]
            if v:
                c.bar(x, v, bottom=base, width=0.56, color=col, edgecolor=SURFACE, linewidth=2)
                c.text(x, base + v / 2, str(v), ha="center", va="center", fontsize=9, color=SURFACE, fontweight="bold")
            base += v
    c.set_ylim(0, max(r["accepted"] + r["no_edit"] + r["other"] for r in runs) * 1.32)
    c.set_title("Fix proposals", fontsize=10.5)
    c.legend(handles=[Patch(color=col, label=lab) for _, lab, col in parts], loc="upper left", fontsize=8, handlelength=1.1)
    # 4. who opened the consultations
    who = [("by_trainer", "Asked by the trainer", C["magenta"]), ("by_code", "Opened by code", C["yellow"])]
    for x, r in zip(xs, runs):
        base = 0
        for key, _, col in who:
            v = r[key]
            if v:
                d.bar(x, v, bottom=base, width=0.56, color=col, edgecolor=SURFACE, linewidth=2)
                d.text(x, base + v / 2, str(v), ha="center", va="center", fontsize=9, color=INK, fontweight="bold")
            base += v
        if base == 0:
            d.text(x, 0.12, "0", ha="center", va="bottom", fontsize=9, color=INK2)
    d.set_ylim(0, max(max(r["by_trainer"] + r["by_code"] for r in runs), 1) * 1.32)
    d.set_title("Consultations with the senior", fontsize=10.5)
    d.legend(handles=[Patch(color=col, label=lab) for _, lab, col in who], loc="upper left", fontsize=8, handlelength=1.1)
    for ax in (a, b, c, d):
        ax.set_xlim(-0.6, len(runs) - 0.4)
        ax.set_xticks(xs)
        ax.set_xticklabels([r["label"] for r in runs], fontsize=8)
        for lab in ax.get_xticklabels():
            lab.set_color(INK)
        ax.grid(axis="x", visible=False)
    fig.suptitle("The same invoices, noise level and seed, as the design changed", x=0.01, ha="left", fontweight="bold", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / "asking.png", bbox_inches="tight")
    plt.close(fig)
    return True


def journey(plt):
    """The journey graph of one real run, drawn in layers: error types, the causes named under them, the experiments
    that addressed each cause, and the solutions proposed. Read from the run's records, as the graph database is."""
    from amls import graph
    from amls.context import Context
    ws = ROOT / "runs" / JOURNEY_RUN
    if not ws.exists():
        return False
    d = graph.collect(Context.open(str(ws)))
    local = lambda i: "/" not in i                                                     # noqa: E731  leave out what an earlier problem brought
    exps = sorted(e for e in d.nodes["Experiment"] if local(e))
    causes = {c: v for c, v in d.nodes["Cause"].items() if local(c) and any(k[1] in exps and k[3] == c for k in d.rels["ADDRESSED"])}
    sols = {i: v for i, v in d.nodes["Solution"].items() if local(i)}
    cons = {i: v for i, v in d.nodes["Consultation"].items() if local(i)}
    addr = [(k[1], k[3]) for k in d.rels["ADDRESSED"] if k[1] in exps and k[3] in causes]
    prop = [(k[1], k[3]) for k in d.rels["PROPOSED"] if k[1] in exps and k[3] in sols]
    typ = [(k[1], k[3]) for k in d.rels["OF_TYPE"] if k[1] in causes]
    foll = [(k[1], k[3]) for k in d.rels["FOLLOWED"] if k[1] in exps and k[3] in cons]
    types = sorted({t for _, t in typ})
    n = len(exps)
    ey = {e: (n - 1 - i) * 3.4 for i, e in enumerate(exps)}

    def spread(items: dict, anchor: dict, gap: float) -> dict:
        """Place items near the mean height of what they join, then push them apart."""
        want = sorted(items, key=lambda i: (-anchor.get(i, 0), i))
        ys, last = {}, None
        for i in want:
            y = anchor.get(i, 0)
            y = y if last is None else min(y, last - gap)
            ys[i] = last = y
        return ys

    def mean(vals):
        vals = list(vals)
        return sum(vals) / len(vals) if vals else 0.0

    cy = spread(causes, {c: mean(ey[e] for e, cc in addr if cc == c) for c in causes}, 1.15)
    sy = spread(sols, {s_: mean(ey[e] for e, ss in prop if ss == s_) for s_ in sols}, 1.05)
    ty = spread({t: 1 for t in types}, {t: mean(cy[c] for c, tt in typ if tt == t) for t in types}, 3.0)
    X = {"type": -0.9, "cause": 2.3, "consult": 4.1, "exp": 5.2, "sol": 7.3}
    fig, ax = plt.subplots(figsize=(12.6, max(7.4, 0.36 * max(len(causes), len(sols)) + 1.6)))

    def edge(x0, y0, x1, y1, col=GRID, lw=0.9):
        ax.plot([x0, x1], [y0, y1], color=col, linewidth=lw, zorder=1, solid_capstyle="round")

    for c, t in typ:
        edge(X["type"], ty[t], X["cause"], cy[c])
    for e, c in addr:
        edge(X["cause"], cy[c], X["exp"], ey[e], col="#c9dcf5", lw=1.1)
    for e, s_ in prop:
        edge(X["exp"], ey[e], X["sol"], sy[s_], col="#f7d3c2", lw=1.1)
    for e, c in foll:
        edge(X["consult"], ey[e] + 1.25, X["exp"], ey[e], col=C["magenta"], lw=1.3)
    for t in types:
        ax.scatter([X["type"]], [ty[t]], s=260, marker="h", color=C["yellow"], edgecolor=SURFACE, linewidth=1.6, zorder=3)
        ax.text(X["type"] - 0.14, ty[t], t.replace("_", " "), ha="right", va="center", fontsize=9, color=INK, fontweight="bold")
    for c, v in causes.items():
        ax.scatter([X["cause"]], [cy[c]], s=60 + 26 * (v.get("cases") or 0), color=C["blue"], edgecolor=SURFACE, linewidth=1.4, zorder=3)
        name = v.get("name", "")
        ax.text(X["cause"] - 0.16, cy[c] + 0.34, (name if len(name) <= 40 else name[:39] + "…") + f" · {v.get('cases') or 0}", ha="right", va="center",
                fontsize=7.4, color=INK)
    for e in exps:
        v = d.nodes["Experiment"][e]
        ok = v["verdict"] == "accepted"
        ax.scatter([X["exp"]], [ey[e]], s=330, marker="s", color=C["aqua"] if ok else GREY, edgecolor=SURFACE, linewidth=1.6, zorder=3)
        gain = v.get("gain")
        ax.text(X["exp"], ey[e] - 0.62, e + (f"  {gain:+.0f} cells" if ok and gain is not None else "  accepted" if ok else "  no edit" if v["verdict"] == "no_change"
                                             else f"  {v['verdict']}"), ha="center", va="top", fontsize=8.2, color=INK, fontweight="bold")
    for c in sorted({cc for _, cc in foll}):
        e = next(e for e, cc in foll if cc == c)
        ax.scatter([X["consult"]], [ey[e] + 1.25], s=190, color=C["magenta"], edgecolor=SURFACE, linewidth=1.4, zorder=3)
        ax.text(X["consult"] - 0.16, ey[e] + 1.25, f"{c} · senior", ha="right", va="center", fontsize=7.6, color=INK)
    for s_, v in sols.items():
        left_alone = v.get("kind") == "none"
        ok = v.get("outcome") == "accepted"
        ax.scatter([X["sol"]], [sy[s_]], s=120, marker="D", color=GREY if left_alone else C["aqua"] if ok else C["orange"],
                   edgecolor=SURFACE, linewidth=1.4, zorder=3)
        words = v.get("text", "")
        ax.text(X["sol"] + 0.16, sy[s_], f"{'left alone' if left_alone else v.get('kind', '')}: " + (words if len(words) <= 54 else words[:53] + "…"),
                ha="left", va="center", fontsize=7.4, color=INK)
    top = max([*ey.values(), *cy.values(), *sy.values(), *ty.values()]) + 2.3
    for key, title in (("type", "Error type\nset by code"), ("cause", "Cause · cases\nnamed by the trainer"), ("exp", "Experiment\nmeasured by the gate"),
                       ("sol", "Solution\nproposed by the trainer")):
        ax.text(X[key], top, title, ha="center", va="bottom", fontsize=9, color=INK2)
    lo = min([*ey.values(), *cy.values(), *sy.values(), *ty.values()]) - 1.6
    ax.set_xlim(-2.8, 11.6)
    ax.set_ylim(lo, top + 1.5)
    ax.axis("off")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="s", color="none", markerfacecolor=C["aqua"], markersize=10, label="Experiment accepted"),
                       Line2D([], [], marker="s", color="none", markerfacecolor=GREY, markersize=10, label="Experiment made no edit"),
                       Line2D([], [], marker="D", color="none", markerfacecolor=C["aqua"], markersize=8, label="Solution accepted"),
                       Line2D([], [], marker="D", color="none", markerfacecolor=GREY, markersize=8, label="Cause left alone"),
                       Line2D([], [], marker="D", color="none", markerfacecolor=C["orange"], markersize=8, label="Solution not accepted"),
                       Line2D([], [], marker="o", color="none", markerfacecolor=C["magenta"], markersize=9, label="Consultation with the senior")],
              loc="lower center", ncol=6, fontsize=8, bbox_to_anchor=(0.5, -0.03), handletextpad=0.3, columnspacing=1.2)
    ax.set_title(f"The journey graph of one real run ({JOURNEY_RUN}): {len(types)} error types, {len(causes)} causes addressed, "
                 f"{len(exps)} experiments, {len(sols)} solutions", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(OUT / "journey_graph.png", bbox_inches="tight")
    plt.close(fig)
    return True


def generalise(plt):
    """What a fix written for the pattern would have added, run by run: the stored answers of each shipped bundle,
    with a tool for every letter commonly printed for a digit applied on top. Worked out by scripts/whatif_general_fix.py."""
    src = RES / "generalise" / "whatif.json"
    if not src.exists():
        return False
    rows = json.loads(src.read_text())
    noise = {"low": "3%", "medium": "8%", "high": "15%"}
    fig, ax = plt.subplots(figsize=(10.6, 0.62 * len(rows) + 1.5))
    splits, colors = ["train", "val", "test"], [C["blue"], C["orange"], C["aqua"]]
    ys = list(range(len(rows)))[::-1]
    labels = []
    for y, r in zip(ys, rows):
        left = 0
        for sp, col in zip(splits, colors):
            s = r["splits"].get(sp)
            gain = (s["right_after_truth"] - s["right_before_truth"]) if s else 0
            if gain:
                ax.barh(y, gain, left=left, height=0.56, color=col, edgecolor=SURFACE, linewidth=2, zorder=3)
                ax.text(left + gain / 2, y, str(gain), ha="center", va="center", fontsize=9, color=SURFACE, fontweight="bold", zorder=4)
                left += gain
        ax.text(left + 0.12, y, f"+{left} cells" if left else "nothing to add", ha="left", va="center", fontsize=9,
                color=INK if left else INK2, fontweight="bold" if left else "normal")
        form, letters = r["form_of_the_shipped_fix"], " ".join(r["letters_it_names"])
        shown = r.get("changed_training_cases_the_trainer_was_shown", 0)
        how = {"none": "no fix: the trainer was shown " + ("no case of it" if not shown else f"{shown} case(s) of it"), "card rule": f"card rule for the class: {letters}",
               "tool": (f"tool for the two letters seen: {letters}" if len(r["letters_it_names"]) <= 2 else f"tool for the class: {letters}")}[form]
        level = noise.get(r["problem"].split("-")[-1], "")
        labels.append(f"{r['run']} · {level} of labels wrong\n{how}")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=8.6)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0, 5.6)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xticks(range(0, 6))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Invoice numbers a tool written for the whole pattern would also turn right, against the sealed truth")
    ax.set_title("Listing the letters seen, against writing the fix for the pattern", fontsize=11, loc="left")
    from matplotlib.patches import Patch
    names = {"train": "Training cases", "val": "Validation cases", "test": "Locked test cases"}
    ax.legend(handles=[Patch(facecolor=c, edgecolor=SURFACE, label=names[sp]) for sp, c in zip(splits, colors)], loc="lower right",
              fontsize=8.5, frameon=False, ncol=1)
    fig.tight_layout()
    fig.savefig(OUT / "generalise.png", bbox_inches="tight")
    plt.close(fig)
    return True


# One finished run on the full flow, taken apart call by call.
ANATOMY_RUN = "G2-medium"
STEPS = [  # (key, words, agent)
    ("measure", "Measure the working bundle\non training cases", "extractor"),
    ("gate", "Full runs for the gate\nold bundle against new", "extractor"),
    ("trial", "Small tests\nbefore a full run", "extractor"),
    ("seal", "Validate each sealed bundle", "extractor"),
    ("test", "Locked test, once", "extractor"),
    ("plan", "Choose the next move", "trainer"),
    ("bootstrap", "Write the first bundle", "trainer"),
    ("notes", "One note per error cell", "trainer"),
    ("fix", "Fix proposals and repairs", "trainer"),
    ("consult", "Answer the trainer's questions", "senior"),
    ("distil", "Distil lessons and coaching", "senior"),
    ("suspects", "Check suspect labels, blind", "senior"),
]


def _step_of(call: dict, split_of: dict) -> str:
    """Which step of the loop a recorded model call belongs to, read from its purpose line."""
    import re
    p = call["purpose"]
    if call["role"] == "extractor":
        if " cand-" in p:
            return "gate"
        if " trial-" in p:
            return "trial"
        m = re.search(r"\b(c\d{4})\b", p)
        return {"train": "measure", "val": "seal", "test": "test"}.get(split_of.get(m.group(1) if m else "", ""), "measure")
    if call["role"] == "trainer":
        for key in ("plan", "bootstrap", "notes"):
            if p.startswith(f"trainer {key}"):
                return key
        return "fix"
    for key in ("consult", "suspects"):
        if p.startswith(f"senior {key}"):
            return key
    return "distil"


def anatomy(plt):
    """One run taken apart: how many model calls each step of the loop makes, and what they cost."""
    ws = ROOT / "runs" / ANATOMY_RUN
    if not (ws / "log" / "llm_calls.jsonl").exists():
        return False
    calls = [json.loads(line) for line in (ws / "log" / "llm_calls.jsonl").read_text().splitlines() if line.strip()]
    cfg = json.loads((ws / "config.json").read_text())
    root = Path(cfg["problem_root"])
    splits = json.loads(((root if root.is_absolute() else ROOT / root) / "splits.json").read_text())
    split_of = {c: name for name, ids in splits.items() for c in ids}
    n, usd = {k: 0 for k, _, _ in STEPS}, {k: 0.0 for k, _, _ in STEPS}
    for c in calls:
        k = _step_of(c, split_of)
        n[k] += 1
        usd[k] += c.get("cost") or 0.0
    color = {"extractor": C["blue"], "trainer": C["orange"], "senior": C["aqua"]}
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 6.0), sharey=True, gridspec_kw={"width_ratios": [1, 1]})
    ys = list(range(len(STEPS)))[::-1]
    for y, (k, _, who) in zip(ys, STEPS):
        ax.barh(y, n[k], height=0.6, color=color[who], zorder=3)
        ax.text(n[k] + max(n.values()) * 0.015, y, f"{n[k]:,}", ha="left", va="center", fontsize=9, color=INK)
        bx.barh(y, usd[k], height=0.6, color=color[who], zorder=3)
        bx.text(usd[k] + max(usd.values()) * 0.015, y, f"${usd[k]:.2f}", ha="left", va="center", fontsize=9, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([w for _, w, _ in STEPS], fontsize=8.8)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    for a, top, word in ((ax, max(n.values()), "Model calls"), (bx, max(usd.values()), "Cost in US dollars, at list prices")):
        a.set_xlim(0, top * 1.16)
        a.grid(axis="y", visible=False)
        a.set_xlabel(word)
        a.set_ylim(-0.6, len(STEPS) - 0.4)
    ax.set_title(f"One run, taken apart: {len(calls):,} model calls", fontsize=11)
    bx.set_title(f"and what they cost: ${sum(usd.values()):.2f}", fontsize=11)
    from matplotlib.patches import Patch
    names = {"extractor": "Extractor · tier 3", "trainer": "Trainer · tier 2", "senior": "Senior · top tier"}
    fig.legend(handles=[Patch(color=color[k], label=names[k]) for k in ("extractor", "trainer", "senior")], loc="lower center", ncol=3,
               fontsize=8.8, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "anatomy.png", bbox_inches="tight")
    plt.close(fig)
    return True


# Every source file of the package, by the job it does.
JOBS = [
    ("The agents: where a model is called", C["orange"],
     ["trainer.py", "senior.py", "consult.py", "extractor.py", "protocol.py", "llm.py", "skills/*.md"]),
    ("The code skeleton: what no agent can change", C["blue"],
     ["loop.py", "gate.py", "audit.py", "bundle.py", "scoring.py", "flow.py", "sandbox.py", "runner.py", "dataset.py", "context.py",
      "brief.py", "flows/*.toml"]),
    ("Records and memory", C["aqua"], ["store.py", "kb.py", "graph.py", "index.py"]),
    ("Checking and reporting", C["yellow"], ["verify.py", "report.py", "cli.py"]),
    ("Test rig: simulator, synthetic problems, tests", GREY,
     ["sim.py", "datagen.py", "datagen_claims.py", "datagen_invoices.py", "../tests/*.py"]),
]


def codebase(plt):
    """What the package is made of: lines per source file, grouped by the job the file does."""
    pkg = ROOT / "amls"
    rows = []
    for job, col, files in JOBS:
        for f in files:
            paths = sorted(pkg.glob(f)) if "*" in f else [pkg / f]
            lines = sum(len(x.read_text(encoding="utf-8").splitlines()) for x in paths if x.exists())
            name = {"skills/*.md": "skills/*.md · the agents' written instructions", "flows/*.toml": "flows/*.toml · the three loops",
                    "../tests/*.py": "tests/*.py"}.get(f, f)
            rows.append((job, col, name, lines))
    total = sum(r[3] for r in rows)
    fig, ax = plt.subplots(figsize=(9.8, 0.27 * len(rows) + 2.2))
    y, ticks, labels, seen = 0, [], [], set()
    for job, col, name, lines in rows:
        if job not in seen:
            seen.add(job)
            y -= 0.9 if ticks else 0
            share = sum(r[3] for r in rows if r[0] == job)
            ax.text(0, y + 0.72, f"{job} · {share:,} lines, {share / total:.0%}", fontsize=9, color=INK, fontweight="bold", va="center")
        ax.barh(y, lines, height=0.62, color=col, zorder=3)
        ax.text(lines + 14, y, f"{lines:,}", ha="left", va="center", fontsize=8.2, color=INK2)
        ticks.append(y)
        labels.append(name)
        y -= 1
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.4)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0, max(r[3] for r in rows) * 1.1)
    ax.set_ylim(y + 0.3, 1.3)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Lines")
    ax.set_title(f"What the system is made of: {total:,} lines, by the job each file does", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "codebase.png", bbox_inches="tight")
    plt.close(fig)
    return True


def transfer(plt):
    """The registered test T1: five instances of a fresh problem, each learned once with nothing carried in and once
    with the knowledge an earlier problem left. Validation accuracy against the sealed truth, round by round, and
    the paired difference in its mean. Read from docs/results/T1/analysis.json, which the registered script wrote."""
    src = RES / "T1" / "analysis.json"
    if not src.exists():
        return False
    a = json.loads(src.read_text())
    pairs, t = a["pairs"], a["transfer"]
    fig, axes = plt.subplots(2, 3, figsize=(11.4, 6.4))
    axes = axes.ravel()
    for ax, pr in zip(axes, pairs):
        ends = {arm: pr[arm]["val_truth_by_round"][-1] for arm in ("cold", "warm")}
        for arm, col, z in (("cold", GREY, 3), ("warm", C["blue"], 4)):
            m = pr[arm]
            ys = [m["val_truth_round0"]] + m["val_truth_by_round"]
            ax.plot(range(len(ys)), ys, color=col, marker="o", markersize=5.5, zorder=z)
            other = ends["warm" if arm == "cold" else "cold"]
            up = ys[-1] > other or (ys[-1] == other and arm == "warm")      # the higher end is labelled above its point, the lower below
            ax.annotate(f"{ys[-1]:.1%}", (len(ys) - 1, ys[-1]), xytext=(7, 7 if up else -7), textcoords="offset points", ha="left",
                        va="bottom" if up else "top", fontsize=8, color=col if arm == "warm" else INK2)
        d = pr["warm"]["primary_mean_val_truth"] - pr["cold"]["primary_mean_val_truth"]
        ax.set_title(f"Instance {pr['data_seed']} · mean over rounds {d * 100:+.1f} points", fontsize=9.5)
        ax.set_ylim(0.45, 1.0)
        ax.set_xlim(-0.2, 5.9)
        ax.set_xticks(range(6))
        ax.set_xticklabels(["empty", "1", "2", "3", "4", "5"], fontsize=8.5)
        _pct(ax)
        ax.set_xlabel("Round", fontsize=8.5)
    bx = axes[5]
    diffs = [d * 100 for d in t["differences"]]
    xs = range(len(diffs))
    bx.bar(xs, diffs, width=0.58, color=[C["blue"] if d > 0 else GREY for d in diffs], zorder=3)
    for x, d in zip(xs, diffs):
        bx.text(x, d + (0.15 if d >= 0 else -0.15), f"{d:+.1f}", ha="center", va="bottom" if d >= 0 else "top", fontsize=8.5, color=INK)
    mean = t["mean_difference"] * 100
    bx.axhline(mean, color=INK, linewidth=1.4, zorder=4)
    bx.text(-0.42, mean + 0.15, f"mean {mean:+.1f}", ha="left", va="bottom", fontsize=8.5, color=INK, fontweight="bold")
    bx.axhline(0, color=INK2, linewidth=0.8, zorder=2)
    bx.set_xticks(list(xs))
    bx.set_xticklabels([pr["data_seed"] for pr in pairs], fontsize=8.5)
    bx.set_xlabel("Instance", fontsize=8.5)
    bx.set_ylabel("Points, with carried knowledge minus without", fontsize=8)
    bx.set_ylim(min(diffs + [0]) - 1.0, max(diffs) + 1.2)
    bx.grid(axis="x", visible=False)
    bx.set_title(f"{t['positive']} of {t['pairs']} positive · p = {t['p_one_sided_sign_flip']:.3f} · {t['verdict']}", fontsize=9.5)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=GREY, marker="o", markersize=6, label="Nothing carried in"),
                        Line2D([], [], color=C["blue"], marker="o", markersize=6, label="Knowledge carried from the invoices problem")],
               loc="lower center", ncol=2, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("A fresh problem, learned with and without carried knowledge: validation accuracy against the truth",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    fig.savefig(OUT / "transfer.png", bbox_inches="tight")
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
    made = 4 + sum(bool(f(plt)) for f in (noise_passes, asking, journey, generalise, anatomy, codebase, transfer))
    print(f"wrote {made} graphs for {len(rows)} runs to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
