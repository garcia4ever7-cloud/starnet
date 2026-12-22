#!/usr/bin/env python3
"""python3 -I scripts/test_etsy_personalization.py — offline tests for etsy_draft.py (2026-12-22): personalization
questions (validation, exact JSON body, dry run, backup, POST, read-back), `update` / `live-update` on ACTIVE listings,
`verify` with personalization, and the replace-assets swap on a listing with 8 images + 1 file.

Nothing here can reach the network or the saved keys: every HTTP and key function of the module is replaced by a guard
that FAILS the test when called, sockets and urlopen are blocked, and Etsy is a stateful fake in memory. Ledger and
backup paths point into a temp folder, and the real workspace ledger/backup folder are checked unchanged at the end."""
import contextlib, io, json, os, re, runpy, shutil, socket, sys, tempfile, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import etsy_draft as ED  # noqa: E402

RESULTS, REAL_CALLS = [], []


def ok(cond, msg):
    RESULTS.append(bool(cond))
    print(("ok   " if cond else "FAIL ") + msg)


# ---------- guards: any real network / key access fails the test loudly ----------
def _blocked(name):
    def f(*a, **k):
        REAL_CALLS.append(name)
        raise RuntimeError("TEST GUARD: real %s() was called - this test must never reach the network or saved keys" % name)
    return f


GUARDED = ("api", "http", "_http_once", "app_key", "access_token", "load_token", "saved_key", "station_token", "save_token")
REAL = {n: getattr(ED, n) for n in GUARDED}
for _n in GUARDED:
    setattr(ED, _n, _blocked(_n))
urllib.request.urlopen = _blocked("urlopen")
socket.socket.connect = _blocked("socket.connect")
socket.socket.connect_ex = _blocked("socket.connect_ex")
socket.create_connection = _blocked("socket.create_connection")
# uploads: a readable stand-in for the multipart body (fields + file names), so the fake can check what was sent
ED.multipart = lambda fields, files: (json.dumps({"fields": {k: str(v) for k, v in fields.items()},
                                                  "files": {k: os.path.basename(p) for k, p in files.items()}}).encode(),
                                      "multipart/form-data; boundary=test")

REAL_WS = os.path.expanduser("~/.local/share/StarNet/workspaces")
REAL_PATHS = (os.path.join(REAL_WS, ".etsy-drafts.jsonl"), os.path.join(REAL_WS, ".etsy-personalization-backups"))


def snap(p):
    try:
        st = os.stat(p)
        return (st.st_size, st.st_mtime_ns, sorted(os.listdir(p)) if os.path.isdir(p) else None)
    except FileNotFoundError:
        return None


REAL_BEFORE = [snap(p) for p in REAL_PATHS]
TMP = tempfile.mkdtemp(prefix="etsy-pers-test-")
ED.WS = os.path.join(TMP, "ws")
ED.KEYS_FILE = os.path.join(TMP, "ws", "connectors", "servicekeys.json")
ED.PENDING = os.path.join(TMP, "ws", "connectors", "etsy-oauth.pending.json")
ED.LEDGER = os.path.join(TMP, "ws", ".etsy-drafts.jsonl")
ED.PERS_BACKUPS = os.path.join(TMP, "ws", ".etsy-personalization-backups")

LID = "4645616402"
SHOP = ED.SHOP_ID
L, S = "/listings/%s" % LID, "/shops/%d/listings/%s" % (SHOP, LID)
INSTR = ("Names and dates for the opening card, plus your event date. We send your private photo upload link after "
         "checkout.")
EXAMPLE = [
    {"question_type": "dropdown", "question_text": "Choose your theme", "required": True,
     "options": ["Memorial", "Wedding", "Quinceañera", "Sweet 16", "Engagement", "Graduation"]},
    {"question_type": "text_input", "question_text": "Names, dates and event date", "required": True,
     "max_allowed_characters": 256, "instructions": INSTR},
    {"question_type": "dropdown", "question_text": "Photo style", "required": False, "options": ["Soft edges", "Framed"]}]
EXPECTED_BODY = {"personalization_questions": [   # key order = what personalization_body() builds
    {"question_type": "dropdown", "question_text": "Choose your theme", "required": True,
     "options": [{"label": x} for x in ("Memorial", "Wedding", "Quinceañera", "Sweet 16", "Engagement", "Graduation")]},
    {"question_type": "text_input", "question_text": "Names, dates and event date", "required": True,
     "instructions": INSTR, "max_allowed_characters": 256},
    {"question_type": "dropdown", "question_text": "Photo style", "required": False,
     "options": [{"label": "Soft edges"}, {"label": "Framed"}]}]}
OLD_QUESTIONS = [{"question_id": 77, "question_type": "text_input", "question_text": "Old question", "required": False,
                  "instructions": "old", "max_allowed_characters": 100, "max_allowed_files": 0, "options": [],
                  "add_on_price": None}]


