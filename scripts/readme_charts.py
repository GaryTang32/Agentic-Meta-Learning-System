"""Draw the cross-run graphs shown in the documents.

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

from amls.report import C, GRID, INK, INK2, SEQ, SURFACE, _pct, _plt  # noqa: E402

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
      "brief.py", "util.py", "flows/*.toml"]),
    ("Records and memory", C["aqua"], ["store.py", "kb.py", "graph.py", "index.py"]),
    ("Checking and reporting", C["yellow"], ["verify.py", "report.py", "cli.py"]),
    ("Test rig: simulator, synthetic problems, tests", GREY,
     ["sim.py", "datagen.py", "datagen_claims.py", "datagen_invoices.py", "datagen_workorders.py", "../tests/*.py"]),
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


def transfer_tests(plt):
    """The three registered tests of carried knowledge side by side: the paired difference in the registered measure,
    with carried knowledge minus without, for each of the five instances of each test, and the mean. Read from the
    analysis.json each registered analysis wrote."""
    tests = [("T1", "Lessons from another problem,\nshown as one cut line each"),
             ("T2", "Lessons from another problem,\nprinted in full"),
             ("T3", "Lessons from another instance\nof the same problem, in full")]
    data = []
    for name, what in tests:
        src = RES / name / "analysis.json"
        if not src.exists():
            return False
        a = json.loads(src.read_text())
        data.append((name, what, [pr["data_seed"] for pr in a["pairs"]], a["transfer"]))
    lo = min(d * 100 for _, _, _, t in data for d in t["differences"])
    hi = max(d * 100 for _, _, _, t in data for d in t["differences"])
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.3), sharey=True)
    for ax, (name, what, seeds, t) in zip(axes, data):
        diffs = [d * 100 for d in t["differences"]]
        xs = range(len(diffs))
        ax.bar(xs, diffs, width=0.58, color=[C["blue"] if d > 0 else GREY for d in diffs], zorder=3)
        for x, d in zip(xs, diffs):
            ax.text(x, d + (0.15 if d >= 0 else -0.15), f"{d:+.1f}", ha="center", va="bottom" if d >= 0 else "top", fontsize=8.5, color=INK)
        mean = t["mean_difference"] * 100
        ax.axhline(0, color=INK2, linewidth=0.8, zorder=2)
        at = len(diffs) + 0.35                                   # the mean has its own place, right of the instances
        ax.plot([at - 0.38, at + 0.38], [mean, mean], color=INK, linewidth=2.2, zorder=4, solid_capstyle="butt")
        ax.text(at, mean + (0.15 if mean >= 0 else -0.15), f"{mean:+.1f}", ha="center", va="bottom" if mean >= 0 else "top",
                fontsize=8.5, color=INK, fontweight="bold")
        ax.set_xticks(list(xs) + [at])
        ax.set_xticklabels([str(s) for s in seeds] + ["mean"], fontsize=8.5)
        ax.set_xlim(-0.6, at + 0.65)
        ax.set_xlabel("Instance", fontsize=8.5)
        ax.set_ylim(lo - 1.2, hi + 1.4)
        ax.grid(axis="x", visible=False)
        verdict = t["verdict"].replace(" at this sample size", "")
        ax.set_title(f"{name} · {what}\n{t['positive']} of {t['pairs']} positive · p = {t['p_one_sided_sign_flip']:.3f} · {verdict}", fontsize=9.2)
    axes[0].set_ylabel("Points, with carried knowledge minus without", fontsize=8.5)
    fig.suptitle("Three registered tests of carried knowledge: the difference it made on each instance",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / "transfer_tests.png", bbox_inches="tight")
    plt.close(fig)
    return True


def weaker_trainer(plt):
    """T4: a Haiku trainer asked for ten rounds, beside the stored Sonnet run on the same instance. One panel an
    instance. A solid line covers the rounds the run made; after its last round the score is carried flat, as the
    registration counts it, and drawn dotted. Read from docs/results/T4/analysis.json."""
    src = RES / "T4" / "analysis.json"
    if not src.exists():
        return False
    a = json.loads(src.read_text())
    runs = a["runs"]
    fig, axes = plt.subplots(1, len(runs), figsize=(12.4, 3.9), sharey=True)
    lo = min(min(r[k]["val_truth_by_round"]) for r in runs for k in ("weak", "strong")) * 100
    for i, (ax, r) in enumerate(zip(axes, runs)):
        ends = []
        for key, name, col in (("strong", "Sonnet", GREY), ("weak", "Haiku", C["blue"])):
            ys = [v * 100 for v in r[key]["val_truth_by_round"]]
            n = min(r[key]["rounds_run"], len(ys))
            xs = list(range(1, len(ys) + 1))
            ax.plot(xs[n - 1:], ys[n - 1:], color=col, linewidth=1.6, linestyle=(0, (1, 2)), zorder=3)
            ax.plot(xs[:n], ys[:n], color=col, linewidth=2, marker="o", markersize=4.5, markeredgecolor=SURFACE,
                    markeredgewidth=0.8, zorder=4)
            ends.append((ys[-1], name, col))
        ends.sort()
        if ends[1][0] - ends[0][0] < 3.4:                         # keep the two end labels apart
            mid = (ends[0][0] + ends[1][0]) / 2
            ends = [(mid - 1.7, *ends[0][1:], ends[0][0]), (mid + 1.7, *ends[1][1:], ends[1][0])]
        else:
            ends = [(e[0], e[1], e[2], e[0]) for e in ends]
        for at, name, col, value in ends:
            ax.text(10.3, at, f"{name}\n{value:.1f}%", fontsize=7.8, color=INK, va="center", ha="left", linespacing=1.05)
        ax.axvline(5.5, color=INK2, linewidth=0.8, linestyle=(0, (4, 3)), zorder=2)
        ax.set_xlim(0.5, 13.4)
        ax.set_xticks([1, 3, 5, 7, 10])
        ax.set_ylim(lo - 2, 100)
        ax.grid(axis="x", visible=False)
        ax.set_xlabel("Round", fontsize=8.5)
        ax.set_title(f"Instance {r['data_seed']}\nHaiku made {r['weak']['rounds_run']} of 10 rounds", fontsize=9)
        if i == 0:
            ax.text(5.65, lo - 1.4, "late gain is counted\nfrom here", fontsize=7.5, color=INK2, va="bottom", ha="left")
    axes[0].set_ylabel("Validation against the truth, %", fontsize=8.5)
    g = a["late_gain"]
    fig.suptitle(f"A weaker trainer asked for ten rounds: no run improved after round 5 "
                 f"(late gain {g['positive']} of {g['runs']} positive, mean {g['mean_late_gain'] * 100:+.1f} points)",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, "Solid: rounds the run made. Dotted: the last sealed bundle, carried flat after the run stopped. "
             "Sonnet runs are the stored T3 runs, which were asked for 5 rounds.", fontsize=8, color=INK2, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(OUT / "weaker_trainer.png", bbox_inches="tight")
    plt.close(fig)
    return True


def _facts() -> dict | None:
    """The audit's numbers, written by scripts/audit_evidence.py from the records."""
    src = RES / "audit" / "facts.json"
    return json.loads(src.read_text()) if src.exists() else None


