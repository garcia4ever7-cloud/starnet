#!/usr/bin/env python3
"""python3 -I scripts/test_business_operator.py — offline tests for the autonomous-business-operator engine (2026-12-22).
No agents, no network: gates with crafted inputs, and the state machine with simulated stages (fail → back to the owning
stage → pass; repeated failure → needs_person; resume keeps finished stages; decision never sends anything)."""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import business_operator as B  # noqa: E402
B.PREFLIGHT = False   # offline: no station needed

fails = []
def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c: fails.append(m)

prof = B.load_profile("litedesignz")
tmpl = prof["templates"]["printable-signs"]
with tempfile.TemporaryDirectory() as t:
    # fake inventory for the research gate
    inv = {"listings": [{"listing_id": 1, "state": "active", "title": "Graduation Party Sign Bundle", "occasion": "graduation",
                         "type": "printable-signs"}]}
    old_w = B.W; B.W = t
    os.makedirs(os.path.join(t, "agent/etsy-shop")); json.dump(inv, open(os.path.join(t, prof["inventory"]["file"]), "w"))
    st = {"profile": prof, "id": "t", "business": "litedesignz"}
    f = B.gate_research(st, {"candidates": [{"occasion": "graduation", "product_type": "printable-signs", "evidence": "x"},
                                            {"occasion": "retirement", "product_type": "printable-signs", "evidence": "y"}]})
    ok(any("ALREADY sells" in x for x in f), "research gate refuses a product the shop already sells")
    f = B.gate_research(st, {"candidates": [{"occasion": "retirement", "product_type": "mugs", "evidence": "y"},
                                            {"occasion": "baptism", "product_type": "printable-signs", "evidence": ""}]})
    ok(any("no template" in x for x in f) and any("no evidence" in x for x in f), "research gate: unknown template and missing evidence")
    # a product waiting for the owner in another cycle is refused too
    oc = os.path.join(t, "agent/business/litedesignz/cycles/20261221-000000"); os.makedirs(os.path.join(oc, "out"))
    json.dump({"status": "awaiting_owner_approval"}, open(os.path.join(oc, "state.json"), "w"))
    json.dump({"pick": {"occasion": "bridal shower", "product_type": "printable-signs"}}, open(os.path.join(oc, "out", "strategy.json"), "w"))
    f = B.gate_research(st, {"candidates": [{"occasion": "bridal shower", "product_type": "printable-signs", "evidence": "x"},
                                            {"occasion": "baptism", "product_type": "printable-signs", "evidence": "y"}]})
    ok(any("already being made in cycle 20261221-000000" in x for x in f) and not any("baptism" in x for x in f),
       "research gate refuses a product another cycle is already making (waiting for the owner)")
    research = {"candidates": [{"occasion": "retirement", "product_type": "printable-signs"}]}
    ok(any("outside the template band" in x for x in B.gate_strategy(st, {"pick": {"occasion": "retirement", "product_type": "printable-signs",
        "recommended_price": 29, "reasons": ["r"]}}, research)), "strategy gate refuses a price outside the band")
    ok(any("not one of SCOUT" in x for x in B.gate_strategy(st, {"pick": {"occasion": "wedding", "product_type": "printable-signs",
        "recommended_price": 9, "reasons": ["r"]}}, research)), "strategy gate refuses a pick SCOUT never proposed")
    ok(B.gate_strategy(st, {"pick": {"occasion": "retirement", "product_type": "printable-signs", "recommended_price": 9.99,
        "reasons": ["r"]}}, research) == [], "strategy gate passes a valid pick")
    spec = {"product_name": "Retirement Party Sign Bundle", "signs": [{"id": "a", "script": "Welcome", "line": "TO THE RETIREMENT PARTY"}] * 1 +
            [{"id": "b%d" % i, "script": "Cheers", "line": "THANK YUO FOR COMING"} for i in range(4)] +
            [{"id": "c", "script": "A very long script headline", "line": "OK"}]}
    f = B.gate_concept(st, spec, tmpl)
    ok(any("yuo" in x.lower() for x in f), "concept gate catches a misspelling")
    ok(any("script is" in x for x in f), "concept gate catches an over-long script headline")
    B.W = old_w

    # --- state machine with simulated stages ---
    calls = []
    def make(name, plan):
        def run(state):
            n = calls.count(name); calls.append(name)
            res = plan[min(n, len(plan) - 1)]
            return (res, name + " ok") if isinstance(res, list) else ([], name)
        return run
    def fresh(cid):
        d = os.path.join(t, cid)
        for s in ("out", "gates", "runs", "prompts"): os.makedirs(os.path.join(d, s), exist_ok=True)
        return {"id": cid, "business": "litedesignz", "status": "running", "stages": {}, "profile": prof, "dir": d}
    saved = dict(B.RUNNERS); saved_wk = B.write_knowledge
    B.write_knowledge = lambda p: (open(os.path.join(t, "k.md"), "w").write("k"), os.path.join(t, "k.md"))[1]
    try:
        for s in B.STAGES: B.RUNNERS[s] = make(s, [[]])
        B.RUNNERS["qc"] = make("qc", [["QC_EDITOR: sign a — typo"], []])          # fails once, then passes
        state = B.drive(fresh("c1"))
        ok(state["status"] == "complete", "cycle completes after one QC failure")
        ok(calls.count("concept") == 2 and calls.count("qc") == 2, "the QC failure went back to concept (owner) and re-ran create..qc")
        ok(state["stages"]["concept"]["attempts"] == 2, "attempts are counted on the owning stage")
        calls.clear()
        for s in B.STAGES: B.RUNNERS[s] = make(s, [[]])
        B.RUNNERS["listing"] = make("listing", [["bad tag"]])                    # always fails
        state = B.drive(fresh("c2"), max_retries=2)
        ok(state["status"] == "needs_person" and calls.count("listing") == 3, "repeated failure stops at needs_person after the retry limit")
        ok(os.path.exists(os.path.join(state["dir"], "STATUS.md")) and len(os.listdir(os.path.join(state["dir"], "gates"))) >= 3,
           "STATUS.md and one gate file per attempt are written")
        # resume: finished stages are not re-run
        calls.clear(); B.RUNNERS["listing"] = make("listing", [[]]); state["status"] = "running"
        state = B.drive(state)
        ok(state["status"] == "complete" and "research" not in calls and calls[0] == "listing", "resume continues at the first unfinished stage")
    finally:
        B.RUNNERS.clear(); B.RUNNERS.update(saved); B.write_knowledge = saved_wk

    # decision stage never sends anything and always stops for the owner
    d = fresh("c3"); os.makedirs(os.path.join(d["dir"], "out"), exist_ok=True)
    json.dump({"pick": {"occasion": "retirement", "product_type": "printable-signs", "recommended_price": 9.99}}, open(os.path.join(d["dir"], "out", "strategy.json"), "w"))
    p2 = json.loads(json.dumps(prof)); p2["publish_policy"]["mode"] = "auto_within_policy"; p2["publish_policy"]["owner_authorized_on"] = "2026-12-22"
    d["profile"] = p2
    f, summ = B.st_decision(d)
    ok(d["status"] == "awaiting_owner_approval" and "NOTHING sent" in summ, "decision stops for the owner even when a policy would allow auto")
    ok(os.path.exists(os.path.join(d["dir"], "APPROVAL-PACKET.json")), "approval packet written")

