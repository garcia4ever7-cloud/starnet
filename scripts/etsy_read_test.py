#!/usr/bin/env python3
"""Read-only Etsy test for LiteDesignz. GET requests only; never writes to Etsy.
Reads ETSY_API_KEY ("keystring:shared_secret") from StarNet's servicekeys.json, never prints it.
Usage: python3 -I etsy_read_test.py [shop_name]   (default LiteDesignz)
"""
import json, os, subprocess, sys, urllib.request, urllib.parse

shop = sys.argv[1] if len(sys.argv) > 1 else "LiteDesignz"
paths = [os.path.expanduser("~/.local/share/StarNet/workspaces/connectors/servicekeys.json")]
key = None
for p in paths:
    try:
        for k in json.load(open(p)).get("keys", []):
            if k.get("envVar") == "ETSY_API_KEY" and k.get("key"):
                key = str(k["key"]).strip()
            elif k.get("envVar") == "ETSY_API_KEY" and k.get("ref"):
                print("Etsy key is a 1Password reference; this test reads only pasted keys.")
    except Exception:
        pass
if not key:
    sys.exit("No ETSY_API_KEY found in StarNet's saved keys.")
if ":" not in key:
    print("Note: key has no ':shared_secret' part; Etsy now expects keystring:shared_secret.")

def get(path, **q):
    url = "https://openapi.etsy.com/v3/application" + path + ("?" + urllib.parse.urlencode(q) if q else "")
    req = urllib.request.Request(url, headers={"x-api-key": key, "User-Agent": "starnet-etsy-read-test"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Etsy said HTTP {e.code}: {e.read().decode()[:300]}")

found = get("/shops", shop_name=shop).get("results", [])
if not found:
    sys.exit(f"No shop named {shop}")
s = found[0]
print(f"Shop: {s['shop_name']} (id {s['shop_id']}), active listings: {s.get('listing_active_count')}")
for l in get(f"/shops/{s['shop_id']}/listings/active", limit=25).get("results", []):
    p = l.get("price") or {}
    amt = p.get("amount", 0) / (p.get("divisor") or 100)
    print(f"- {l['listing_id']}: {l['title']} | ${amt:.2f} {p.get('currency_code','')} | "
          f"type={l.get('listing_type')} state={l.get('state')} tags={len(l.get('tags') or [])}")
