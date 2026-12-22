#!/usr/bin/env python3
"""Etsy listing DRAFTS for LiteDesignz — OAuth 2.0 (PKCE) + createDraftListing + image/file upload.

DRAFTS by default. `publish` (2026-12-21) activates ONE listing only with --owner-authorized after a passing verify.
`update`, `replace-assets`, `personalize` and `live-update` (2026-12-22) change an ACTIVE listing only with
--owner-authorized, and never its price or state; every other command refuses non-drafts and specs carrying a 'state'
field. Publishing stays the owner's tap on etsy.com.

Shapes come from Etsy's published spec (https://www.etsy.com/openapi/generated/oas/3.0.0.json, read 2026-12-13):
  authorize  https://www.etsy.com/oauth/connect      token  https://openapi.etsy.com/v3/public/oauth/token
  createDraftListing POST /v3/application/shops/{shop_id}/listings   (form; required quantity,title,description,
     price,who_made,when_made,taxonomy_id; scope listings_w)
  uploadListingImage POST .../listings/{id}/images (multipart 'image')   uploadListingFile POST .../listings/{id}/files
     (multipart 'file' + 'name')   getMe GET /v3/application/users/me (scope shops_r)
  personalization (2026-12-22): GET /v3/application/listings/{id}/personalization -> {"personalization_questions":[..]};
     POST /v3/application/shops/{shop_id}/listings/{id}/personalization, JSON {"personalization_questions":[..]}, scope
     listings_w, REPLACES every existing question (201). Download listings cannot have variations, so a theme choice is a
     dropdown question. Limits: 5 questions; question_text 1-45 chars; instructions <= 120 (text_input only);
     max_allowed_characters (text_input only); dropdown options [{"label"}] of <= 20 chars, no instructions on a dropdown.

Keys: app key = StarNet saved key ETSY_API_KEY ("keystring:shared_secret"). The OAuth token is saved through StarNet's
own route (POST /api/servicekeys) as the saved key "Etsy OAuth" (ETSY_OAUTH_API_KEY), one line of compact JSON,
refreshed automatically. Nothing here prints a key or token.

Usage (python3 -I scripts/etsy_draft.py ...):
  login [--port 3003] [--timeout 900]   print the Etsy sign-in link, catch the redirect, save the token
  finish "<redirected URL>"             fallback: paste the address the browser ended on (same login session)
  status                                read-only: refresh if due, who am I, shop, draft count
  draft SPEC.json [--dry-run]           create ONE draft listing, upload its images and digital files
  verify LISTING_ID [SPEC.json]         read-only: check a draft/listing on Etsy against the house rules and the spec
                                         (also its personalization questions when the spec has "personalization")
  update LISTING_ID SPEC.json [--owner-authorized]   set title, description, tags from the spec; read back (2026-12-21).
                                         DRAFTS; an ACTIVE listing only with --owner-authorized (never price or state)
  resume LISTING_ID SPEC.json           DRAFTS only: upload the images/files a failed run did not finish (2026-12-21)
  publish LISTING_ID SPEC.json --owner-authorized   ONE draft -> active, only with the owner's explicit yes; verify first
  replace-assets LISTING_ID SPEC.json [--owner-authorized]   swap all images + files for the spec's (drafts; ACTIVE listings
                                         only with --owner-authorized: new images first, then each file swapped with the
                                         new one uploaded before the old one is deleted, so the listing never has 0 files)
  personalize LISTING_ID SPEC.json [--owner-authorized] [--dry-run]   set the spec's "personalization" questions
                                         (2026-12-22). Etsy REPLACES every question, so the current ones are saved first to
                                         W/.etsy-personalization-backups/; read back after. --dry-run prints the JSON only
  live-update LISTING_ID SPEC.json --owner-authorized [--dry-run]   apply a spec to a listing in this order: pre-check,
                                         personalize (if the spec has it), update text, replace-assets, verify; stops at
                                         the first failure. --dry-run runs every check and prints the planned calls only
  Duplicate guard (draft): refuses when any shop listing (active/draft/inactive/expired/sold out) has the same title,
  or the same spec already made a draft (ledger W/.etsy-drafts.jsonl). --allow-duplicate overrides, on purpose only.
House rules (LiteDesignz, 2026-12-15; checked before anything is sent): AI note in the description, alt text on every
image, digital files are PDFs (no ZIPs) of 20 MB or less, tags 20 characters or less, title 140 or less.
SPEC.json: {"title","description","price","tags":[..],"images":[path | {"path","alt_text"}],"files":[path],
            optional "quantity","taxonomy_id","who_made","when_made","is_supply","type","materials",
            "shop_section_id","should_auto_renew","is_taxable","is_customizable","return_policy_id",
            "personalization":[{"question_type":"text_input"|"dropdown","question_text","required":true|false,
              "instructions" + "max_allowed_characters" (text_input only), "options":[label|{"label"}] (dropdown only)}]}
Defaults copy the live LiteDesignz listing 4635920575 (digital download, i_did, 2020_2026, taxonomy 12486, qty 999).
"""
import base64, hashlib, html, json, mimetypes, os, secrets, socket, sys, threading, time, unicodedata, uuid
import urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

API = "https://openapi.etsy.com/v3/application"
AUTH_URL = "https://www.etsy.com/oauth/connect"
TOKEN_URL = "https://openapi.etsy.com/v3/public/oauth/token"
SCOPES = "listings_w listings_r shops_r transactions_r"   # transactions_r (2026-12-22): sales totals for the operator's learning; takes effect at the next `login`
SHOP_ID = 68905930            # LiteDesignz (read live 2026-12-13)
WS = os.path.expanduser("~/.local/share/StarNet/workspaces")
KEYS_FILE = os.path.join(WS, "connectors", "servicekeys.json")
PENDING = os.path.join(WS, "connectors", "etsy-oauth.pending.json")   # PKCE verifier between login and finish
STATION = "http://127.0.0.1:8787"
TOKEN_NAME, TOKEN_ENV = "Etsy OAuth", "ETSY_OAUTH_API_KEY"
UA = "starnet-etsy-draft"

DEFAULTS = {"quantity": 999, "who_made": "i_did", "when_made": "2020_2026", "taxonomy_id": 12486,
            "is_supply": False, "type": "download", "should_auto_renew": True, "is_taxable": True,
            "is_customizable": False}
ALLOWED = set(DEFAULTS) | {"title", "description", "price", "tags", "materials", "shop_section_id", "return_policy_id",
                           "styles", "image_ids"}
FORBIDDEN = {"state"}   # a draft tool never sets state
SPEC_EXTRA = {"images", "files", "personalization"}   # spec keys sent by their own calls, never in the listing form
PERS_BACKUPS = os.path.join(WS, ".etsy-personalization-backups")   # a copy of Etsy's questions before every POST


def die(msg):
    sys.exit("etsy_draft: " + msg)


def saved_key(env):
    try:
        for k in json.load(open(KEYS_FILE)).get("keys", []):
            if k.get("envVar") == env and k.get("key") and k.get("enabled", True) is not False:
                return str(k["key"]).strip()
    except FileNotFoundError:
        return None
    return None