sp_ok, _ = B.spelling(["we're so glad you're here", "don't miss it", "florals and parties"], set())
sp_bad, _ = B.spelling(["yuo're wrongg"], set())
ok(sp_ok == [] and len(sp_bad) == 2, "spelling: contractions and plurals pass, typos inside them are still caught")

_lg = B.log; B.log = lambda st, m: None
_st = {"inputs_given": {"qc": ["01-welcome.jpg", "spec.json"]}}
_kept = B.drop_disproved(_st, "qc", ["LAYOUT (renderer, needs a person): pages — the sign images are absent from the input folder",
                                    "QC_EDITOR: sign 2 — typo 'celebarte'"])
B.log = _lg
ok(_kept == ["QC_EDITOR: sign 2 — typo 'celebarte'"] and len(_st["disproved_claims"]) == 1,
   "a reviewer's 'files missing' claim is checked against its inputs and dropped when false; real findings stay")

# ---- QC severity + convergence (12-22: a reviewer always finds one more nit; minor points and late listing-image polish
#      go to the owner's report, the print files must still pass) ----
_saved_ra = B.run_agent
def _fake_qc(blockers):
    def ra(state, stage, agent, prompt, inputs, out_name):
        return {"verdict": "FAIL", "blockers": blockers, "notes": []}, ""
    return ra
