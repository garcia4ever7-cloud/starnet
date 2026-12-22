#!/usr/bin/env python3
"""Etsy listing SYNC for LiteDesignz — READ ONLY (GET requests only; never writes to Etsy).

Copies the shop and its listings into StarNet's workspace so agents and the owner can read them without calling Etsy:
  ~/.local/share/StarNet/workspaces/agent/etsy-shop/
    listings.json   full snapshot (shop + every listing + its images), rewritten atomically each run
    listings.md     short readable summary (one block per listing)
    (listings.json + listings.md are mirrored to W/publisher/etsy-shop/ — agents read only their own workspace)
    changes.jsonl   one row per run that found a change: new / gone / field changed (old -> new)
    sync.log        one line per run (time, counts, ok/error)

Active listings use only the app key (StarNet saved key ETSY_API_KEY). If the owner has signed in with
scripts/etsy_draft.py login (saved key "Etsy OAuth"), draft / inactive / expired / sold-out listings are synced too.
Field names were read live from Etsy on 2026-12-13 (getShop, getListingsByShop, getListingImagesByListingId).
Usage: python3 -I scripts/etsy_sync.py [--quiet]
"""
import hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I drops the script dir; we import our own module
import etsy_draft as ed   # noqa: E402  (key/token helpers; nothing in it runs on import)

OUT = os.path.join(ed.WS, "agent", "etsy-shop")
# Agents can read only their own workspace, so the readable files are mirrored to the ones that use them.
MIRRORS = [os.path.join(ed.WS, a, "etsy-shop") for a in ("publisher", "scout", "webdesigner", "qceditor")]
# The team docs (docs/litedesignz/) are copied into each Etsy agent's workspace on every sync, so agents read a fresh copy.
TEAM_DOCS = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "litedesignz", n)
             for n in ("TEAM-SYNC.md", "ADD-A-LISTING.md", "FLOWERS.md",   # FLOWERS.md 12-22: never the same flowers across listings
                       "SLIDESHOW-THEMES.md")]   # 12-22: custom slideshow orders in any of the 6 themes (gom_order.py)
TEAM_AGENTS = ("agent", "publisher", "scout", "webdesigner", "qceditor", "harvest", "storywriter", "copywriter")
API = ed.API
TRACK = ("title", "state", "price", "quantity", "tags", "views", "num_favorers", "description_sha", "image_count",
         "last_modified_timestamp", "is_private", "should_auto_renew", "shop_section_id", "taxonomy_id")
OAUTH_STATES = ("draft", "inactive", "expired", "sold_out")


def get(path, bearer=None):
    h = {"x-api-key": ed.app_key(), "User-Agent": "starnet-etsy-sync"}
    if bearer:
        h["Authorization"] = "Bearer " + bearer
    code, d = ed.http("GET", API + path, h, timeout=60)
    if code != 200:
        raise RuntimeError("GET %s -> HTTP %s: %s" % (path.split("?")[0], code, d.get("error")))
    return d


def pages(path, bearer=None):
    out, offset = [], 0
    while True:
        sep = "&" if "?" in path else "?"
        d = get("%s%slimit=100&offset=%d" % (path, sep, offset), bearer)
        out += d.get("results", [])
        offset += 100
        if offset >= d.get("count", 0) or not d.get("results"):
            return out


def slim(l, images):
    p = l.get("price") or {}
    return {
        "listing_id": l["listing_id"], "state": l.get("state"), "title": l.get("title"),
        "price": round(p.get("amount", 0) / (p.get("divisor") or 100), 2), "currency": p.get("currency_code"),
        "quantity": l.get("quantity"), "listing_type": l.get("listing_type"), "tags": l.get("tags") or [],
        "views": l.get("views"), "num_favorers": l.get("num_favorers"), "url": l.get("url"),
        "taxonomy_id": l.get("taxonomy_id"), "shop_section_id": l.get("shop_section_id"),
        "is_private": l.get("is_private"), "should_auto_renew": l.get("should_auto_renew"),
        "who_made": l.get("who_made"), "when_made": l.get("when_made"),
        "created_timestamp": l.get("created_timestamp"), "last_modified_timestamp": l.get("last_modified_timestamp"),
        "ending_timestamp": l.get("ending_timestamp"),
        "description": l.get("description") or "",
        "description_sha": hashlib.sha256((l.get("description") or "").encode()).hexdigest()[:16],
        "image_count": len(images),
        "images": [{"listing_image_id": i.get("listing_image_id"), "rank": i.get("rank"),
                    "url_fullxfull": i.get("url_fullxfull"), "alt_text": i.get("alt_text")} for i in images],
    }