def app_key():
    k = saved_key("ETSY_API_KEY")
    if not k or ":" not in k:
        die("no ETSY_API_KEY (keystring:shared_secret) in StarNet's saved keys — add it in ABILITIES › CONNECTED › API KEYS")
    return k


def station_token():
    for line in open(os.path.expanduser("~/.config/starnet/env")):
        if line.startswith("STARNET_API_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    die("STARNET_API_TOKEN not in ~/.config/starnet/env")


def http(method, url, headers=None, data=None, timeout=60):
    """One call with safe retries: 429 (Etsy did not process it) on any method, 5xx only on GET. A POST/PATCH that
    got a 5xx is NOT retried (Etsy may have made the listing) - the caller checks for a duplicate instead."""
    for attempt in range(4):
        code, body = _http_once(method, url, headers, data, timeout)
        retry = code == 429 or (code >= 500 and method == "GET")
        if not retry or attempt == 3:
            return code, body
        wait = min(30, 2 ** attempt * 2)
        print("  Etsy HTTP %s on %s; retry %d in %ds" % (code, method, attempt + 1, wait), file=sys.stderr)
        time.sleep(wait)


def _http_once(method, url, headers=None, data=None, timeout=60):
    req = urllib.request.Request(url, method=method, headers=dict({"User-Agent": UA}, **(headers or {})), data=data)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return r.status, (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(body)
        except ValueError:
            return e.code, {"error": body[:300]}
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        return 599, {"error": "network: %s" % e}


# ---------- token storage (StarNet saved keys) ----------
def save_token(tok):
    """tok = Etsy token reply. Saved via StarNet's route so the running station holds it (a hand edit would be lost)."""
    rec = {"access_token": tok["access_token"], "refresh_token": tok["refresh_token"],
           "expires_at": int(time.time()) + int(tok.get("expires_in", 3600)), "saved_at": int(time.time())}
    value = json.dumps(rec, separators=(",", ":"))
    body = json.dumps({"name": TOKEN_NAME, "key": value,
                       "docsUrl": "https://developers.etsy.com/documentation/essentials/oauth2"}).encode()
    code, r = http("POST", STATION + "/api/servicekeys",
                   {"x-starnet-token": station_token(), "Content-Type": "application/json"}, body, timeout=20)
    if code != 200 or not r.get("saved"):
        # Never lose a single-use grant: park it (mode 600) so `finish` can retry the save.
        fd = os.open(PENDING + ".token", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(value)
        die("StarNet did not save the token (HTTP %s: %s); parked in %s.token (mode 600)" % (code, r.get("error"), PENDING))
    return rec


def load_token():
    raw = saved_key(TOKEN_ENV)
    if not raw:
        die("not signed in to Etsy yet — run: python3 -I scripts/etsy_draft.py login")
    return json.loads(raw)


def access_token():
    rec = load_token()
    if rec["expires_at"] - time.time() > 120:
        return rec["access_token"]
    code, r = http("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"},
                   urllib.parse.urlencode({"grant_type": "refresh_token", "client_id": app_key().split(":", 1)[0],
                                           "refresh_token": rec["refresh_token"]}).encode())
    if code != 200 or "access_token" not in r:
        die("token refresh failed (HTTP %s: %s) — run login again" % (code, r.get("error_description") or r.get("error")))
    if "refresh_token" not in r:
        r["refresh_token"] = rec["refresh_token"]
    return save_token(r)["access_token"]


def api(method, path, data=None, headers=None):
    h = {"x-api-key": app_key(), "Authorization": "Bearer " + access_token()}
    h.update(headers or {})
    return http(method, API + path, h, data, timeout=180)


def json_text(obj):
    """The exact text a JSON call sends (2026-12-22); --dry-run prints this same text."""
    return json.dumps(obj, ensure_ascii=False, indent=2)


def api_json(method, path, obj):
    """A call with a JSON body (2026-12-22, personalization). Form and multipart calls still go through api() as before."""
    return api(method, path, json_text(obj).encode("utf-8"), {"Content-Type": "application/json"})


# ---------- OAuth login (PKCE S256) ----------
def etsy_text(s):
    """Etsy's API returns listing text HTML-escaped (&#39; &amp; &quot;); the stored text is what we sent (2026-12-22)."""
    return html.unescape(s or "")


def b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def redirect_uri(port):
    return "http://localhost:%d/oauth/redirect" % port


def exchange(code, pend):
    code_, r = http("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"},
                    urllib.parse.urlencode({"grant_type": "authorization_code", "client_id": app_key().split(":", 1)[0],
                                            "redirect_uri": pend["redirect_uri"], "code": code,
                                            "code_verifier": pend["verifier"]}).encode())
    if code_ != 200 or "access_token" not in r:
        return False, "Etsy refused the code (HTTP %s: %s)" % (code_, r.get("error_description") or r.get("error"))
    save_token(r)
    try:
        os.remove(PENDING)
    except OSError:
        pass
    return True, "connected"


def handle_redirect(query):
    q = urllib.parse.parse_qs(query)
    try:
        pend = json.load(open(PENDING))
    except FileNotFoundError:
        return False, "no login in progress (run login first)"
    if q.get("error"):
        return False, "Etsy said: %s %s" % (q["error"][0], q.get("error_description", [""])[0])
    if q.get("state", [""])[0] != pend["state"]:
        return False, "state mismatch — ignored (not from this login)"
    if not q.get("code"):
        return False, "no code in the redirect"
    return exchange(q["code"][0], pend)


def cmd_login(port=3003, timeout=900):
    app_key()
    verifier = b64url(secrets.token_bytes(48))
    pend = {"verifier": verifier, "state": b64url(secrets.token_bytes(16)), "redirect_uri": redirect_uri(port),
            "created": int(time.time())}
    fd = os.open(PENDING, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(pend, f)
    url = AUTH_URL + "?" + urllib.parse.urlencode({
        "response_type": "code", "redirect_uri": pend["redirect_uri"], "scope": SCOPES,
        "client_id": app_key().split(":", 1)[0], "state": pend["state"],
        "code_challenge": b64url(hashlib.sha256(verifier.encode()).digest()), "code_challenge_method": "S256"},
        quote_via=urllib.parse.quote)
    done = threading.Event()
    result = {}
    lock = threading.Lock()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            p = urllib.parse.urlparse(self.path)
            print("request: %s %s?%s" % (time.strftime("%H:%M:%S"), p.path,
                  ",".join(sorted(urllib.parse.parse_qs(p.query)))), flush=True)   # names only, never values
            if p.path != "/oauth/redirect":
                self.send_response(404); self.end_headers(); return
            with lock:
                if result.get("ok"):   # browsers may load the redirect twice; the first one already connected
                    ok, msg = True, "already connected"
                else:
                    ok, msg = handle_redirect(p.query)
            page = ("<h2>StarNet: Etsy connected. You can close this tab.</h2>" if ok
                    else "<h2>StarNet: Etsy sign-in did not finish</h2><p>%s</p>" % msg.replace("<", "&lt;"))
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(page.encode())
            if (ok or "state mismatch" not in msg) and not result.get("ok"):
                result.update(ok=ok, msg=msg); done.set()

    servers = []
    for fam, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):   # 'localhost' may resolve either way
        try:
            cls = type("S", (HTTPServer,), {"address_family": fam})
            s = cls((host, port), H)
            threading.Thread(target=s.serve_forever, daemon=True).start()
            servers.append(s)
        except OSError as e:
            print("note: could not listen on %s:%d (%s)" % (host, port, e))
    if not servers:
        die("could not listen on port %d" % port)
    print("Sign-in link (open on this phone):\n" + url, flush=True)
    print("Waiting up to %d s for Etsy to send you back to %s ..." % (timeout, pend["redirect_uri"]), flush=True)
    if not done.wait(timeout):
        die("timed out; the login is still open — if the browser shows a localhost address, run: finish \"<that address>\"")
    for s in servers:
        s.shutdown()
    if not result["ok"]:
        die(result["msg"])
    print("Etsy connected; token saved as StarNet key '%s'." % TOKEN_NAME)
    cmd_status()


def cmd_finish(addr):
    ok, msg = handle_redirect(urllib.parse.urlparse(addr.strip()).query)
    if not ok:
        die(msg)
    print("Etsy connected; token saved as StarNet key '%s'." % TOKEN_NAME)
    cmd_status()


def cmd_status():
    code, me = api("GET", "/users/me")
    if code != 200:
        die("getMe HTTP %s: %s" % (code, me.get("error")))
    rec = load_token()
    print("Signed in as Etsy user %s, shop %s; token valid ~%d min" % (me.get("user_id"), me.get("shop_id"),
                                                                     (rec["expires_at"] - time.time()) // 60))
    code, d = api("GET", "/shops/%d/listings?state=draft&limit=100" % SHOP_ID)
    print("Draft listings in shop:", d.get("count") if code == 200 else "HTTP %s %s" % (code, d.get("error")))


# ---------- draft ----------
def multipart(fields, files):
    boundary = "----starnet" + uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out += [("--" + boundary).encode(), ('Content-Disposition: form-data; name="%s"' % k).encode(), b"", str(v).encode()]
    for k, path in files.items():
        name = os.path.basename(path)
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        out += [("--" + boundary).encode(),
                ('Content-Disposition: form-data; name="%s"; filename="%s"' % (k, name.replace('"', ""))).encode(),
                ("Content-Type: " + ctype).encode(), b"", open(path, "rb").read()]
    out += [("--" + boundary + "--").encode(), b""]
    return b"\r\n".join(out), "multipart/form-data; boundary=" + boundary


def build_payload(spec):
    bad = FORBIDDEN & set(spec)
    if bad:
        die("refused: %s — this tool only makes drafts" % sorted(bad))
    extra = set(spec) - ALLOWED - SPEC_EXTRA
    if extra:
        die("unknown fields %s (allowed: %s)" % (sorted(extra), sorted(ALLOWED | SPEC_EXTRA)))
    if spec.get("personalization") is not None:
        probs = check_personalization(spec["personalization"])
        if probs:
            die("personalization not valid (nothing sent):\n  - " + "\n  - ".join(probs))
    p = dict(DEFAULTS)
    p.update({k: v for k, v in spec.items() if k in ALLOWED})
    for req in ("title", "description", "price"):
        if not p.get(req):
            die("SPEC needs '%s'" % req)
    if len(p.get("tags") or []) > 13:
        die("Etsy allows at most 13 tags")
    form = {}
    for k, v in p.items():
        if isinstance(v, bool):
            form[k] = "true" if v else "false"
        elif isinstance(v, list):
            form[k] = ",".join(str(x) for x in v)
        else:
            form[k] = str(v)
    images = [i if isinstance(i, dict) else {"path": i} for i in spec.get("images") or []]
    files = list(spec.get("files") or [])
    for f in [i["path"] for i in images] + files:
        if not os.path.isfile(os.path.expanduser(f)):
            die("missing file: " + f)
    if len(images) > 20:
        die("Etsy allows at most 20 images")
    errs, warns = house_rules(p, images, files)
    for w in warns:
        print("WARNING:", w)
    if errs:
        die("house rules not met (nothing sent):\n  - " + "\n  - ".join(errs))
    return form, images, files


AI_WORDS = ("ai image", "ai tool", "with ai", "help from ai", "ai-generated", "ai generated", "artificial intelligence")


def has_ai_note(text):
    t = (text or "").lower()
    return any(w in t for w in AI_WORDS)


def house_rules(p, images, files):
    """LiteDesignz listing rules (docs/litedesignz/TEAM-SYNC.md). Returns (errors, warnings)."""
    errs, warns = [], []
    if len(p.get("title") or "") > 140:
        errs.append("title is over 140 characters")
    if not has_ai_note(p.get("description")):
        errs.append("description has no AI note (e.g. 'made with help from AI image tools, chosen and checked by LiteDesignz')")
    tags = p.get("tags") or []
    long_tags = [t for t in tags if len(str(t)) > 20]
    if long_tags:
        errs.append("tags over 20 characters: %s" % long_tags)
    if len(tags) < 13:
        warns.append("only %d of 13 tags used" % len(tags))
    if not images:
        errs.append("no images")
    no_alt = [os.path.basename(i["path"]) for i in images if not (i.get("alt_text") or "").strip()]
    if no_alt:
        errs.append("images without alt_text: %s" % no_alt)
    if 0 < len(images) < 5:
        warns.append("only %d images; aim for 5-10 (cover = Higgsfield device scene)" % len(images))
    if not files:
        errs.append("no digital file (a pack is ONE PDF with the Drive link)")
    for f in files:
        path = os.path.expanduser(f)
        if not f.lower().endswith(".pdf"):
            errs.append("digital file is not a PDF (no ZIPs): " + os.path.basename(f))
        elif os.path.isfile(path) and os.path.getsize(path) > 20 * 1024 * 1024:
            errs.append("digital file over Etsy's 20 MB limit: " + os.path.basename(f))
    return errs, warns


# ---------- personalization questions (2026-12-22) ----------
PERS_TYPES = ("text_input", "dropdown")      # Etsy also has unlabeled_upload / labeled_upload; this shop does not use them
PERS_KEYS = {"question_type", "question_text", "required", "instructions", "max_allowed_characters", "options"}
PERS_MAX_Q, PERS_TEXT_MAX, PERS_INSTR_MAX, PERS_LABEL_MAX, PERS_CHARS_MAX = 5, 45, 120, 20, 1024


def clean(s):
    """Text as it is sent: NFC (an accent counts as one character) and trimmed."""
    return unicodedata.normalize("NFC", s).strip()


def option_label(o):
    return o.get("label") if isinstance(o, dict) else o


def check_options(at, opts):
    if not isinstance(opts, list):
        return ['%s: a dropdown needs "options", a list of at least 2 labels' % at]
    probs, seen = [], {}
    for k, o in enumerate(opts, 1):
        if isinstance(o, dict) and set(o) != {"label"}:
            probs.append('%s option %d: only "label" is allowed, got keys %s' % (at, k, sorted(o)))
        lab = option_label(o)
        if not isinstance(lab, str) or not clean(lab):
            probs.append("%s option %d: label is missing or empty" % (at, k))
            continue
        if len(clean(lab)) > PERS_LABEL_MAX:
            probs.append("%s option %d: label %r is %d characters; Etsy allows at most %d" % (
                at, k, lab, len(clean(lab)), PERS_LABEL_MAX))
        key = " ".join(clean(lab).split()).casefold()
        if key in seen:
            probs.append("%s option %d: duplicate label %r (same as option %d)" % (at, k, lab, seen[key]))
        else:
            seen[key] = k
    if len(seen) < 2:
        probs.append("%s: a dropdown needs at least 2 different non-empty labels (has %d)" % (at, len(seen)))
    return probs


def check_personalization(qs):
    """Every problem with a spec's "personalization" list; [] = fine to send. Sends nothing."""
    if not isinstance(qs, list):
        return ["personalization must be a list of questions, got %s" % type(qs).__name__]
    probs = []
    if not qs:
        probs.append("personalization is an empty list - Etsy would delete every question; leave the key out instead")
    if len(qs) > PERS_MAX_Q:
        probs.append("%d questions; Etsy allows at most %d" % (len(qs), PERS_MAX_Q))
    for n, q in enumerate(qs, 1):
        at = "question %d" % n
        if not isinstance(q, dict):
            probs.append("%s is not an object" % at)
            continue
        if set(q) - PERS_KEYS:
            probs.append("%s: unknown keys %s (allowed: %s)" % (at, sorted(set(q) - PERS_KEYS), sorted(PERS_KEYS)))
        t, text = q.get("question_type"), q.get("question_text")
        if t not in PERS_TYPES:
            probs.append("%s: question_type %r is not one of %s" % (at, t, list(PERS_TYPES)))
        if not isinstance(text, str) or not clean(text):
            probs.append("%s: question_text is missing or empty" % at)
        elif len(clean(text)) > PERS_TEXT_MAX:
            probs.append("%s: question_text is %d characters; Etsy allows 1-%d" % (at, len(clean(text)), PERS_TEXT_MAX))
        if not isinstance(q.get("required"), bool):
            probs.append("%s: required must be true or false, got %r" % (at, q.get("required")))
        instr, mx, opts = q.get("instructions"), q.get("max_allowed_characters"), q.get("options")
        if t == "dropdown":
            if instr is not None:
                probs.append("%s: instructions are not allowed on a dropdown question" % at)
            if mx is not None:
                probs.append("%s: max_allowed_characters is only for text_input questions" % at)
            probs += check_options(at, opts)
        elif t == "text_input":
            if opts is not None:
                probs.append("%s: options are only for dropdown questions" % at)
            if instr is not None and (not isinstance(instr, str) or not clean(instr)):
                probs.append("%s: instructions must be non-empty text (or leave the key out)" % at)
            elif instr is not None and len(clean(instr)) > PERS_INSTR_MAX:
                probs.append("%s: instructions are %d characters; Etsy allows at most %d" % (
                    at, len(clean(instr)), PERS_INSTR_MAX))
            if mx is not None and (isinstance(mx, bool) or not isinstance(mx, int) or not 1 <= mx <= PERS_CHARS_MAX):
                probs.append("%s: max_allowed_characters must be a whole number 1-%d, got %r" % (at, PERS_CHARS_MAX, mx))
    return probs


def personalization_body(qs):
    """The exact JSON body of Etsy's personalization POST, from questions check_personalization() passed. String options
    become {"label": s}; text is sent clean(); a field that is None is left out (no question_id/option_id: all new)."""
    out = []
    for q in qs:
        item = {"question_type": q["question_type"], "question_text": clean(q["question_text"]), "required": q["required"]}
        if q["question_type"] == "text_input":
            if q.get("instructions") is not None:
                item["instructions"] = clean(q["instructions"])
            if q.get("max_allowed_characters") is not None:
                item["max_allowed_characters"] = q["max_allowed_characters"]
        else:
            item["options"] = [{"label": clean(option_label(o))} for o in q["options"]]
        out.append(item)
    return {"personalization_questions": out}


def compare_personalization(want, got):
    """Differences, in order, between the questions sent (personalization_body) and Etsy's read-back: type, text,
    required, instructions, option labels, and max_allowed_characters when it was sent. [] = they match."""
    got = got if isinstance(got, list) else []
    txt = lambda x: clean(x) if isinstance(x, str) else ("" if x is None else x)   # Etsy may send null for "no text"
    labels = lambda q: [txt(option_label(o)) for o in (q.get("options") or [])]
    diffs = [] if len(got) == len(want) else ["Etsy holds %d questions, the spec has %d" % (len(got), len(want))]
    for n, (w, g) in enumerate(zip(want, got), 1):
        if not isinstance(g, dict):
            diffs.append("question %d: Etsy returned %r" % (n, g))
            continue
        fields = [("question_type", w.get("question_type"), g.get("question_type")),
                  ("question_text", txt(w.get("question_text")), txt(g.get("question_text"))),
                  ("required", w.get("required"), g.get("required")),
                  ("instructions", txt(w.get("instructions")), txt(g.get("instructions"))),
                  ("option labels", labels(w), labels(g))]
        if w.get("max_allowed_characters") is not None:
            fields.append(("max_allowed_characters", w["max_allowed_characters"], g.get("max_allowed_characters")))
        diffs += ["question %d %s: spec %r, Etsy %r" % (n, name, a, b) for name, a, b in fields if a != b]
    return diffs


def money(v):
    if isinstance(v, dict) and v.get("divisor"):
        return round(v["amount"] / v["divisor"], 2)
    try:
        return round(float(v), 2)
    except (TypeError, ValueError):
        return None


def cmd_verify(lid, spec_path=None):
    """Read-only check of one listing on Etsy. Prints PASS/FAIL lines; exit 1 on any FAIL."""
    c, l = api("GET", "/listings/%s?includes=Images" % lid)
    if c != 200:
        die("getListing HTTP %s: %s" % (c, l.get("error")))
    c2, fl = api("GET", "/shops/%d/listings/%s/files" % (SHOP_ID, lid))
    files = (fl.get("results") or []) if c2 == 200 else None
    imgs = l.get("images") or []
    out = []
    def check(ok, what):
        out.append(ok); print(("PASS " if ok else "FAIL ") + what)
    print("Listing %s state=%s price=%s images=%d files=%s tags=%d" % (lid, l.get("state"), money(l.get("price")),
          len(imgs), len(files) if files is not None else "HTTP %s" % c2, len(l.get("tags") or [])))
    check(l.get("state") in ("draft", "active"), "state is draft or active (%s)" % l.get("state"))
    check(has_ai_note(l.get("description")), "AI note in the description")
    check(len(imgs) >= 5, "at least 5 images (%d)" % len(imgs))
    check(all((i.get("alt_text") or "").strip() for i in imgs), "alt text on every image")
    check(len(l.get("tags") or []) == 13, "13 tags (%d)" % len(l.get("tags") or []))
    if files is not None:
        names = [f.get("filename") or "" for f in files]
        check(bool(names) and all(n.lower().endswith(".pdf") for n in names), "digital files are PDFs %s" % names)
    else:
        check(False, "digital files readable (HTTP %s)" % c2)
    if spec_path:
        spec = json.load(open(spec_path))
        check(etsy_text(l.get("title")) == spec.get("title"), "title matches the spec")
        check(money(l.get("price")) == money(spec.get("price")), "price matches the spec (%s)" % money(spec.get("price")))
        want = sorted(t.lower() for t in spec.get("tags") or [])
        check(sorted(t.lower() for t in l.get("tags") or []) == want, "tags match the spec")
        check(len(imgs) == len(spec.get("images") or []), "image count matches the spec (%d)" % len(spec.get("images") or []))
        if files is not None:
            check(len(files) == len(spec.get("files") or []), "file count matches the spec (%d)" % len(spec.get("files") or []))
        if spec.get("personalization") is not None:        # 2026-12-22: one more check, read from Etsy
            probs = check_personalization(spec["personalization"])
            if probs:
                check(False, "personalization in the spec is valid: %s" % "; ".join(probs))
            else:
                want = personalization_body(spec["personalization"])["personalization_questions"]
                c3, pr = api("GET", "/listings/%s/personalization" % lid)
                if c3 != 200:
                    check(False, "personalization readable (HTTP %s)" % c3)
                else:
                    diffs = compare_personalization(want, pr.get("personalization_questions"))
                    check(not diffs, "personalization matches the spec (%d questions)" % len(want))
                    for d in diffs:
                        print("     " + d)
    print("VERIFY:", "PASS" if all(out) else "FAIL", "(%d of %d checks)" % (sum(out), len(out)))
    print("Open it on Etsy: https://www.etsy.com/your/shops/me/listing-editor/edit/%s" % lid)
    if not all(out):
        sys.exit(1)


# ---------- duplicate guard + ledger (2026-12-21) ----------
LEDGER = os.path.expanduser("~/.local/share/StarNet/workspaces/.etsy-drafts.jsonl")


def norm_title(t):
    return " ".join("".join(c.lower() if c.isalnum() else " " for c in (t or "")).split())


def spec_hash(spec):
    return hashlib.sha256(json.dumps({k: spec.get(k) for k in ("title", "description", "price", "tags")},
                                     sort_keys=True).encode()).hexdigest()[:16]


def shop_titles():
    """Every listing in the shop a new one could duplicate: [(id, state, title)]."""
    out = []
    for st in ("active", "draft", "inactive", "expired", "sold_out"):
        c, d = api("GET", "/shops/%d/listings?state=%s&limit=100" % (SHOP_ID, st))
        if c != 200:
            die("duplicate check could not read %s listings (HTTP %s) - nothing sent" % (st, c))
        out += [(r["listing_id"], st, r.get("title", "")) for r in d.get("results") or []]
    return out


def duplicate_of(title, listings):
    n = norm_title(title)
    for lid, st, t in listings:
        m = norm_title(t)
        if m == n or (len(n) > 40 and m[:40] == n[:40]):
            return lid, st, t
    return None


def ledger_rows():
    try:
        return [json.loads(l) for l in open(LEDGER) if l.strip()]
    except FileNotFoundError:
        return []


def ledger_add(row):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(dict(row, at=time.strftime("%Y-%m-%dT%H:%M:%S%z"))) + "\n")


def draft_or_die(lid):
    c, l = api("GET", "/listings/%s" % lid)
    if c != 200:
        die("getListing %s HTTP %s: %s" % (lid, c, l.get("error")))
    if int(l.get("shop_id") or 0) != SHOP_ID:
        die("listing %s is not in shop %s - refused" % (lid, SHOP_ID))
    if l.get("state") != "draft":
        die("listing %s is state=%r - this tool only changes DRAFTS; nothing sent" % (lid, l.get("state")))
    return l


def draft_or_live(lid, authorized=False):
    """A draft, or (2026-12-22) an ACTIVE listing when the owner authorized changing it (--owner-authorized)."""
    c, l = api("GET", "/listings/%s" % lid)
    if c != 200:
        die("getListing %s HTTP %s: %s" % (lid, c, l.get("error")))
    if int(l.get("shop_id") or 0) != SHOP_ID:
        die("listing %s is not in shop %s - refused" % (lid, SHOP_ID))
    if l.get("state") == "draft" or (l.get("state") == "active" and authorized):
        return l
    die("listing %s is state=%r - changing it needs a draft, or --owner-authorized for an active listing; nothing sent" % (lid, l.get("state")))


def too_many_images(lid, have, new):
    """2026-12-22: an ACTIVE listing's new images must fit beside its old ones (Etsy caps a listing at 20 images) so they
    can go up first; otherwise replace-assets used to fall through to the path that deletes the FILES first. Returns the
    refusal text, or None when they fit."""
    if have + new <= 20:
        return None
    return ("listing %s is ACTIVE with %d images and the spec has %d: together over Etsy's 20-image cap, so the new ones "
            "cannot go up first - refused, nothing sent (remove %d old images on etsy.com, then rerun)" % (
                lid, have, new, have + new - 20))


def upload_assets(lid, images, files, start_img=1, start_file=1):
    problems = []
    for rank, img in enumerate(images, start_img):
        fields = {"rank": rank}
        if img.get("alt_text"):
            fields["alt_text"] = img["alt_text"][:500]
        body, ct = multipart(fields, {"image": os.path.expanduser(img["path"])})
        c, r = api("POST", "/shops/%d/listings/%s/images" % (SHOP_ID, lid), body, {"Content-Type": ct})
        print("  image %d %s: HTTP %s %s" % (rank, os.path.basename(img["path"]), c, r.get("listing_image_id") or r.get("error")))
        if c not in (200, 201):
            problems.append("image " + img["path"])
    for rank, f in enumerate(files, start_file):
        path = os.path.expanduser(f)
        body, ct = multipart({"name": os.path.basename(path), "rank": rank}, {"file": path})
        c, r = api("POST", "/shops/%d/listings/%s/files" % (SHOP_ID, lid), body, {"Content-Type": ct})
        print("  file %d %s: HTTP %s %s" % (rank, os.path.basename(path), c, r.get("listing_file_id") or r.get("error")))
        if c not in (200, 201):
            problems.append("file " + f)
    return problems


def cmd_update(lid, spec_path, authorized=False):
    """DRAFTS: set title, description, tags from the spec (never state; price is untested here). Reads back.
    2026-12-22: an ACTIVE listing only with --owner-authorized - the same three fields, never price or state."""
    spec = json.load(open(spec_path))
    build_payload(spec)
    live = (draft_or_live(lid, True) if authorized else draft_or_die(lid)).get("state") == "active"
    form = {"title": spec["title"], "description": spec["description"], "tags": ",".join(spec.get("tags") or [])}
    c, r = api("PATCH", "/shops/%d/listings/%s" % (SHOP_ID, lid), urllib.parse.urlencode(form).encode(),
               {"Content-Type": "application/x-www-form-urlencoded"})
    if c != 200:
        die("updateListing HTTP %s: %s" % (c, r.get("error")))
    c, back = api("GET", "/listings/%s" % lid)
    # 2026-12-22: Etsy's read-back HTML-escapes text (an apostrophe comes back as &#39;) - unescape before comparing
    ok = back.get("state") == ("active" if live else "draft") and etsy_text(back.get("title")) == spec["title"] and \
        sorted(etsy_text(t).lower() for t in back.get("tags") or []) == sorted(t.lower() for t in spec.get("tags") or []) and \
        etsy_text(back.get("description")).strip() == spec["description"].strip()
    print("Updated %s %s: state=%s, title/description/tags %s" % ("LIVE listing" if live else "draft", lid, back.get("state"),
                                                                 "match the spec" if ok else "DIFFER"))
    row = {"op": "update", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec), "ok": ok}
    ledger_add(dict(row, live=True) if live else row)
    if not ok:
        sys.exit(1)


def cmd_resume(lid, spec_path):
    """DRAFTS only: upload the images/files beyond what Etsy already holds (after a part-failed draft run)."""
    spec = json.load(open(spec_path))
    _, images, files = build_payload(spec)
    draft_or_die(lid)
    c, l = api("GET", "/listings/%s?includes=Images" % lid)
    have_i = len(l.get("images") or [])
    c2, fl = api("GET", "/shops/%d/listings/%s/files" % (SHOP_ID, lid))
    have_f = len(fl.get("results") or []) if c2 == 200 else 0
    print("Draft %s holds %d/%d images and %d/%d files" % (lid, have_i, len(images), have_f, len(files)))
    problems = upload_assets(lid, images[have_i:], files[have_f:], have_i + 1, have_f + 1)
    if problems:
        die("still failing: %s" % problems)
    print("resume: complete")


def cmd_publish(lid, spec_path, authorized=False):
    """PUBLISH one listing (2026-12-21). Only with --owner-authorized (the owner's explicit yes for THIS listing), only a
    DRAFT in this shop, only after a full verify against the spec passes. Sends state=active and nothing else, then reads
    back and requires Etsy to report state=active. Etsy bills its normal listing fee to the shop."""
    if not authorized:
        die("publish needs --owner-authorized (the owner's explicit yes for this listing) - nothing sent")
    draft_or_die(lid)
    r = __import__("subprocess").run([sys.executable, "-I", os.path.abspath(__file__), "verify", str(lid), spec_path],
                                     capture_output=True, text=True, timeout=300)
    print(r.stdout.strip().splitlines()[-2] if r.stdout.strip() else r.stderr[-300:])
    if r.returncode != 0 or "VERIFY: PASS" not in r.stdout:
        die("verify did not pass - not publishing")
    c, resp = api("PATCH", "/shops/%d/listings/%s" % (SHOP_ID, lid), urllib.parse.urlencode({"state": "active"}).encode(),
                  {"Content-Type": "application/x-www-form-urlencoded"})
    if c != 200:
        die("publish (updateListing state=active) HTTP %s: %s" % (c, resp.get("error")))
    c, back = api("GET", "/listings/%s" % lid)
    ledger_add({"op": "publish", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "state_after": back.get("state")})
    print("Etsy reports listing %s state=%s" % (lid, back.get("state")))
    print("Public URL:", back.get("url"))
    if back.get("state") != "active":
        sys.exit(1)


def cmd_replace_assets(lid, spec_path, authorized=False):
    """Drafts, or ACTIVE listings with --owner-authorized (2026-12-22): swap ALL images and digital files for the spec's —
    upload the new ones first, then delete the old ones, then read back. Used to apply an approved redesign to the same
    draft instead of making a second listing. Endpoints per Etsy's spec: deleteListingImage
    DELETE /shops/{shop}/listings/{id}/images/{image_id}, deleteListingFile DELETE /shops/{shop}/listings/{id}/files/{file_id}."""
    spec = json.load(open(spec_path))
    _, images, files = build_payload(spec)
    live = draft_or_live(lid, authorized).get("state") == "active"
    c, l = api("GET", "/listings/%s?includes=Images" % lid)
    old_i = [i["listing_image_id"] for i in l.get("images") or []]
    c2, fl = api("GET", "/shops/%d/listings/%s/files" % (SHOP_ID, lid))
    old_f = [f["listing_file_id"] for f in (fl.get("results") or [])] if c2 == 200 else []
    refusal = too_many_images(lid, len(old_i), len(images)) if live else None
    if refusal:   # 2026-12-22: before this, such a live swap fell through to the delete-files-first path below
        die(refusal)
    if live and len(images) + len(old_i) <= 20 and files and old_f:
        # an ACTIVE listing is never left without its files: images go up first, then each old file is swapped for a new one
        # one at a time. 2026-12-22 fix: the new file goes up BEFORE the old one is deleted (a 1-file listing used to drop to
        # 0 files for a moment); only at Etsy's 5-file cap is one old file deleted first, and then 4 stay.
        problems = upload_assets(lid, images, [])
        if problems:
            die("new image uploads failed %s - old assets left in place" % problems)
        for iid in old_i:
            c, r = api("DELETE", "/shops/%d/listings/%s/images/%s" % (SHOP_ID, lid, iid)); print("  delete image %s: HTTP %s" % (iid, c))
        have = len(old_f)   # files on the listing right now
        for k, f in enumerate(files):
            old = old_f[k] if k < len(old_f) else None
            first = old is not None and have >= 5
            if first:
                c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, old)); print("  delete file %s: HTTP %s" % (old, c))
                if 200 <= c < 300:
                    have -= 1
            p_ = upload_assets(lid, [], [f], start_file=k + 1)
            if p_ and first:
                die("file upload failed %s after deleting old file %s - rerun replace-assets to finish (listing keeps %d files)" % (
                    p_, old, len(old_f) - 1))
            if p_:
                die("file upload failed %s - old file %s left in place; rerun replace-assets to finish (listing keeps %d files)" % (
                    p_, old if old is not None else "-", have))
            have += 1
            if old is not None and not first:
                c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, old)); print("  delete file %s: HTTP %s" % (old, c))
                if 200 <= c < 300:
                    have -= 1
        for fid in old_f[len(files):]:
            c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, fid)); print("  delete file %s: HTTP %s" % (fid, c))
        ledger_add({"op": "replace-assets", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec), "live": True})
        print("replace-assets done (live listing); run: etsy_draft.py verify %s %s" % (lid, spec_path))
        return
    if len(images) + len(old_i) > 20 or len(files) + len(old_f) > 5:
        # Etsy caps a listing at 20 images / 5 files: delete first when both sets do not fit together
        for fid in old_f:
            c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, fid)); print("  delete file %s: HTTP %s" % (fid, c))
        old_f = []
    problems = upload_assets(lid, images, files)
    if problems:
        die("new uploads failed %s - old assets left in place" % problems)
    for iid in old_i:
        c, r = api("DELETE", "/shops/%d/listings/%s/images/%s" % (SHOP_ID, lid, iid)); print("  delete image %s: HTTP %s" % (iid, c))
    for fid in old_f:
        c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, fid)); print("  delete file %s: HTTP %s" % (fid, c))
    ledger_add({"op": "replace-assets", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec)})
    print("replace-assets done; run: etsy_draft.py verify %s %s" % (lid, spec_path))


