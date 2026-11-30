"""The problem kept apart for the pre-registered test: maintenance work orders."""
import json

from amls import datagen, datagen_workorders as wo, loop, verify
from amls.scoring import is_correct
from amls.trainer import skill


def _truth(root):
    return {r["case_id"]: r for r in (json.loads(x) for x in (root / "sealed" / "truth.jsonl").read_text().splitlines())}


def test_each_seed_is_its_own_instance_of_the_problem(tmp_path):
    a = datagen.generate("workorders", tmp_path / "a", seed=1)
    datagen.generate("workorders", tmp_path / "b", seed=2)
    datagen.generate("workorders", tmp_path / "a2", seed=1)
    assert a["fields"] == 18 and a["splits"] == {"train": 60, "val": 30, "test": 30}
    ta, tb, ta2 = _truth(tmp_path / "a"), _truth(tmp_path / "b"), _truth(tmp_path / "a2")
    assert ta == ta2                                                              # the same seed gives the same data
    codes = lambda t: {(r["party"], r["cells"]["site_code"]["truth"]) for r in t.values()}
    assert not codes(ta) & codes(tb)                                              # another seed: other sites or other codes
    assert (tmp_path / "a" / "cases" / "c0001" / "doc1.txt").read_text() != (tmp_path / "b" / "cases" / "c0001" / "doc1.txt").read_text()


def test_the_truth_is_consistent_and_a_share_of_the_labels_is_wrong(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=3)
    truth = _truth(tmp_path / "p")
    cells = [c for r in truth.values() for c in r["cells"].values()]
    wrong = [c for c in cells if c["label"] != c["truth"]]
    assert 0.03 < len(wrong) / len(cells) < 0.10 and all(c["planted"] == "corrupt" for c in wrong)
    assert {c["planted"] for c in cells} >= {"none", "corrupt", "unseen_key"}
    # Each mapped code follows its key within the instance: one code per site, per technician, per fault class.
    for key, code in (("site_name", "site_code"), ("technician_name", "technician_id"), ("fault_class", "fault_code")):
        seen = {}
        for r in truth.values():
            seen.setdefault(r["cells"][key]["truth"], set()).add(r["cells"][code]["truth"])
        assert all(len(v) == 1 for v in seen.values()) and len(seen) >= 6
    # The total is hours times the contractor's rate plus parts, to the cent, and decimal hours have two places.
    for r in truth.values():
        c = r["cells"]
        assert len(c["labour_hours"]["truth"].split(".")[1]) == 2 and float(c["total_cost"]["truth"]) >= float(c["parts_cost"]["truth"])
    # Sites that appear only in validation and test cannot have their code learned.
    train_sites = {r["party"] for r in truth.values() if r["split"] == "train"}
    assert all(r["party"] not in train_sites for r in truth.values() if r["cells"]["site_code"]["planted"] == "unseen_key")


def test_the_documents_print_what_the_conventions_need(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=4)
    truth = _truth(tmp_path / "p")
    styles = set()
    for cid, r in truth.items():
        docs = "\n".join(p.read_text() for p in sorted((tmp_path / "p" / "cases" / cid).iterdir()))
        c = r["cells"]
        assert c["work_order_number"]["truth"] in docs and c["site_name"]["truth"] in docs
        assert c["site_code"]["truth"] not in docs and c["technician_id"]["truth"] not in docs and c["fault_code"]["truth"] not in docs
        if "report missing" not in c["labour_hours"]["scenario"]:
            assert "Time on site:" in docs and "Rate:" in docs
            styles |= {s for s in c["labour_hours"]["scenario"] if s.startswith("hours as")}
    assert styles == {"hours as h_min", "hours as colon", "hours as decimal"}
    assert wo.show_hours(2.5, "h_min") == "2 h 30 min" and wo.show_hours(2.5, "colon") == "2:30" and wo.show_hours(2.5, "decimal") == "2.5 h"


def test_the_agents_instructions_describe_none_of_its_conventions():
    pages = " ".join(skill(n) for n in ("trainer_role", "trainer_consult", "trainer_graph", "trainer_planner", "senior_role",
                                        "senior_consult_role", "critical_thinking", "scientific_method")).lower()
    import re
    for word in ("work order", "technician", "downtime", "warranty", "asset tag", "leading zero", "fault", "follow-up", "labour"):
        assert not re.search(rf"\b{word}", pages), word                           # "default" is not "fault"


def test_the_loop_runs_on_it_and_passes_every_check(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=5, n_train=24, n_val=12, n_test=12)
    ctx = loop.init(str(tmp_path / "p"), str(tmp_path / "ws"), backend="sim", flow="full")
    loop.round0(ctx)
    loop.run_round(ctx)
    loop.final_test(ctx)
    assert all(ok for _, ok, _ in verify.run(ctx))
    t = ctx.ws.read("tests")[-1]
    assert t["test_raw"] > t["test_raw_v000"] and is_correct("yes", "YES")


def test_what_is_carried_to_another_problem_names_no_case_of_the_one_it_came_from(full, tmp_path):
    """Found by the pilot of the registered test: text carried over from the earlier run named four of its cases, and
    one of those identifiers names a validation case in the new problem."""
    import re

    from amls import graph
    from amls.util import without_case_ids
    assert without_case_ids("Opened c0042 and C0060, not c9999 or abc0042.", {"c0042", "c0060"}) == \
        "Opened a case of that problem and a case of that problem, not c9999 or abc0042."
    src = full
    some = src.ds.splits["train"][0]
    kept = (src.ws.root / "log" / "journey.jsonl").read_text()
    j = src.ws.read("journey")[0]
    src.ws.append("journey", {**j, "rivals": [{"for": j["causes"][0]["name"] if j.get("causes") else "x", "text": f"Seen in {some}.",
                                              "ruled_out": f"Opened {some}: not so."}]})
    item = next(iter(src.kb.items()))
    saved = dict(item)
    src.kb.save({**item, "scope": "universal", "status": "candidate", "general": f"Check a case like {some} first.", "applies_when": f"as in {some}"})
    try:
        datagen.generate("workorders", tmp_path / "p", seed=6, n_train=24, n_val=12, n_test=12)
        ctx = loop.init(str(tmp_path / "p"), str(tmp_path / "ws"), backend="sim", flow="full", kb_from=str(src.ws.root))
        carried = (ctx.ws.root / "kb" / graph.PRIOR).read_text() + " ".join(p.read_text() for p in (ctx.ws.root / "kb" / "items").glob("K-*.md"))
        assert "a case of that problem" in carried and not re.search(r"\bc\d{4}\b", carried)
    finally:
        (src.ws.root / "log" / "journey.jsonl").write_text(kept)
        src.kb.save(saved)