def gate_audit(plt):
    """Left: every decision the gate made after a full run, as gain divided by threshold. Right: the gate's question put
    to pairs of runs in which nothing differs, as gain divided by its standard error."""
    f = _facts()
    if not f:
        return False
    import math
    import random
    g, nl = f["gate"], f["gate_null"]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.4, 4.3), gridspec_kw={"width_ratios": [1.25, 1]})
    rnd = random.Random(7)
    rows = [("Rejected", g["rejected_ratios"], C["orange"]), ("Accepted · a fix", g["accepted_fix_ratios"], C["blue"]),
            ("Accepted · the first bundle", g["accepted_first_bundle_ratios"], SEQ[5])]
    for y, (name, xs, col) in enumerate(rows):
        ax.scatter(xs, [y + rnd.uniform(-0.22, 0.22) for _ in xs], s=26, color=col, edgecolor=SURFACE, linewidth=0.8, alpha=0.9, zorder=3)
    ax.axvline(1, color=INK, linewidth=1.4, zorder=2)
    ax.text(1.08, 2.62, "the threshold", fontsize=8.5, color=INK, va="center", ha="left")
    ax.set_xscale("symlog", linthresh=1, linscale=0.6)
    ax.set_xlim(-30, 150)
    ax.set_xticks([-10, -1, 0, 1, 2, 5, 10, 30, 100])
    ax.set_xticklabels(["−10", "−1", "0", "1", "2", "5", "10", "30", "100"])
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{name}\n{len(xs)}" for name, xs, _ in rows], fontsize=9)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_ylim(-0.6, 2.85)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Measured gain on the target, as a multiple of its threshold")
    ax.set_title(f"Every decision after a full run: {g['accepted']} accepted, {g['rejected_after_a_run']} rejected", fontsize=10.5)
    z = nl["z_values"]
    w = 4 / 9                                  # bins centred on zero, with the gate's line at 2 on an edge
    edges = [(i - 8.5) * w for i in range(18)]
    counts = [sum(1 for v in z if lo <= v < lo + w) for lo in edges[:-1]]
    bx.bar([lo + w / 2 for lo in edges[:-1]], counts, width=w * 0.92, color=[C["orange"] if lo >= 1.99 else GREY for lo in edges[:-1]], zorder=3)
    xs = [-3.8 + 0.05 * i for i in range(153)]
    bx.plot(xs, [len(z) * w * math.exp(-x * x / 2) / math.sqrt(2 * math.pi) for x in xs], color=INK, linewidth=1.3, zorder=4)
    bx.axvline(2, color=INK, linewidth=1.0, linestyle=(0, (4, 3)), zorder=2)
    top = max(counts)
    bx.text(2.08, top * 0.97, "2 standard errors:\nthe gate's line", fontsize=8.5, color=INK, va="top", ha="left")
    bx.text(-3.7, top * 0.97, "curve: what an exact\nnoise estimate gives", fontsize=8.5, color=INK2, va="top", ha="left")
    bx.set_xlim(-3.9, 4.1)
    bx.set_ylim(0, top * 1.08)
    bx.grid(axis="x", visible=False)
    bx.set_xlabel("Gain divided by its standard error, when nothing changed")
    bx.set_ylabel("Comparisons", fontsize=9)
    bx.set_title(f"Nothing changed: {nl['accepted']} of {nl['single_field_comparisons']} accepted", fontsize=10.5)
    fig.suptitle("The gate, audited from the records: how far above its line it accepts, and how often it accepts noise",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.97), w_pad=3)
    fig.savefig(OUT / "gate_audit.png", bbox_inches="tight")
    plt.close(fig)
    return True