# ---------- personalize + live-update (2026-12-22) ----------
def listing_id_or_die(lid):
    if not str(lid).isdigit():
        die("LISTING_ID must be the number from the listing's address, got %r - nothing sent" % lid)


def spec_personalization(spec):
    """The spec's personalization questions, or die with every problem (nothing sent). Other listing fields may be there
    too (a full listing spec); only the personalization is used."""
    if FORBIDDEN & set(spec):
        die("refused: %s - a spec never sets state; nothing sent" % sorted(FORBIDDEN & set(spec)))
    extra = set(spec) - ALLOWED - SPEC_EXTRA
    if extra:
        die("unknown fields %s (allowed: %s)" % (sorted(extra), sorted(ALLOWED | SPEC_EXTRA)))
    if spec.get("personalization") is None:
        die('the spec has no "personalization" questions - nothing to send')
    probs = check_personalization(spec["personalization"])
    if probs:
        die("personalization not valid (nothing sent):\n  - " + "\n  - ".join(probs))
    return spec["personalization"]


def save_personalization_backup(lid, data):
    """Etsy's current questions (the GET reply as received) -> PERS_BACKUPS/<listing_id>-<UTC time>.json. Never overwrites;
    read back before anything is sent. Returns the path."""
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    try:
        os.makedirs(PERS_BACKUPS, exist_ok=True)
        path, n = os.path.join(PERS_BACKUPS, "%s-%s.json" % (lid, stamp)), 1
        while True:
            try:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                break
            except FileExistsError:
                n += 1
                path = os.path.join(PERS_BACKUPS, "%s-%s-%d.json" % (lid, stamp, n))
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        with open(path) as f:
            same = json.load(f) == data
    except (OSError, ValueError) as e:
        die("could not save the personalization backup (%s) - nothing sent" % e)
    if not same:
        die("the personalization backup %s did not read back the same - nothing sent" % path)
    return path