def run(fn, *a, **k):
    """Call a command; returns (exit code, stdout, stderr) the way the CLI would end."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*a, **k)
        except SystemExit as e:
            code = e.code if e.code is not None else 0
            if isinstance(code, str):
                err.write(code + "\n")
                code = 1
        except Exception as e:   # a crash is reported as a failed check, with its traceback
            import traceback
            err.write(traceback.format_exc())
            code = "crash: %s: %s" % (type(e).__name__, e)
    if isinstance(code, str):
        print("     (crash) " + code + "\n" + err.getvalue()[-1500:])
    return code, out.getvalue(), err.getvalue()


class FakeEtsy:
    """Etsy in memory: one listing with images, files and personalization questions. Enforces Etsy's 20-image and 5-file
    caps, records every call and the lowest/highest counts the listing ever had."""

    def __init__(self, state="active", images=8, files=1, questions=None, desc="Old description, made with help from AI "
                 "image tools.", title="Old title"):
        self.listing = {"listing_id": int(LID), "shop_id": SHOP, "state": state, "title": title, "description": desc,
                        "tags": ["old%02d" % i for i in range(13)], "price": {"amount": 1499, "divisor": 100,
                        "currency_code": "USD"}, "url": "https://www.etsy.com/listing/%s/test" % LID}
        self.images = [{"listing_image_id": 1000 + i, "alt_text": "old photo %d" % i} for i in range(images)]
        self.files = [{"listing_file_id": 2000 + i, "filename": "old%d.pdf" % i} for i in range(files)]
        self.questions = json.loads(json.dumps(OLD_QUESTIONS if questions is None else questions))
        self.calls, self.fail, self.readback, self.violations, self.next = [], {}, None, [], 5000
        self.posted = False   # `readback` (a test's edit of what Etsy answers) applies only to questions set by a POST
        self.min_files = self.max_files = len(self.files)
        self.min_images = self.max_images = len(self.images)

    def nid(self):
        self.next += 1
        return self.next

    def mpaths(self):
        return [(m, p) for m, p, _, _ in self.calls]

    def api(self, method, path, data=None, headers=None):
        ct = (headers or {}).get("Content-Type")
        self.calls.append((method, path, ct, data))
        if (method, path) in self.fail:
            return self.fail[(method, path)]
        if method == "GET" and path == L:
            return 200, json.loads(json.dumps(self.listing))
        if method == "GET" and path == L + "?includes=Images":
            return 200, dict(json.loads(json.dumps(self.listing)), images=[dict(i) for i in self.images])
        if method == "GET" and path == S + "/files":
            return 200, {"count": len(self.files), "results": [dict(f) for f in self.files]}
        if method == "GET" and path.startswith("/shops/%d/listings?state=" % SHOP):
            return 200, {"count": 0, "results": []}
        if method == "GET" and path == L + "/personalization":
            qs = json.loads(json.dumps(self.questions))
            return 200, {"personalization_questions": self.readback(qs) if self.readback and self.posted else qs}
        if method == "POST" and path == S + "/personalization":
            if ct != "application/json":
                self.violations.append("personalization POST sent as %r" % ct)
                return 400, {"error": "Content-Type must be application/json"}
            body = json.loads(data.decode("utf-8"))
            stored = []
            for q in body["personalization_questions"]:
                s = dict(q, question_id=self.nid())
                s["options"] = [dict(o, option_id=self.nid()) for o in q.get("options", [])]
                s.setdefault("instructions", None)
                stored.append(s)
            self.questions, self.posted = stored, True
            return 201, {"personalization_questions": stored}
        if method == "PATCH" and path == S:
            if ct != "application/x-www-form-urlencoded":
                self.violations.append("PATCH sent as %r" % ct)
            form = dict(urllib.parse.parse_qsl(data.decode("utf-8")))
            if set(form) - {"title", "description", "tags"}:
                self.violations.append("PATCH sent %s" % sorted(set(form) - {"title", "description", "tags"}))
            self.listing.update(title=form["title"], description=form["description"], tags=form["tags"].split(","))
            return 200, json.loads(json.dumps(self.listing))
        if method == "POST" and path == S + "/images":
            if len(self.images) >= 20:
                self.violations.append("image upload past Etsy's 20-image cap")
                return 400, {"error": "listing already has 20 images"}
            f = json.loads(data)["fields"]
            iid = self.nid()
            self.images.append({"listing_image_id": iid, "alt_text": f.get("alt_text", "")})
            self.max_images = max(self.max_images, len(self.images))
            return 201, {"listing_image_id": iid}
        if method == "POST" and path == S + "/files":
            if len(self.files) >= 5:
                self.violations.append("file upload past Etsy's 5-file cap")
                return 400, {"error": "listing already has 5 files"}
            f = json.loads(data)["fields"]
            fid = self.nid()
            self.files.append({"listing_file_id": fid, "filename": f["name"]})
            self.max_files = max(self.max_files, len(self.files))
            return 201, {"listing_file_id": fid}
        if method == "DELETE" and path.startswith(S + "/images/"):
            iid = int(path.rsplit("/", 1)[1])
            self.images = [i for i in self.images if i["listing_image_id"] != iid]
            self.min_images = min(self.min_images, len(self.images))
            return 204, {}
        if method == "DELETE" and path.startswith(S + "/files/"):
            fid = int(path.rsplit("/", 1)[1])
            self.files = [f for f in self.files if f["listing_file_id"] != fid]
            self.min_files = min(self.min_files, len(self.files))
            return 204, {}
        self.violations.append("unexpected call %s %s" % (method, path))
        return 500, {"error": "unexpected call in test"}


@contextlib.contextmanager
def etsy(fake):
    """Route the module's api() to the fake for one block, then put the guard back."""
    ED.api = fake.api
    try:
        yield fake
    finally:
        ED.api = _blocked("api")


_n_spec = [0]


def make_spec(n_images=10, n_files=1, personalization=EXAMPLE, **over):
    _n_spec[0] += 1
    d = os.path.join(TMP, "spec%d" % _n_spec[0])
    os.makedirs(d)
    imgs, files = [], []
    for k in range(n_images):
        p = os.path.join(d, "photo%02d.jpg" % (k + 1))
        open(p, "wb").write(b"\xff\xd8\xff test image")
        imgs.append({"path": p, "alt_text": "Listing photo %d" % (k + 1)})
    for k in range(n_files):
        p = os.path.join(d, "pack%d.pdf" % k)
        open(p, "wb").write(b"%PDF-1.4 test")
        files.append(p)
    spec = {"title": "Graduation Party Sign Bundle, Garden Florals",
            "description": "New description. Made with help from AI image tools, chosen and checked by LiteDesignz.",
            "price": "14.99", "tags": ["tag%02d" % i for i in range(13)], "images": imgs, "files": files}
    if personalization is not None:
        spec["personalization"] = personalization
    spec.update(over)
    path = os.path.join(d, "spec.json")
    json.dump(spec, open(path, "w"), ensure_ascii=False)
    return path