def diff(old, new):
    o = {l["listing_id"]: l for l in old.get("listings", [])}
    n = {l["listing_id"]: l for l in new["listings"]}
    ch = []
    for lid in n.keys() - o.keys():
        ch.append({"listing_id": lid, "change": "new", "title": n[lid]["title"], "state": n[lid]["state"]})
    for lid in o.keys() - n.keys():
        ch.append({"listing_id": lid, "change": "gone", "title": o[lid]["title"], "was_state": o[lid]["state"]})
    for lid in n.keys() & o.keys():
        for f in TRACK:
            if f != "last_modified_timestamp" and o[lid].get(f) != n[lid].get(f):
                ch.append({"listing_id": lid, "change": f, "old": o[lid].get(f), "new": n[lid].get(f)})
    for f in ("listing_active_count", "transaction_sold_count", "review_count", "num_favorers"):
        if old.get("shop", {}).get(f) != new["shop"].get(f) and old.get("shop"):
            ch.append({"shop": True, "change": f, "old": old["shop"].get(f), "new": new["shop"].get(f)})
    return ch


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def summary_md(snap):
    s = snap["shop"]
    lines = ["# LiteDesignz on Etsy — synced %s" % snap["synced_at_local"], "",
             "Read-only copy made by `scripts/etsy_sync.py`. Etsy is the source of truth; do not edit this file.", "",
             "Shop: %s (id %s) — active %s, sold %s, reviews %s (avg %s), favourites %s" % (
                 s["shop_name"], s["shop_id"], s["listing_active_count"], s["transaction_sold_count"],
                 s["review_count"], s["review_average"], s["num_favorers"]),
             "States synced: %s" % ", ".join(snap["states_synced"]), ""]
    for l in snap["listings"]:
        lines += ["## %s — %s" % (l["listing_id"], l["title"]),
                  "- state %s | $%.2f %s | qty %s | %s | views %s | favourites %s | images %s" % (
                      l["state"], l["price"], l["currency"], l["quantity"], l["listing_type"], l["views"],
                      l["num_favorers"], l["image_count"]),
                  "- tags (%d): %s" % (len(l["tags"]), ", ".join(l["tags"])),
                  "- %s" % (l["url"] or ""), ""]
    return "\n".join(lines)


def main(quiet=False):
    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    log = open(os.path.join(OUT, "sync.log"), "a")
    try:
        shop = get("/shops/%d" % ed.SHOP_ID)
        raw = [(l, "active") for l in pages("/shops/%d/listings/active" % ed.SHOP_ID)]
        states = ["active"]
        note = ""
        if ed.saved_key(ed.TOKEN_ENV):
            try:
                tok = ed.access_token()
                for st in OAUTH_STATES:
                    raw += [(l, st) for l in pages("/shops/%d/listings?state=%s" % (ed.SHOP_ID, st), tok)]
                    states.append(st)
            except (SystemExit, RuntimeError) as e:
                note = " (signed-in states skipped: %s)" % e
        else:
            note = " (only active listings: not signed in to Etsy — scripts/etsy_draft.py login adds drafts etc.)"
        listings = []
        for l, _ in raw:
            imgs = get("/listings/%s/images" % l["listing_id"]).get("results", [])
            listings.append(slim(l, sorted(imgs, key=lambda i: i.get("rank") or 0)))
        snap = {"synced_at": int(time.time()), "synced_at_local": stamp, "states_synced": states,
                "shop": {k: shop.get(k) for k in ("shop_id", "shop_name", "url", "listing_active_count",
                                                  "digital_listing_count", "transaction_sold_count", "review_count",
                                                  "review_average", "num_favorers", "currency_code")},
                "listings": sorted(listings, key=lambda l: l["listing_id"])}
        jpath = os.path.join(OUT, "listings.json")
        try:
            old = json.load(open(jpath))
        except (FileNotFoundError, ValueError):
            old = {}
        changes = diff(old, snap) if old else []
        if changes:
            with open(os.path.join(OUT, "changes.jsonl"), "a") as f:
                for c in changes:
                    f.write(json.dumps(dict(c, at=stamp)) + "\n")
        write_atomic(jpath, json.dumps(snap, indent=1))
        write_atomic(os.path.join(OUT, "listings.md"), summary_md(snap))
        for m in MIRRORS:
            os.makedirs(m, exist_ok=True)
            write_atomic(os.path.join(m, "listings.json"), json.dumps(snap, indent=1))
            write_atomic(os.path.join(m, "listings.md"), summary_md(snap))
        for a in TEAM_AGENTS:
            d = os.path.join(ed.WS, a, "litedesignz")
            os.makedirs(d, exist_ok=True)
            for src in TEAM_DOCS:
                if os.path.isfile(src):
                    write_atomic(os.path.join(d, os.path.basename(src)), open(src).read())
        msg = "%s ok listings=%d states=%s changes=%s%s" % (stamp, len(listings), "+".join(states),
                                                            "first-run" if not old else len(changes), note)
        log.write(msg + "\n")
        if not quiet:
            print(msg)
            for c in changes:
                print("  change:", json.dumps(c)[:200])
            print("Written to", OUT)
    except (RuntimeError, SystemExit, urllib.error.URLError, OSError) as e:
        log.write("%s ERROR %s\n" % (stamp, e))
        sys.exit("etsy_sync: %s (previous snapshot left unchanged)" % e)


def refresh_inventory(quiet=False):
    """2026-12-21: keep the occasion x type inventory (scripts/litedesignz_inventory.py) as fresh as this sync. Read-only;
    a failure here never fails the listing sync."""
    try:
        import subprocess
        r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "litedesignz_inventory.py")],
                           capture_output=True, text=True, timeout=300)
        if not quiet:
            print("inventory:", "ok" if r.returncode == 0 else "FAILED %s" % (r.stderr or r.stdout)[-200:])
    except Exception as e:  # noqa: BLE001
        if not quiet:
            print("inventory: skipped (%s)" % e)


if __name__ == "__main__":
    main(quiet="--quiet" in sys.argv)
    refresh_inventory(quiet="--quiet" in sys.argv)
