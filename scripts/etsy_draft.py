#!/usr/bin/env python3
"""Etsy listing DRAFTS for LiteDesignz — OAuth 2.0 (PKCE) + createDraftListing + image/file upload.

DRAFTS by default. `publish` (2026-12-21) activates ONE listing only with --owner-authorized after a passing verify;
every other command refuses non-drafts and specs carrying a 'state' field. Publishing stays the owner's tap on etsy.com.

Shapes come from Etsy's published spec (https://www.etsy.com/openapi/generated/oas/3.0.0.json, read 2026-12-13):
  authorize  https://www.etsy.com/oauth/connect      token  https://openapi.etsy.com/v3/public/oauth/token
  createDraftListing POST /v3/application/shops/{shop_id}/listings   (form; required quantity,title,description,
     price,who_made,when_made,taxonomy_id; scope listings_w)
  uploadListingImage POST .../listings/{id}/images (multipart 'image')   uploadListingFile POST .../listings/{id}/files
     (multipart 'file' + 'name')   getMe GET /v3/application/users/me (scope shops_r)

Keys: app key = StarNet saved key ETSY_API_KEY ("keystring:shared_secret"). The OAuth token is saved through StarNet's
own route (POST /api/servicekeys) as the saved key "Etsy OAuth" (ETSY_OAUTH_API_KEY), one line of compact JSON,
refreshed automatically. Nothing here prints a key or token.

Usage (python3 -I scripts/etsy_draft.py ...):
  login [--port 3003] [--timeout 900]   print the Etsy sign-in link, catch the redirect, save the token
  finish "<redirected URL>"             fallback: paste the address the browser ended on (same login session)
  status                                read-only: refresh if due, who am I, shop, draft count
  draft SPEC.json [--dry-run]           create ONE draft listing, upload its images and digital files
  verify LISTING_ID [SPEC.json]         read-only: check a draft/listing on Etsy against the house rules and the spec
  update LISTING_ID SPEC.json           DRAFTS only: set title, description, tags from the spec; read back (2026-12-21)
  resume LISTING_ID SPEC.json           DRAFTS only: upload the images/files a failed run did not finish (2026-12-21)
  publish LISTING_ID SPEC.json --owner-authorized   ONE draft -> active, only with the owner's explicit yes; verify first
  replace-assets LISTING_ID SPEC.json [--owner-authorized]   swap all images + files for the spec's (drafts; ACTIVE listings
                                         only with --owner-authorized: images first, then files swapped one at a time)
  Duplicate guard (draft): refuses when any shop listing (active/draft/inactive/expired/sold out) has the same title,
  or the same spec already made a draft (ledger W/.etsy-drafts.jsonl). --allow-duplicate overrides, on purpose only.
House rules (LiteDesignz, 2026-12-15; checked before anything is sent): AI note in the description, alt text on every
image, digital files are PDFs (no ZIPs) of 20 MB or less, tags 20 characters or less, title 140 or less.
SPEC.json: {"title","description","price","tags":[..],"images":[path | {"path","alt_text"}],"files":[path],
            optional "quantity","taxonomy_id","who_made","when_made","is_supply","type","materials",
            "shop_section_id","should_auto_renew","is_taxable","is_customizable","return_policy_id"}
Defaults copy the live LiteDesignz listing 4635920575 (digital download, i_did, 2020_2026, taxonomy 12486, qty 999).
"""
import base64, hashlib, json, mimetypes, os, secrets, socket, sys, threading, time, uuid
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


# ---------- OAuth login (PKCE S256) ----------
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
    extra = set(spec) - ALLOWED - {"images", "files"}
    if extra:
        die("unknown fields %s (allowed: %s)" % (sorted(extra), sorted(ALLOWED | {"images", "files"})))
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
        check(l.get("title") == spec.get("title"), "title matches the spec")
        check(money(l.get("price")) == money(spec.get("price")), "price matches the spec (%s)" % money(spec.get("price")))
        want = sorted(t.lower() for t in spec.get("tags") or [])
        check(sorted(t.lower() for t in l.get("tags") or []) == want, "tags match the spec")
        check(len(imgs) == len(spec.get("images") or []), "image count matches the spec (%d)" % len(spec.get("images") or []))
        if files is not None:
            check(len(files) == len(spec.get("files") or []), "file count matches the spec (%d)" % len(spec.get("files") or []))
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


def cmd_update(lid, spec_path):
    """DRAFTS only: set title, description, tags from the spec (never state; price is untested here). Reads back."""
    spec = json.load(open(spec_path))
    build_payload(spec)
    draft_or_die(lid)
    form = {"title": spec["title"], "description": spec["description"], "tags": ",".join(spec.get("tags") or [])}
    c, r = api("PATCH", "/shops/%d/listings/%s" % (SHOP_ID, lid), urllib.parse.urlencode(form).encode(),
               {"Content-Type": "application/x-www-form-urlencoded"})
    if c != 200:
        die("updateListing HTTP %s: %s" % (c, r.get("error")))
    c, back = api("GET", "/listings/%s" % lid)
    ok = back.get("state") == "draft" and back.get("title") == spec["title"] and \
        sorted(t.lower() for t in back.get("tags") or []) == sorted(t.lower() for t in spec.get("tags") or []) and \
        (back.get("description") or "").strip() == spec["description"].strip()
    print("Updated draft %s: state=%s, title/description/tags %s" % (lid, back.get("state"), "match the spec" if ok else "DIFFER"))
    ledger_add({"op": "update", "listing_id": int(lid), "spec": os.path.abspath(spec_path), "spec_hash": spec_hash(spec), "ok": ok})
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
    if live and len(images) + len(old_i) <= 20 and files and old_f:
        # an ACTIVE listing is never left without its files: images go up first, then each old file is swapped for a new one
        # one at a time (Etsy caps a listing at 5 files), so a buyer always has at least len(old)-1 files to download
        problems = upload_assets(lid, images, [])
        if problems:
            die("new image uploads failed %s - old assets left in place" % problems)
        for iid in old_i:
            c, r = api("DELETE", "/shops/%d/listings/%s/images/%s" % (SHOP_ID, lid, iid)); print("  delete image %s: HTTP %s" % (iid, c))
        for k, f in enumerate(files):
            if k < len(old_f):
                c, r = api("DELETE", "/shops/%d/listings/%s/files/%s" % (SHOP_ID, lid, old_f[k])); print("  delete file %s: HTTP %s" % (old_f[k], c))
            p_ = upload_assets(lid, [], [f], start_file=k + 1)
            if p_:
                die("file upload failed %s after deleting old file %s - rerun replace-assets to finish (listing keeps %d files)" % (
                    p_, old_f[k] if k < len(old_f) else "-", len(old_f) - 1))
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
        cmd_update(a[1], a[2])
    elif a[0] == "resume" and len(a) > 2:
        cmd_resume(a[1], a[2])
    elif a[0] == "publish" and len(a) > 2:
        cmd_publish(a[1], a[2], authorized="--owner-authorized" in a)
    elif a[0] == "replace-assets" and len(a) > 2:
        cmd_replace_assets(a[1], a[2], authorized="--owner-authorized" in a)
    else:
        die("unknown command; see --help")