def has(probs, frag):
    return any(frag in p for p in probs)


def stored_like_etsy(body):
    """What the fake stores after a POST of `body` (ids added), for listings that already match a spec."""
    f = FakeEtsy()
    f.api("POST", S + "/personalization", ED.json_text(body).encode("utf-8"), {"Content-Type": "application/json"})
    return f.questions


try:
    # ================= 1. validation limits =================
    P = ED.check_personalization
    T = lambda **k: dict({"question_type": "text_input", "question_text": "Names", "required": True}, **k)  # noqa: E731
    D = lambda **k: dict({"question_type": "dropdown", "question_text": "Theme", "required": True,  # noqa: E731
                          "options": ["A", "B"]}, **k)
    ok(P(EXAMPLE) == [], "the example's 3 questions pass validation")
    ok(P([T(question_text="x" * 45)]) == [], "question_text of exactly 45 characters passes")
    ok(has(P([T(question_text="x" * 46)]), "46 characters; Etsy allows 1-45"), "question_text of 46 characters is refused")
    ok(has(P([T(question_text="   ")]), "question_text is missing or empty"), "an empty question_text is refused")
    q = T(); del q["question_text"]
    ok(has(P([q]), "question_text is missing"), "a missing question_text is refused")
    ok(P([T(instructions="y" * 120)]) == [], "instructions of exactly 120 characters pass")
    ok(has(P([T(instructions="y" * 121)]), "121 characters; Etsy allows at most 120"), "instructions of 121 characters are refused")
    ok(has(P([T(instructions="")]), "instructions must be non-empty"), "empty instructions are refused (leave the key out)")
    ok(P([D(options=["z" * 20, "B"])]) == [], "a dropdown label of exactly 20 characters passes")
    ok(has(P([D(options=["z" * 21, "B"])]), "21 characters; Etsy allows at most 20"), "a dropdown label of 21 characters is refused")
    ok(P([D(options=["Quinceañera", "B"])]) == [], "an accent typed as two code points counts as one character (NFC)")
    ok(P([T()] * 5) == [], "5 questions pass")
    ok(has(P([T()] * 6), "6 questions; Etsy allows at most 5"), "6 questions are refused")
    ok(has(P([D(instructions="pick one")]), "instructions are not allowed on a dropdown"), "a dropdown with instructions is refused")
    ok(has(P([D(max_allowed_characters=50)]), "max_allowed_characters is only for text_input"),
       "a dropdown with max_allowed_characters is refused")
    ok(has(P([T(options=["A", "B"])]), "options are only for dropdown"), "a text_input with options is refused")
    ok(has(P([D(options=["Framed", "Framed"])]), "duplicate label"), "duplicate dropdown labels are refused")
    ok(has(P([D(options=["Framed", " framed "])]), "duplicate label"), "duplicate labels differing only in case/spaces are refused")
    ok(has(P([D(options=["Only one"])]), "at least 2 different non-empty labels (has 1)"), "a dropdown with 1 label is refused")
    ok(has(P([D(options=["A", " "])]), "label is missing or empty"), "an empty dropdown label is refused")
    ok(has(P([{"question_type": "dropdown", "question_text": "Theme", "required": True}]), 'a dropdown needs "options"'),
       "a dropdown without options is refused")
    ok(P([D(options=[{"label": "A"}, {"label": "B"}])]) == [], 'options given as {"label": ...} pass')
    ok(has(P([D(options=[{"label": "A", "option_id": 9}, "B"])]), 'only "label" is allowed'),
       "an option carrying option_id (or any other key) is refused")
    for bad in ("yes", "true", 1, 0, None):
        ok(has(P([T(required=bad)]), "required must be true or false"), "required=%r (not a bool) is refused" % (bad,))
    q = T(); del q["required"]
    ok(has(P([q]), "required must be true or false"), "a missing required flag is refused")
    for bad in ("unlabeled_upload", "labeled_upload", "checkbox", None):
        ok(has(P([T(question_type=bad)]), "is not one of"), "question_type %r is refused" % (bad,))
    for bad in (0, -1, 1025, "256", True, 2.5):
        ok(has(P([T(max_allowed_characters=bad)]), "max_allowed_characters must be a whole number 1-1024"),
           "max_allowed_characters=%r is refused" % (bad,))
    ok(P([T(max_allowed_characters=1)]) == [] and P([T(max_allowed_characters=1024)]) == [], "max_allowed_characters 1 and 1024 pass")
    ok(has(P([T(question_id=5)]), "unknown keys ['question_id']"), "an unknown key in a question (question_id) is refused")
    ok(has(P([]), "empty list"), "an empty list is refused (it would delete every question on Etsy)")
    ok(has(P({"question_type": "text_input"}), "must be a list"), "a non-list personalization is refused")
    ok(has(P(["Theme?"]), "is not an object"), "a question that is not an object is refused")
    ok(P([T(instructions=None, max_allowed_characters=None), D(instructions=None, max_allowed_characters=None)]) == [],
       "fields set to null count as absent")

    # ================= 2. the exact body =================
    body = ED.personalization_body(EXAMPLE)
    ok(body == EXPECTED_BODY, "body: string options become {'label': s}; dropdowns carry no instructions/max; text_input no options")
    ok(ED.json_text(body) == json.dumps(EXPECTED_BODY, ensure_ascii=False, indent=2), "body: exact JSON text, key order included")
    ok(ED.personalization_body([T(instructions=None, max_allowed_characters=None)]) ==
       {"personalization_questions": [{"question_type": "text_input", "question_text": "Names", "required": True}]},
       "body: fields that are None are left out")
    ok(ED.personalization_body([D(options=["Quinceañera", "  B "])])["personalization_questions"][0]["options"] ==
       [{"label": "Quinceañera"}, {"label": "B"}], "body: labels are sent trimmed and in NFC")
    ok(not any("question_id" in q or any("option_id" in o for o in q.get("options", [])) for q in body["personalization_questions"]),
       "body: no question_id / option_id (Etsy creates new ones)")
    ok(ED.personalization_body([D(instructions="x", max_allowed_characters=5)])["personalization_questions"][0] ==
       {"question_type": "dropdown", "question_text": "Theme", "required": True, "options": [{"label": "A"}, {"label": "B"}]},
       "body: a dropdown never carries instructions/max_allowed_characters, even from a caller that skipped validation")

    # backups never overwrite: two saves in the same second get two files
    import types
    _time0 = ED.time
    ED.time = types.SimpleNamespace(strftime=lambda fmt, t=None: "20261222T000000Z", gmtime=lambda: None)
    try:
        b1 = ED.save_personalization_backup(LID, {"personalization_questions": [{"question_text": "first"}]})
        b2 = ED.save_personalization_backup(LID, {"personalization_questions": [{"question_text": "second"}]})
    finally:
        ED.time = _time0
    ok(b1 != b2 and b1.endswith("%s-20261222T000000Z.json" % LID) and b2.endswith("%s-20261222T000000Z-2.json" % LID)
       and json.load(open(b1))["personalization_questions"][0]["question_text"] == "first"
       and json.load(open(b2))["personalization_questions"][0]["question_text"] == "second",
       "backup: a second save in the same second gets its own file; the first is never overwritten")
    ok(oct(os.stat(b1).st_mode & 0o777) == "0o600", "backup files are private (mode 600)")
    shutil.rmtree(ED.PERS_BACKUPS)

    # build_payload: personalization is validated but never part of the createDraftListing form
    sp = make_spec()
    with contextlib.redirect_stdout(io.StringIO()):
        form, _imgs, _files = ED.build_payload(json.load(open(sp)))
        spec_np = json.load(open(sp)); del spec_np["personalization"]
        form_np = ED.build_payload(spec_np)[0]
    ok("personalization" not in form and form == form_np, "build_payload: personalization accepted, never sent in the listing form")
    bad_spec = json.load(open(sp)); bad_spec["personalization"] = [T(question_text="x" * 46)]
    code, out, err = run(ED.build_payload, bad_spec)
    ok(code == 1 and "personalization not valid (nothing sent)" in err and "46 characters" in err,
       "build_payload refuses a spec whose personalization is not valid")

    # ================= 3. personalize --dry-run: exact body, zero calls =================
    n_real = len(REAL_CALLS)
    code, out, err = run(ED.cmd_personalize, LID, sp, dry=True)     # api() is still the guard: any call would fail
    ok(code == 0 and len(REAL_CALLS) == n_real, "personalize --dry-run makes no call at all (api/keys/network untouched)")
    ok(ED.json_text(EXPECTED_BODY) in out, "personalize --dry-run prints the exact JSON body")
    m = re.search(r"body:\n(\{.*\n\})\n", out, re.S)
    ok(bool(m) and json.loads(m.group(1)) == EXPECTED_BODY, "the printed body parses back to exactly the expected body")
    ok(("POST https://openapi.etsy.com/v3/application%s/personalization" % S) in out and "dry run" in out,
       "dry run names the POST endpoint and says nothing was sent")
    ok(not os.path.exists(ED.PERS_BACKUPS) and not os.path.exists(ED.LEDGER), "dry run writes no backup and no ledger row")
    code, out, err = run(ED.cmd_personalize, "not-a-number", sp, dry=True)
    ok(code == 1 and "LISTING_ID must be" in err, "a listing id that is not a number is refused")
    sp_bad = make_spec(personalization=[D(instructions="no")])
    code, out, err = run(ED.cmd_personalize, LID, sp_bad, dry=True)
    ok(code == 1 and "instructions are not allowed on a dropdown" in err, "personalize refuses an invalid spec with the problem list")
    sp_none = make_spec(personalization=None)
    code, out, err = run(ED.cmd_personalize, LID, sp_none, dry=True)
    ok(code == 1 and 'no "personalization"' in err, "personalize refuses a spec without personalization")

    # ================= 4. ACTIVE listing refused without --owner-authorized =================
    with etsy(FakeEtsy("active")) as f:
        code, out, err = run(ED.cmd_personalize, LID, sp)
    ok(code == 1 and "--owner-authorized" in err and f.mpaths() == [("GET", L)],
       "personalize: an ACTIVE listing without --owner-authorized is refused after one read; nothing sent")
    ok(not os.path.exists(ED.PERS_BACKUPS), "personalize refusal saved no backup")
    with etsy(FakeEtsy("active")) as f:
        code, out, err = run(ED.cmd_update, LID, sp)
    ok(code == 1 and "only changes DRAFTS" in err and f.mpaths() == [("GET", L)],
       "update: an ACTIVE listing without --owner-authorized is refused (today's message); nothing sent")
    for dry in (False, True):
        with etsy(FakeEtsy("active")) as f:
            code, out, err = run(ED.cmd_live_update, LID, sp, authorized=False, dry=dry)
        ok(code == 1 and "live-update needs --owner-authorized" in err and f.calls == [],
           "live-update%s without --owner-authorized is refused before any call" % (" --dry-run" if dry else ""))
    with etsy(FakeEtsy("inactive")) as f:
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "state='inactive'" in err and f.mpaths() == [("GET", L)], "personalize refuses an inactive listing even with the flag")

    # ================= 5. live personalize: exact call, backup in TEMP, read-back, ledger =================
    with etsy(FakeEtsy("active")) as f:
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 0 and f.mpaths() == [("GET", L), ("GET", L + "/personalization"), ("POST", S + "/personalization"),
                                    ("GET", L + "/personalization")],
       "personalize sends exactly: read listing, read questions (backup), POST, read back")
    post = [c for c in f.calls if c[0] == "POST"][0]
    ok(post[2] == "application/json" and post[3] == ED.json_text(EXPECTED_BODY).encode("utf-8")
       and json.loads(post[3].decode("utf-8")) == EXPECTED_BODY, "the POST carries Content-Type application/json and exactly the expected body")
    ok(not f.violations, "the fake saw no wrong call (%s)" % f.violations)
    bk = sorted(os.listdir(ED.PERS_BACKUPS)) if os.path.isdir(ED.PERS_BACKUPS) else []
    ok(len(bk) == 1 and re.fullmatch(r"%s-\d{8}T\d{6}Z\.json" % LID, bk[0]) and ED.PERS_BACKUPS.startswith(TMP),
       "one backup file <listing_id>-<UTC time>.json, in the TEMP folder (%s)" % bk)
    ok(bk and json.load(open(os.path.join(ED.PERS_BACKUPS, bk[0]))) == {"personalization_questions": OLD_QUESTIONS},
       "the backup holds Etsy's old questions exactly as read")
    ok("Personalization read-back: OK - 3 questions match the spec" in out, "read-back reported OK")
    row = ED.ledger_rows()[-1]
    ok(row.get("op") == "personalize" and row.get("live") is True and row.get("ok") is True and row.get("questions") == 3
       and row.get("listing_id") == int(LID) and row.get("backup", "").startswith(TMP) and "at" in row,
       "ledger row: op personalize, live true, ok true, backup path, timestamp")
    with etsy(FakeEtsy("draft")) as f:
        code, out, err = run(ED.cmd_personalize, LID, sp)
    ok(code == 0 and "live" not in ED.ledger_rows()[-1] and ("POST", S + "/personalization") in f.mpaths(),
       "a DRAFT needs no flag, and its ledger row has no live mark")
    with etsy(FakeEtsy("active")) as f:
        f.fail[("GET", L + "/personalization")] = (404, {"error": "not found"})
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "could not read the current personalization" in err and not [c for c in f.calls if c[0] == "POST"],
       "no backup possible (GET failed) -> nothing is POSTed")
    with etsy(FakeEtsy("active")) as f:
        f.fail[("POST", S + "/personalization")] = (400, {"error": "question_text too long"})
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "HTTP 400" in err and "old questions are saved in" in err, "a refused POST stops and names the backup file")

    # ================= 6. read-back mismatch is a failure =================
    def _relabel(qs):
        qs[0]["options"][2]["label"] = "Quinceanera"
        return qs
    with etsy(FakeEtsy("active")) as f:
        f.readback = _relabel
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "MISMATCH" in out and "question 1 option labels" in out and ED.ledger_rows()[-1].get("ok") is False,
       "read-back with a changed label: MISMATCH, exit 1, ledger ok false")
    with etsy(FakeEtsy("active")) as f:
        f.readback = lambda qs: list(reversed(qs))
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "MISMATCH" in out, "read-back in another order: MISMATCH (compared in order)")
    with etsy(FakeEtsy("active")) as f:
        f.readback = lambda qs: qs[:2]
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "Etsy holds 2 questions, the spec has 3" in out, "read-back missing a question: MISMATCH")
    with etsy(FakeEtsy("active")) as f:
        f.readback = lambda qs: [dict(q, required=not q["required"]) if i == 2 else q for i, q in enumerate(qs)]
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "question 3 required" in out, "read-back with a flipped required flag: MISMATCH")
    with etsy(FakeEtsy("active")) as f:
        f.readback = lambda qs: [dict(q, instructions="changed") if q["question_type"] == "text_input" else q for q in qs]
        code, out, err = run(ED.cmd_personalize, LID, sp, authorized=True)
    ok(code == 1 and "question 2 instructions" in out, "read-back with changed instructions: MISMATCH")

    # ================= 7. update on an ACTIVE listing with the flag =================
    with etsy(FakeEtsy("active")) as f:
        code, out, err = run(ED.cmd_update, LID, sp, authorized=True)
    patch = [c for c in f.calls if c[0] == "PATCH"]
    form = dict(urllib.parse.parse_qsl(patch[0][3].decode())) if patch else {}
    ok(code == 0 and "Updated LIVE listing %s: state=active, title/description/tags match the spec" % LID in out,
       "update --owner-authorized changes an ACTIVE listing and reads it back")
    ok(len(patch) == 1 and patch[0][2] == "application/x-www-form-urlencoded" and sorted(form) == ["description", "tags", "title"],
       "the PATCH is form-encoded with title, description, tags only - never price or state")
    ok(ED.ledger_rows()[-1].get("op") == "update" and ED.ledger_rows()[-1].get("live") is True, "update ledger row has live: true")
    with etsy(FakeEtsy("draft")) as f:
        code, out, err = run(ED.cmd_update, LID, sp)
    ok(code == 0 and "Updated draft %s: state=draft, title/description/tags match the spec" % LID in out
       and "live" not in ED.ledger_rows()[-1], "a DRAFT update keeps today's output and ledger row")

    # ================= 8. verify with personalization =================
    def matching_fake(**over):
        f = FakeEtsy("active", images=0, files=0, title="Graduation Party Sign Bundle, Garden Florals",
                     desc="New description. Made with help from AI image tools, chosen and checked by LiteDesignz.", **over)
        f.listing["tags"] = ["tag%02d" % i for i in range(13)]
        f.images = [{"listing_image_id": 3000 + i, "alt_text": "Listing photo %d" % (i + 1)} for i in range(10)]
        f.files = [{"listing_file_id": 4000, "filename": "pack0.pdf"}]
        f.questions, f.posted = stored_like_etsy(EXPECTED_BODY), True
        return f
    with etsy(matching_fake()) as f:
        code, out, err = run(ED.cmd_verify, LID, sp)
    with etsy(matching_fake()) as f2:
        code_np, out_np, _ = run(ED.cmd_verify, LID, sp_none)
    n_with = re.search(r"VERIFY: PASS \((\d+) of (\d+) checks\)", out)
    n_without = re.search(r"VERIFY: PASS \((\d+) of (\d+) checks\)", out_np)
    ok(code == 0 and "PASS personalization matches the spec (3 questions)" in out and ("GET", L + "/personalization") in f.mpaths(),
       "verify reads the questions from Etsy and passes when they match")
    ok(bool(n_with and n_without) and int(n_with.group(2)) == int(n_without.group(2)) + 1,
       "personalization counts as exactly one more check (%s vs %s)" % (n_with and n_with.group(0), n_without and n_without.group(0)))
    ok(("GET", L + "/personalization") not in f2.mpaths(), "a spec without personalization does not read the questions")
    ok(out.strip().splitlines()[-2].startswith("VERIFY: PASS") and out.strip().splitlines()[-1].startswith("Open it on Etsy"),
       "the VERIFY line is still second to last (publish reads it there)")
    with etsy(matching_fake()) as f:
        f.readback = lambda qs: [dict(q, required=True) for q in qs]
        code, out, err = run(ED.cmd_verify, LID, sp)
    ok(code == 1 and "FAIL personalization matches the spec (3 questions)" in out and "question 3 required: spec False, Etsy True" in out
       and "VERIFY: FAIL" in out, "verify FAILS and names the difference when the questions differ")
    with etsy(matching_fake()) as f:
        f.fail[("GET", L + "/personalization")] = (500, {"error": "boom"})
        code, out, err = run(ED.cmd_verify, LID, sp)
    ok(code == 1 and "FAIL personalization readable (HTTP 500)" in out, "verify FAILS when the questions cannot be read")
    with etsy(matching_fake()) as f:
        code, out, err = run(ED.cmd_verify, LID, sp_bad)
    ok(code == 1 and "FAIL personalization in the spec is valid: question 1: instructions are not allowed" in out
       and ("GET", L + "/personalization") not in f.mpaths(), "verify FAILS an invalid spec personalization without reading Etsy's")

    # ================= 9. replace-assets: 8 images + 1 file -> 10 new images + 1 new PDF =================
    def swap_ok(f, label):
        posts_i = [i for i, c in enumerate(f.calls) if c[0] == "POST" and c[1].endswith("/images")]
        dels_i = [i for i, c in enumerate(f.calls) if c[0] == "DELETE" and "/images/" in c[1]]
        post_f = [i for i, c in enumerate(f.calls) if c[0] == "POST" and c[1].endswith("/files")]
        del_f = [i for i, c in enumerate(f.calls) if c[0] == "DELETE" and "/files/" in c[1]]
        ok(f.min_files >= 1, "%s: the listing never had 0 files (lowest %d)" % (label, f.min_files))
        ok(f.max_images <= 20 and not f.violations, "%s: never more than 20 images (highest %d), no cap refusals %s" % (
            label, f.max_images, f.violations))
        ok(len(posts_i) == 10 and len(dels_i) == 8 and max(posts_i) < min(dels_i), "%s: all 10 new images up before any old one is deleted" % label)
        ok(len(post_f) == 1 and len(del_f) == 1 and post_f[0] < del_f[0], "%s: the new PDF is uploaded before the old one is deleted" % label)
        ok([i["alt_text"] for i in f.images] == ["Listing photo %d" % k for k in range(1, 11)] and
           [x["filename"] for x in f.files] == ["pack0.pdf"], "%s: ends with exactly the 10 new images and the 1 new PDF" % label)
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        code, out, err = run(ED.cmd_replace_assets, LID, sp, authorized=True)
    ok(code == 0 and "replace-assets done (live listing)" in out, "replace-assets on the ACTIVE 8-image/1-file listing completes")
    swap_ok(f, "ACTIVE")
    with etsy(FakeEtsy("draft", images=8, files=1)) as f:
        code, out, err = run(ED.cmd_replace_assets, LID, sp)
    ok(code == 0 and "replace-assets done;" in out, "replace-assets on a DRAFT with 8 images/1 file completes")
    swap_ok(f, "DRAFT")
    for n_old, n_new in ((1, 1), (1, 3), (2, 1), (3, 2), (4, 5), (5, 5), (5, 1)):
        spf = make_spec(n_images=6, n_files=n_new, personalization=None)
        with etsy(FakeEtsy("active", images=3, files=n_old)) as f:
            code, out, err = run(ED.cmd_replace_assets, LID, spf, authorized=True)
        ok(code == 0 and f.min_files >= 1 and f.max_files <= 5 and not f.violations and
           sorted(x["filename"] for x in f.files) == ["pack%d.pdf" % k for k in range(n_new)],
           "ACTIVE %d old files -> %d new: never 0 files (lowest %d), never over 5 (highest %d)" % (
               n_old, n_new, f.min_files, f.max_files))
    with etsy(FakeEtsy("active", images=12, files=1)) as f:
        code, out, err = run(ED.cmd_replace_assets, LID, sp, authorized=True)
    ok(code == 1 and "20-image cap" in err and not [c for c in f.calls if c[0] in ("POST", "DELETE", "PATCH")],
       "ACTIVE listing with 12 images + 10 new: refused before anything changes (used to delete its files first)")
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        f.fail[("POST", S + "/files")] = (500, {"error": "upload failed"})
        code, out, err = run(ED.cmd_replace_assets, LID, sp, authorized=True)
    ok(code == 1 and "old file 2000 left in place" in err and [x["listing_file_id"] for x in f.files] == [2000],
       "a failed new-file upload leaves the old file in place (listing keeps 1 file)")

    # ================= 10. live-update: order, stop at the first failure, dry run =================
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    expected = ([("GET", L), ("GET", L + "?includes=Images"), ("GET", S + "/files")] +                           # (a)
                [("GET", L), ("GET", L + "/personalization"), ("POST", S + "/personalization"),
                 ("GET", L + "/personalization")] +                                                              # (b)
                [("GET", L), ("PATCH", S), ("GET", L)] +                                                         # (c)
                [("GET", L), ("GET", L + "?includes=Images"), ("GET", S + "/files")] + [("POST", S + "/images")] * 10 +
                [("DELETE", S + "/images/%d" % (1000 + i)) for i in range(8)] +
                [("POST", S + "/files"), ("DELETE", S + "/files/2000")] +                                        # (d)
                [("GET", L + "?includes=Images"), ("GET", S + "/files"), ("GET", L + "/personalization")])       # (e)
    ok(code == 0 and f.mpaths() == expected, "live-update calls run in order: pre-check, personalize, update, replace-assets, verify")
    if f.mpaths() != expected:
        print("     got:", f.mpaths())
    ok("VERIFY: PASS" in out and "live-update: all 5 steps done" in out and not f.violations,
       "live-update ends with a passing verify (%s)" % f.violations)
    ok(f.min_files >= 1 and f.max_images <= 20, "live-update never left 0 files (lowest %d) or over 20 images (highest %d)" % (
        f.min_files, f.max_images))
    ops = [(r["op"], r.get("live"), r.get("ok")) for r in ED.ledger_rows()[-4:]]
    ok(ops == [("personalize", True, True), ("update", True, True), ("replace-assets", True, None), ("live-update", True, True)],
       "ledger rows: personalize, update, replace-assets, live-update - all marked live (%s)" % ops)

    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        f.fail[("PATCH", S)] = (400, {"error": "test refusal"})
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    ok(code == 1 and "live-update STOPPED at (c) update text; already done: (a) pre-check, (b) personalize; not done: "
       "(c) update text, (d) replace-assets, (e) verify" in err and "updateListing HTTP 400: test refusal" in err,
       "a failed text update stops live-update and says what was already done")
    ok(not [c for c in f.calls if c[0] in ("POST", "DELETE") and ("/images" in c[1] or "/files" in c[1])]
       and len(f.images) == 8 and [x["listing_file_id"] for x in f.files] == [2000], "after the stop no image or file was touched")
    r_ = ED.ledger_rows()[-1]
    ok(r_.get("op") == "live-update" and r_.get("ok") is False and r_.get("stopped_at") == "(c) update text" and r_.get("live") is True,
       "ledger row records where live-update stopped")
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        f.readback = _relabel
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    ok(code == 1 and "STOPPED at (b) personalize; already done: (a) pre-check;" in err and not [c for c in f.calls if c[0] == "PATCH"],
       "a personalization mismatch stops live-update before the text update")
    with etsy(FakeEtsy("active", images=12, files=1)) as f:
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    ok(code == 1 and "STOPPED at (a) pre-check; already done: nothing" in err and "20-image cap" in err
       and not [c for c in f.calls if c[0] in ("POST", "PATCH", "DELETE")], "pre-check refuses a listing with no room for the new images; nothing sent")
    with etsy(matching_fake()) as f:
        f.readback = lambda qs: [dict(q, required=True) for q in qs]   # Etsy keeps answering a different required flag
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    ok(code == 1 and "STOPPED at (b) personalize" in err, "verify-style mismatch at (b) also stops (no later step)")
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        def _break_verify(qs):
            return qs if sum(1 for c in f.calls if c[1] == L + "/personalization") < 3 else qs[:1]
        f.readback = _break_verify
        code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True)
    ok(code == 1 and "STOPPED at (e) verify; already done: (a) pre-check, (b) personalize, (c) update text, (d) replace-assets"
       in err and "VERIFY: FAIL" in out, "a failing final verify is reported as the stop, with (a)-(d) listed as done")
    sp_np = make_spec(personalization=None)
    with etsy(FakeEtsy("active", images=8, files=1)) as f:
        code, out, err = run(ED.cmd_live_update, LID, sp_np, authorized=True)
    ok(code == 0 and "live-update: all 4 steps done" in out and not [c for c in f.calls if "personalization" in c[1]],
       "a spec without personalization skips step (b) and never touches the questions")

    n_real = len(REAL_CALLS)
    code, out, err = run(ED.cmd_live_update, LID, sp, authorized=True, dry=True)   # api() is the guard here
    ok(code == 0 and len(REAL_CALLS) == n_real, "live-update --dry-run makes no call at all")
    ok(all(s in out for s in ("(a) pre-check", "(b) personalize", "(c) update text", "(d) replace-assets", "(e) verify"))
       and "POST %s/images x10" % S in out and ED.json_text(EXPECTED_BODY) in out and "dry run" in out,
       "live-update --dry-run prints every planned call and the exact personalization body")
    sp_bad2 = make_spec(personalization=[T(options=["A", "B"])])
    code, out, err = run(ED.cmd_live_update, LID, sp_bad2, authorized=True, dry=True)
    ok(code == 1 and "options are only for dropdown" in err and len(REAL_CALLS) == n_real,
       "live-update --dry-run runs the validation and refuses a bad spec")
    sp_bad3 = make_spec(tags=["x" * 21] + ["t%d" % i for i in range(12)])
    code, out, err = run(ED.cmd_live_update, LID, sp_bad3, authorized=True, dry=True)
    ok(code == 1 and "tags over 20 characters" in err, "live-update --dry-run also runs the listing house rules")

    # ================= 11. draft --dry-run notes that personalization is a separate call =================
    with etsy(FakeEtsy("active")) as f:
        code, out, err = run(ED.cmd_draft, sp, dry=True)
    ok(code == 0 and "Personalization: 3 questions - not sent by draft" in out and
       not [c for c in f.calls if c[0] != "GET"], "draft --dry-run says personalization needs its own command; only reads")

    # ================= 12. the real wire path, with urlopen captured (no network, dummy keys) =================
    captured = []

    class _Resp:
        status = 201

        def read(self):
            return b'{"personalization_questions": []}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    for n in ("api", "http", "_http_once"):
        setattr(ED, n, REAL[n])
    ED.app_key, ED.access_token = (lambda: "dummy-keystring:dummy-secret"), (lambda: "dummy-access-token")
    urllib.request.urlopen = lambda req, timeout=None: (captured.append(req), _Resp())[1]
    try:
        c1, r1 = ED.api_json("POST", S + "/personalization", EXPECTED_BODY)
        fbody = urllib.parse.urlencode({"title": "T", "description": "D", "tags": "a,b"}).encode()
        c2, r2 = ED.api("PATCH", S, fbody, {"Content-Type": "application/x-www-form-urlencoded"})
    finally:
        for n in ("api", "http", "_http_once", "app_key", "access_token"):
            setattr(ED, n, _blocked(n))
        urllib.request.urlopen = _blocked("urlopen")
    q1, q2 = captured
    ok(c1 == 201 and q1.get_method() == "POST" and q1.full_url == ED.API + S + "/personalization"
       and q1.get_header("Content-type") == "application/json" and q1.data == ED.json_text(EXPECTED_BODY).encode("utf-8"),
       "wire: api_json sends POST, the right URL, Content-Type application/json and the exact JSON bytes")
    ok(q1.get_header("Authorization") == "Bearer dummy-access-token" and q1.get_header("X-api-key") and
       q1.get_header("User-agent") == ED.UA, "wire: the JSON call carries the same auth headers as every other call")
    ok(q2.get_method() == "PATCH" and q2.get_header("Content-type") == "application/x-www-form-urlencoded" and q2.data == fbody,
       "wire: form-encoded calls are unchanged")

    # ================= 13. the command line dispatches the new commands (sandboxed HOME, dry runs only) =================
    home0, argv0 = os.environ.get("HOME"), sys.argv
    os.environ["HOME"] = os.path.join(TMP, "home")
    try:
        sys.argv = ["etsy_draft.py", "personalize", LID, sp, "--dry-run"]
        code, out, err = run(runpy.run_path, ED.__file__, run_name="__main__")
        ok(code == 0 and ED.json_text(EXPECTED_BODY) in out, "CLI: personalize ... --dry-run prints the body")
        sys.argv = ["etsy_draft.py", "live-update", LID, sp, "--dry-run"]
        code, out, err = run(runpy.run_path, ED.__file__, run_name="__main__")
        ok(code == 1 and "needs --owner-authorized" in err, "CLI: live-update without the flag is refused, even as a dry run")
        sys.argv = ["etsy_draft.py", "live-update", LID, sp, "--owner-authorized", "--dry-run"]
        code, out, err = run(runpy.run_path, ED.__file__, run_name="__main__")
        ok(code == 0 and "live-update plan for listing %s" % LID in out, "CLI: live-update --owner-authorized --dry-run prints the plan")
        sys.argv = ["etsy_draft.py", "--help"]
        code, out, err = run(runpy.run_path, ED.__file__, run_name="__main__")
        ok(code == 0 and "personalize LISTING_ID" in out and "live-update LISTING_ID" in out, "CLI: --help lists the new commands")
    finally:
        sys.argv = argv0
        if home0 is not None:
            os.environ["HOME"] = home0
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# 2026-12-22: Etsy's read-back HTML-escapes text; the first live-update stopped on "WHAT&#39;S" vs "WHAT'S"
ok(ED.etsy_text("WHAT&#39;S INCLUDED &amp; more &quot;x&quot;") == 'WHAT\'S INCLUDED & more "x"' and ED.etsy_text(None) == "",
   "etsy_text unescapes Etsy's HTML entities (read-back compare)")
ok(not REAL_CALLS, "no real network or key function was ever called (%s)" % REAL_CALLS)
ok([snap(p) for p in REAL_PATHS] == REAL_BEFORE, "the real workspace ledger and backup folder are unchanged")
print("%d/%d PASS" % (sum(RESULTS), len(RESULTS)) if all(RESULTS) else "%d/%d PASS - %d FAILED" % (
    sum(RESULTS), len(RESULTS), len(RESULTS) - sum(RESULTS)))
sys.exit(0 if all(RESULTS) else 1)