def evidence_bar(plt):
    """How often the label is wrong behind a cause, by how many cases show the cause. Notes read against the sealed truth."""
    f = _facts()
    if not f:
        return False
    nt = f["notes"]
    keys = ["1", "2", "3 or more"]
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    w = 0.36
    for i, (key, name, col) in enumerate((("all", "Every cause the trainer named", GREY), ("judged_real", "Causes it wanted to fix", C["blue"]))):
        for x, k in enumerate(keys):
            b = nt[key][k]
            xx = x + (i - 0.5) * (w + 0.03)
            ax.bar(xx, b["share_wrong"], width=w, color=col, zorder=3, label=name if x == 0 else None)
            ax.text(xx, b["share_wrong"] + 0.015, f"{b['share_wrong']:.0%}\n{b['wrong_label']} of {b['cells']}", ha="center", va="bottom",
                    fontsize=8.5, color=INK)
    ax.axvline(1.5, color=INK, linewidth=1.0, linestyle=(0, (4, 3)), zorder=2)
    ax.text(1.53, 0.93, "the evidence bar: three cases\n(two after a direction from the senior)", fontsize=8.5, color=INK, va="top", ha="left")
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels(["one case", "two cases", "three or more"])
    ax.set_xlabel(f"Cases that show the cause, in one field of one run · notes of {len(nt['runs'])} runs")
    ax.set_ylabel("Cells whose label is wrong in the sealed truth")
    ax.set_ylim(0, 1.0)
    _pct(ax)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", ncol=2, fontsize=9, bbox_to_anchor=(0.5, -0.16))
    ax.set_title("Why a rule needs several cases: how often the label behind a cause is wrong")
    fig.tight_layout()
    fig.savefig(OUT / "evidence_bar.png", bbox_inches="tight")
    plt.close(fig)
    return True


def own_accord(plt):
    """What the trainer did with its optional tools, and what code did for it."""
    f = _facts()
    if not f:
        return False
    tu = f["tools"]
    t = tu["tools"]
    rows = [("Asked the senior before giving its answer", tu["asked_before_answering"], True),
            ("Asked the senior after code sent its answer back", tu["asked_after_sent_back"], False),
            ("Small tests of draft edits, run by code", tu["small_tests_by_code"], False),
            ("Small tests of draft edits, run by the trainer", t["try"], True),
            ("Consultations opened by code after repeated failures", tu["consultations"].get("code", 0), False),
            ("Opened a lesson in the knowledge base", t["kb_open"], True),
            ("Searched the knowledge base", t["kb_search"], True),
            ("Traced a record in the journey graph", t["trace"], True),
            ("Read the playbook or queried the graph", t["playbook"] + t["graph"], True),
            ("Asked for the errors counted by pattern", t["patterns"], True),
            ("Loaded a thinking skill", t["use_skill"], True)]
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    ys = list(range(len(rows)))[::-1]
    for y, (name, n, own) in zip(ys, rows):
        ax.barh(y, n, height=0.62, color=C["blue"] if own else GREY, zorder=3)
        ax.text(n + 0.8, y, str(n), va="center", ha="left", fontsize=9.5, color=INK, fontweight="bold")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xlim(0, max(r[1] for r in rows) * 1.1)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(f"Times, over {tu['steps']} steps of {len(tu['runs'])} runs in which the trainer chooses its moves")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=C["blue"], label="The trainer's own choice"), Patch(color=GREY, label="Code made it happen")],
              loc="lower right", fontsize=9)
    ax.set_title("What the trainer did of its own accord, and what code did for it")
    fig.tight_layout()
    fig.savefig(OUT / "own_accord.png", bbox_inches="tight")
    plt.close(fig)
    return True