def cmd_personalize(lid, spec_path, authorized=False, dry=False):
    """Set a listing's personalization questions from the spec. Etsy's POST REPLACES every question, so the current ones
    are read and saved to PERS_BACKUPS first; then POST (JSON), then read back and compare in order. Drafts, or an ACTIVE
    listing with --owner-authorized. --dry-run prints the exact JSON body and calls nothing at all."""
    listing_id_or_die(lid)
    spec = json.load(open(spec_path))
    qs = spec_personalization(spec)
    body = personalization_body(qs)
    path = "/shops/%d/listings/%s/personalization" % (SHOP_ID, lid)
    print("Personalization for listing %s: %d questions, all checks passed" % (lid, len(qs)))
    if dry:
        print("POST %s%s  Content-Type: application/json  body:" % (API, path))
        print(json_text(body))
        print("dry run — nothing sent to Etsy")
        return
    l = draft_or_live(lid, authorized)
    live = l.get("state") == "active"
    print("Listing %s state=%s%s" % (lid, l.get("state"), " (LIVE, owner-authorized)" if live else ""))
    c, cur = api("GET", "/listings/%s/personalization" % lid)
    if c != 200:
        die("could not read the current personalization (HTTP %s: %s) - nothing sent (the POST replaces it, so the backup "
            "comes first)" % (c, cur.get("error")))
    backup = save_personalization_backup(lid, cur)
    print("Saved the current personalization (%d questions) to %s" % (len(cur.get("personalization_questions") or []), backup))
    c, r = api_json("POST", path, body)
    print("POST %s: HTTP %s" % (path, c))
    if c not in (200, 201):
        die("updateListingPersonalization HTTP %s: %s - the old questions are saved in %s" % (c, r.get("error"), backup))
    c, back = api("GET", "/listings/%s/personalization" % lid)
    diffs = compare_personalization(body["personalization_questions"], back.get("personalization_questions")) if c == 200 \
        else ["read-back HTTP %s: %s" % (c, back.get("error"))]
    print("Personalization read-back: %s" % ("MISMATCH" if diffs else "OK - %d questions match the spec" % len(qs)))
    for d in diffs:
        print("  - " + d)
    row = {"op": "personalize", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec),
           "questions": len(qs), "backup": backup, "ok": not diffs}
    ledger_add(dict(row, live=True) if live else row)
    if diffs:
        sys.exit(1)