with tempfile.TemporaryDirectory() as t5:
    pdir = os.path.join(t5, "prod"); os.makedirs(os.path.join(pdir, "proof")); os.makedirs(os.path.join(t5, "out"))
    json.dump({"pdfs": [], "listing": [{"path": "x", "alt_text": "a"}] * 5, "guide": {"path": "g"}, "spec": os.path.join(t5, "out", "spec.json")},
              open(os.path.join(pdir, "product.json"), "w"))
    json.dump({"signs": [{"id": "a", "script": "Welcome", "line": "HELLO"}]}, open(os.path.join(t5, "out", "spec.json"), "w"))
    _saved_gr = B.gate_render; B.gate_render = lambda st, rep: []
    _saved_cs = B.contact_sheet; B.contact_sheet = lambda st: (os.path.join(t5, "s.jpg"), [])
    _lg2 = B.log; B.log = lambda st, m: None
    try:
        stq = {"profile": prof, "product_dir": pdir, "dir": t5, "stages": {"qc": {"attempts": 1}}}
        B.run_agent = _fake_qc([{"where": "03-detail.jpg", "kind": "wording", "severity": "minor", "problem": "word used twice", "fix": "x"}])
        fq, _ = B.st_qc(stq)
        ok(fq == [] and any("QC (minor)" in n for n in stq["design_notes"]), "a minor QC point never blocks; it goes to the owner's report")
        stq["stages"]["qc"]["attempts"] = 4
        B.run_agent = _fake_qc([{"where": "01-cover.jpg", "kind": "layout", "severity": "critical", "problem": "pill colour", "fix": "x"},
                                {"where": "05-photo.jpg sign page", "kind": "layout", "severity": "critical", "problem": "text clipped", "fix": "x"}])
        fq, _ = B.st_qc(stq)
        ok(len(fq) == 1 and "05-photo" in fq[0] and any("deferred to owner" in n for n in stq["design_notes"]),
           "after 3 QC rounds, listing-image polish is deferred to the owner but a sign-page error still blocks")
    finally:
        B.run_agent = _saved_ra; B.gate_render = _saved_gr; B.contact_sheet = _saved_cs; B.log = _lg2

with tempfile.TemporaryDirectory() as t6:
    _ow = B.W; B.W = t6
    os.makedirs(os.path.join(t6, "agent/etsy-shop"))
    json.dump({"listings": [{"listing_id": 1, "state": "active", "occasion": "quinceanera", "type": "slideshow-backgrounds",
                             "title": "Quinceañera Slideshow Backgrounds, 59 Floral"},
                            {"listing_id": 2, "state": "inactive", "occasion": "wedding", "type": "slideshow-backgrounds", "title": "Wedding Slideshow"}]},
              open(os.path.join(t6, prof["inventory"]["file"]), "w"))
    ok(B.matching_line(prof, {"occasion": "quinceanera", "product_type": "printable-signs"}) == "Matches the LiteDesignz Quinceañera slideshow backgrounds"
       and B.matching_line(prof, {"occasion": "wedding", "product_type": "printable-signs"}) == ""
       and B.matching_line(prof, {"occasion": "retirement", "product_type": "printable-signs"}) == "",
       "cross-sell line only when an ACTIVE matching listing exists")
    B.W = _ow

# ---- QC routing by kind (12-22: every QC blocker used to go back to STORYWRITER, rewording the product needlessly) ----
with tempfile.TemporaryDirectory() as t3:
    seen = []
    saved3 = dict(B.RUNNERS); saved_wk3 = B.write_knowledge
    B.write_knowledge = lambda p: (open(os.path.join(t3, "k.md"), "w").write("k"), os.path.join(t3, "k.md"))[1]
    def mk(name, plan):
        def run(state):
            n = seen.count(name); seen.append(name); seen.append(name + ":fb=" + str(bool(state.get("feedback"))))
            r = plan[min(n, len(plan) - 1)]
            return (r, name) if r else ([], name)
        return run
    try:
        for s_ in B.STAGES: B.RUNNERS[s_] = mk(s_, [[]])
        B.RUNNERS["qc"] = mk("qc", [["LISTING: alt text 2 — says 8 signs (fix: say 7)"], []])
        d3 = os.path.join(t3, "a"); [os.makedirs(os.path.join(d3, x), exist_ok=True) for x in ("out", "gates", "runs", "prompts")]
        st3 = B.drive({"id": "a", "business": "litedesignz", "status": "running", "stages": {}, "profile": prof, "dir": d3})
        ok(st3["status"] == "complete" and seen.count("concept") == 1 and "listing:fb=True" in seen,
           "QC listing-only problems go forward to COPYWRITER with the findings; the product is not reworded")
        seen.clear()
        for s_ in B.STAGES: B.RUNNERS[s_] = mk(s_, [[]])
        B.RUNNERS["qc"] = mk("qc", [["LAYOUT (renderer, needs a person): cover — overlap (fix: x)"]])
        d4 = os.path.join(t3, "b"); [os.makedirs(os.path.join(d4, x), exist_ok=True) for x in ("out", "gates", "runs", "prompts")]
        st4 = B.drive({"id": "b", "business": "litedesignz", "status": "running", "stages": {}, "profile": prof, "dir": d4})
        ok(st4["status"] == "needs_person" and seen.count("concept") == 1, "QC layout problems stop for a person instead of rewording")
    finally:
        B.RUNNERS.clear(); B.RUNNERS.update(saved3); B.write_knowledge = saved_wk3