def fixes_replayed(plt):
    """What the stored records say about three of the fixes made after the audit. No model was run for it."""
    f = _facts()
    if not f or "fixes" not in f:
        return False
    wb, dm, st = f["gate_null"]["whole_bundle"], f["gate_null"]["damage"], f["fixes"]["plateau"]["steps"]
    n = wb["comparisons"]
    after = dm["a_field_lost_more_than_allowed"] - (dm["measured_again_on_four_repeats"] - dm["still_lost_on_four_repeats"])
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.9), gridspec_kw={"width_ratios": [1, 1, 1.25]})

    def pair(ax, values, labels, title, top):
        for x, v in enumerate(values):
            ax.bar(x, v, width=0.5, color=GREY if x == 0 else C["blue"], zorder=3)
            ax.text(x, v + top * 0.02, f"{v} of {n}", ha="center", va="bottom", fontsize=10, color=INK, fontweight="bold")
        ax.set_xticks(range(len(values)))
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_ylim(0, top)
        ax.set_xlim(-0.6, len(values) - 0.4)
        ax.grid(axis="x", visible=False)
        ax.set_title(title, fontsize=10.5)

    top = max(wb["accepted"], dm["a_field_lost_more_than_allowed"]) * 1.35
    pair(axes[0], [wb["accepted"], wb["accepted_by_case"]], ["noise by cell\n(as run)", "noise by case\n(now)"],
         "Accepted with nothing changed,\nevery field as the target", top)
    axes[0].set_ylabel("Comparisons of an empty bundle with itself")
    pair(axes[1], [dm["a_field_lost_more_than_allowed"], after], ["two repeats\n(as run)", "four repeats for\na near loss (now)"],
         "A field lost more than allowed,\nwith nothing changed", top)
    ax = axes[2]
    groups = [("two or more", "edit, two or more", "no edit, two or more"), ("fewer than two", "edit, fewer than two", "no edit, fewer than two")]
    for x, (_, ke, kn) in enumerate(groups):
        for dx, key, col in ((-0.2, ke, C["blue"]), (0.2, kn, GREY)):
            v = st.get(key, 0)
            ax.bar(x + dx, v, width=0.36, color=col, zorder=3)
            ax.text(x + dx, v + 1.5, str(v), ha="center", va="bottom", fontsize=10, color=INK, fontweight="bold")
    ax.set_xticks(range(2))
    ax.set_xticklabels([g[0] for g in groups], fontsize=9)
    ax.set_xlabel("Cells a fix could turn right, by the step's open notes")
    ax.set_ylabel("Fix steps")
    ax.set_ylim(0, max(st.values()) * 1.18)
    ax.grid(axis="x", visible=False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=C["blue"], label="The step made an edit"), Patch(color=GREY, label="It made none")], loc="upper right", fontsize=9)
    n_end = f["fixes"]["plateau"]["ended_by_code_now"]
    ax.annotate(f"code now ends\n{n_end} of these\nafter the notes", xy=(1.2, st.get("no edit, fewer than two", 0) + 7),
                xytext=(1.2, max(st.values()) * 0.62), ha="center", va="bottom", fontsize=9, color=INK2,
                arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.8})
    ax.set_title("Fix steps, by what their notes\ncould carry", fontsize=10.5)
    fig.suptitle("Three of the fixes, replayed on the stored records", fontsize=12, y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "fixes_replayed.png", bbox_inches="tight")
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
    made = 4 + sum(bool(f(plt)) for f in (noise_passes, asking, journey, generalise, anatomy, codebase, transfer, transfer_tests, weaker_trainer,
                                              gate_audit, evidence_bar, own_accord, fixes_replayed))
    print(f"wrote {made} graphs for {len(rows)} runs to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