def live_precheck(lid, n_images):
    """live-update step (a), read-only and verify-style: refuses a listing that is not a draft/active one of this shop,
    whose images or files cannot be read, or that is ACTIVE and has no room for the new images beside the old ones."""
    l = draft_or_live(lid, True)
    c, li = api("GET", "/listings/%s?includes=Images" % lid)
    c2, fl = api("GET", "/shops/%d/listings/%s/files" % (SHOP_ID, lid))
    if c != 200 or c2 != 200:
        die("pre-check could not read the listing's images/files (HTTP %s/%s) - nothing sent" % (c, c2))
    imgs, files = li.get("images") or [], fl.get("results") or []
    print("Listing %s state=%s price=%s images=%d files=%d tags=%d" % (lid, l.get("state"), money(l.get("price")), len(imgs),
          len(files), len(l.get("tags") or [])))
    refusal = too_many_images(lid, len(imgs), n_images) if l.get("state") == "active" else None
    if refusal:
        die(refusal)
    print("pre-check OK (state=%s, shop %s)" % (l.get("state"), SHOP_ID))
    return l


LIVE_STEPS = ("(a) pre-check", "(b) personalize", "(c) update text", "(d) replace-assets", "(e) verify")


def cmd_live_update(lid, spec_path, authorized=False, dry=False):
    """Apply one spec to a listing, in order: (a) pre-check, (b) personalize (only when the spec has "personalization"),
    (c) update title/description/tags, (d) replace-assets, (e) verify against the spec. Needs --owner-authorized, also for
    --dry-run. Stops at the first failure and says which steps were already done. --dry-run runs every check on the spec
    and prints the planned calls without calling anything."""
    if not authorized:
        die("live-update needs --owner-authorized (the owner's explicit yes for this listing) - nothing sent")
    listing_id_or_die(lid)
    spec = json.load(open(spec_path))
    _, images, files = build_payload(spec)         # listing fields, files on disk, house rules, personalization
    has_p = spec.get("personalization") is not None
    steps = [s for s in LIVE_STEPS if has_p or not s.startswith("(b)")]
    if dry:
        sh = "/shops/%d/listings/%s" % (SHOP_ID, lid)
        print("live-update plan for listing %s - every check passed; calls in order:" % lid)
        print("  (a) pre-check: GET /listings/%s, GET /listings/%s?includes=Images, GET %s/files - refuse unless a draft or an "
              "active listing of shop %d; an active one must fit its old images + %d new within 20" % (
                  lid, lid, sh, SHOP_ID, len(images)))
        if has_p:
            print("  (b) personalize: GET /listings/%s/personalization -> backup in %s, POST %s/personalization (JSON below; "
                  "replaces every question), GET read-back" % (lid, PERS_BACKUPS, sh))
        else:
            print('  (b) personalize: skipped - the spec has no "personalization"')
        print("  (c) update text: PATCH %s (form: title, description, %d tags; never price or state), GET read-back" % (
            sh, len(spec.get("tags") or [])))
        print("  (d) replace-assets: POST %s/images x%d, then DELETE each old image; then per file (x%d): POST %s/files, then "
              "DELETE the old file it replaces (only at Etsy's 5-file cap does one old file go first)" % (
                  sh, len(images), len(files), sh))
        print("  (e) verify: GET /listings/%s?includes=Images, GET %s/files%s - compare with the spec" % (
            lid, sh, ", GET /listings/%s/personalization" % lid if has_p else ""))
        if has_p:
            print("Personalization body (exact JSON of step b):")
            print(json_text(personalization_body(spec["personalization"])))
        print("dry run — nothing sent to Etsy")
        return
    done, info = [], {}
    row = {"op": "live-update", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec)}

    def run(step, fn):
        print("== live-update %s" % step, flush=True)
        try:
            fn()
            done.append(step)
            return
        except SystemExit as e:
            if e.code in (None, 0):
                done.append(step)
                return
            if isinstance(e.code, str):
                print(e.code, file=sys.stderr)
        except Exception as e:   # an unexpected reply is a failure too: stop, never carry on
            print("etsy_draft: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        r = dict(row, ok=False, stopped_at=step, done=list(done))
        ledger_add(dict(r, live=True) if info.get("live") else r)
        die("live-update STOPPED at %s; already done: %s; not done: %s" % (
            step, ", ".join(done) or "nothing", ", ".join(s for s in steps if s not in done)))

    run("(a) pre-check", lambda: info.update(live=live_precheck(lid, len(images)).get("state") == "active"))
    if has_p:
        run("(b) personalize", lambda: cmd_personalize(lid, spec_path, authorized=True))
    run("(c) update text", lambda: cmd_update(lid, spec_path, authorized=True))
    run("(d) replace-assets", lambda: cmd_replace_assets(lid, spec_path, authorized=True))
    run("(e) verify", lambda: cmd_verify(lid, spec_path))
    r = dict(row, ok=True, done=done)
    ledger_add(dict(r, live=True) if info.get("live") else r)
    print("live-update: all %d steps done for listing %s (%s)" % (len(done), lid, ", ".join(done)))


def cmd_draft(spec_path, dry=False, allow_dup=False):
    spec = json.load(open(spec_path))
    form, images, files = build_payload(spec)
    h = spec_hash(spec)
    prior = [r for r in ledger_rows() if r.get("op") == "create" and r.get("spec_hash") == h]
    if prior and not allow_dup:
        die("this exact spec already made draft %s on %s - use `update` or `resume`, not a second draft" % (
            prior[-1].get("listing_id"), prior[-1].get("at")))
    dup = duplicate_of(spec["title"], shop_titles())
    if dup and not allow_dup:
        die("a listing with this title already exists: %s (%s) %r - nothing sent" % dup)
    print("Duplicate check: no shop listing has this title; no earlier draft from this spec")
    print("Draft payload:", json.dumps({k: (v[:60] + "…" if len(v) > 60 else v) for k, v in form.items()}))
    print("Images: %d, digital files: %d" % (len(images), len(files)))
    if spec.get("personalization") is not None:   # 2026-12-22: not part of createDraftListing - its own call
        print("Personalization: %d questions - not sent by draft; once the draft exists run: etsy_draft.py personalize "
              "LISTING_ID %s" % (len(spec["personalization"]), spec_path))
    if dry:
        print("dry run — nothing sent to Etsy"); return
    code, l = api("POST", "/shops/%d/listings" % SHOP_ID, urllib.parse.urlencode(form).encode(),
                  {"Content-Type": "application/x-www-form-urlencoded"})
    if code != 201:
        die("createDraftListing HTTP %s: %s" % (code, l.get("error")))
    lid = l["listing_id"]
    if l.get("state") != "draft":
        die("STOP: Etsy reports listing %s state=%r, not draft — check it on etsy.com now" % (lid, l.get("state")))
    print("Draft created: listing %s (state=draft)" % lid)
    ledger_add({"op": "create", "listing_id": lid, "spec": os.path.abspath(spec_path), "spec_hash": h})
    problems = upload_assets(lid, images, files)
    c, back = api("GET", "/listings/%s?includes=Images" % lid)
    if c == 200:
        print("Read back: state=%s title=%r price=%s tags=%d images=%d" % (
            back.get("state"), back.get("title", "")[:60], back.get("price"), len(back.get("tags") or []),
            len(back.get("images") or [])))
    print("Open it on Etsy: https://www.etsy.com/your/shops/me/listing-editor/edit/%s" % lid)
    if problems:
        die("draft %s made, but these uploads failed: %s - finish with: etsy_draft.py resume %s %s" % (
            lid, problems, lid, spec_path))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); sys.exit(0)
    if a[0] == "login":
        port = int(a[a.index("--port") + 1]) if "--port" in a else 3003
        tmo = int(a[a.index("--timeout") + 1]) if "--timeout" in a else 900
        cmd_login(port, tmo)
    elif a[0] == "finish" and len(a) > 1:
        cmd_finish(a[1])
    elif a[0] == "status":
        cmd_status()
    elif a[0] == "verify" and len(a) > 1:
        cmd_verify(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == "draft" and len(a) > 1:
        cmd_draft(a[1], dry="--dry-run" in a, allow_dup="--allow-duplicate" in a)
    elif a[0] == "update" and len(a) > 2:
        cmd_update(a[1], a[2], authorized="--owner-authorized" in a)
    elif a[0] == "resume" and len(a) > 2:
        cmd_resume(a[1], a[2])
    elif a[0] == "publish" and len(a) > 2:
        cmd_publish(a[1], a[2], authorized="--owner-authorized" in a)
    elif a[0] == "replace-assets" and len(a) > 2:
        cmd_replace_assets(a[1], a[2], authorized="--owner-authorized" in a)
    elif a[0] == "personalize" and len(a) > 2:
        cmd_personalize(a[1], a[2], authorized="--owner-authorized" in a, dry="--dry-run" in a)
    elif a[0] == "live-update" and len(a) > 2:
        cmd_live_update(a[1], a[2], authorized="--owner-authorized" in a, dry="--dry-run" in a)
    else:
        die("unknown command; see --help")