# ---- 2026-12-22 hardening: lock, preflight, interrupted stages, learning from views, digest ----
import time as _t, subprocess as _sp
with tempfile.TemporaryDirectory() as t2:
    old_w = B.W; B.W = t2
    try:
        p1, other = B.acquire_lock("litedesignz")
        ok(p1 and other is None, "lock acquired by the first cycle")
        child = _sp.Popen(["sleep", "30"])
        open(p1, "w").write("%d x\n" % child.pid)                       # a live process holds the lock
        p2, other2 = B.acquire_lock("litedesignz")
        ok(p2 is None and other2 == child.pid, "a second cycle is refused while the first is alive")
        child.kill(); child.wait()
        p3, other3 = B.acquire_lock("litedesignz")
        ok(p3 and other3 is None, "a stale lock (dead process) is taken over")
        B.release_lock(p3); ok(not os.path.exists(p3), "lock released")
        # preflight blocked: no stage runs, status blocked
        calls2 = []
        saved2 = dict(B.RUNNERS); saved_wk2 = B.write_knowledge; saved_pf = B.preflight
        B.write_knowledge = lambda p: (open(os.path.join(t2, "k.md"), "w").write("k"), os.path.join(t2, "k.md"))[1]
        for s_ in B.STAGES: B.RUNNERS[s_] = (lambda n: (lambda st: (calls2.append(n), ([], n))[1]))(s_)
        B.PREFLIGHT = True; B.preflight = lambda: ["StarNet station not reachable"]
        d = os.path.join(t2, "cyc"); [os.makedirs(os.path.join(d, x), exist_ok=True) for x in ("out", "gates", "runs", "prompts")]
        stt = {"id": "x", "business": "litedesignz", "status": "running", "stages": {}, "profile": prof, "dir": d}
        stt = B.drive(stt)
        ok(stt["status"] == "blocked" and not calls2, "station down: cycle stops as blocked and runs no stage (no retries burned)")
        B.preflight = lambda: []
        stt["status"] = "running"; stt["stages"] = {"inventory": {"status": "done", "attempts": 1}, "research": {"status": "running", "attempts": 1}}
        stt = B.drive(stt)
        ok(stt["status"] == "complete" and calls2[0] == "research" and stt["stages"]["research"].get("interrupted") == 1,
           "a stage left running by a killed process is detected and re-run")
        B.PREFLIGHT = False
        B.RUNNERS.clear(); B.RUNNERS.update(saved2); B.write_knowledge = saved_wk2; B.preflight = saved_pf
        # learning from views: attention per product type / occasion
        kd = os.path.join(t2, prof["learning"]["dir"]); os.makedirs(kd, exist_ok=True)
        os.makedirs(os.path.join(t2, "agent/etsy-shop"), exist_ok=True)
        json.dump({"listings": [{"listing_id": 1, "occasion": "memorial", "type": "custom-video"},
                                {"listing_id": 2, "occasion": "graduation", "type": "printable-signs"}]}, open(os.path.join(t2, prof["inventory"]["file"]), "w"))
        now = _t.time()
        json.dump({"read": "t", "sales_note": "n", "listings": [
            {"listing_id": 1, "title": "Custom video", "price": 200, "num_favorers": 0, "views": 90, "created": now - 9 * 86400},
            {"listing_id": 2, "title": "Grad signs", "price": 8.99, "num_favorers": 0, "views": 2, "created": now - 2 * 86400}]},
            open(os.path.join(kd, "performance-20261222.json"), "w"))
        open(os.path.join(kd, "outcomes.jsonl"), "w").write(json.dumps({"cycle": "c9", "event": "published", "listing_id": 2}) + "\n")
        txt = open(B.write_knowledge(prof)).read()
        ok("custom-video / memorial: 10.00 views/day" in txt and "printable-signs / graduation: 1.00 views/day" in txt,
           "knowledge ranks product types by views per day (what buyers find)")
        ok("cycle c9 → listing 2: views 2" in txt, "products the operator made are tracked after the owner publishes them")
        # digest: a 'running' cycle with no live lock holder is reported as interrupted
        cdir = os.path.join(t2, "agent/business/litedesignz/cycles/20261222-000000"); os.makedirs(os.path.join(cdir, "out"))
        json.dump({"status": "running", "stages": {}}, open(os.path.join(cdir, "state.json"), "w"))
        dg = open(B.digest(prof)).read()
        ok("interrupted (resume it" in dg and "Attention by product type" in dg, "digest flags an interrupted cycle and shows shop attention")
    finally:
        B.W = old_w

print("RESULT:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
