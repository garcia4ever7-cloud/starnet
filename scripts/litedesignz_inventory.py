#!/usr/bin/env python3
"""LiteDesignz product inventory — what the shop already sells, by occasion x product type (2026-12-21).

  python3 -I scripts/litedesignz_inventory.py            read the live shop (every state), write the inventory
  python3 -I scripts/litedesignz_inventory.py check "<occasion>" "<product type>"   exit 3 if the shop already has it

Reads Etsy (GET only) through scripts/etsy_draft.py: every listing in states active, draft, inactive, expired,
sold_out. Classifies each by occasion (wedding, memorial, quinceanera, sweet 16, graduation, engagement, baby, ...)
and product type (slideshow-backgrounds, custom-video, printable-signs, invitation, program, ...) from its title and
tags. Writes W/agent/etsy-shop/inventory.{json,md} and copies them to every Etsy agent's etsy-shop/ folder, so SCOUT,
HARVEST and PUBLISHER read the same list. The pack/sign builders and etsy_draft.py's title guard stop duplicates;
`check` is the occasion x type guard any agent or script can call before making a product.
"""
import json, os, re, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import etsy_draft as ed  # noqa: E402

W = os.path.expanduser("~/.local/share/StarNet/workspaces")
AGENTS = ["agent", "scout", "harvest", "publisher", "webdesigner", "qceditor", "copywriter", "storywriter"]
OCCASIONS = [("quinceanera", r"quincea|quince|xv a"), ("sweet 16", r"sweet ?16|sweet sixteen"),
             ("memorial", r"memorial|funeral|celebration of life|in loving memory"), ("wedding", r"wedding|bridal|reception"),
             ("engagement", r"engagement|engaged"), ("graduation", r"graduat|class of"), ("anniversary", r"anniversar"),
             ("baby", r"baby|newborn|gender reveal"), ("baptism", r"baptism|christening|first communion"),
             ("birthday", r"birthday"), ("retirement", r"retire")]
TYPES = [("custom-video", r"custom .*video|done for you|personali[sz]ed .*video"),
         ("slideshow-backgrounds", r"slideshow background|video background|backdrop"),
         ("advice-cards", r"advice cards?|wish(es)? cards?|wisdom cards?"),   # 12-22, before signs: "...Advice Cards + Sign"
         ("printable-signs", r"sign bundle|party sign|welcome sign|printable sign"),
         ("invitation", r"invitation|invite"), ("program", r"program"), ("thank-you-card", r"thank you card"),
         ("slideshow-template", r"slideshow template")]


def classify(text, table, default):
    t = (text or "").lower()
    for name, rx in table:
        if re.search(rx, t):
            return name
    return default


def read_shop():
    rows = []
    for st in ("active", "draft", "inactive", "expired", "sold_out"):
        offset = 0
        while True:
            c, d = ed.api("GET", "/shops/%d/listings?state=%s&limit=100&offset=%d" % (ed.SHOP_ID, st, offset))
            if c != 200:
                sys.exit("Etsy HTTP %s reading %s listings: %s" % (c, st, d.get("error")))
            res = d.get("results") or []
            rows += [dict(r, _state=st) for r in res]
            offset += len(res)
            if not res or offset >= (d.get("count") or 0):
                break
    out = []
    for r in rows:
        text = " ".join([r.get("title", "")] + (r.get("tags") or []))
        out.append({"listing_id": r["listing_id"], "state": r["_state"], "title": r.get("title"),
                    "occasion": classify(r.get("title"), OCCASIONS, None) or classify(text, OCCASIONS, "other"),
                    "type": classify(r.get("title"), TYPES, None) or classify(text, TYPES, "other"),
                    "price": round(r["price"]["amount"] / r["price"]["divisor"], 2) if r.get("price") else None,
                    "tags": r.get("tags") or [], "num_favorers": r.get("num_favorers"),
                    "url": "https://www.etsy.com/listing/%s" % r["listing_id"]})
    return out


def write(inv):
    d = os.path.join(W, "agent", "etsy-shop")
    os.makedirs(d, exist_ok=True)
    doc = {"read": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "shop_id": ed.SHOP_ID, "listings": inv,
           "matrix": sorted({(i["occasion"], i["type"]) for i in inv})}
    json.dump(doc, open(os.path.join(d, "inventory.json"), "w"), indent=1, ensure_ascii=False)
    md = ["# LiteDesignz inventory (read from Etsy %s)" % doc["read"], "",
          "Before making ANY product: `python3 -I ~/starnet/scripts/litedesignz_inventory.py check \"<occasion>\" \"<type>\"` "
          "(exit 3 = the shop already sells it).", "",
          "| Listing | State | Occasion | Type | Price | Title |", "|---|---|---|---|---|---|"]
    for i in sorted(inv, key=lambda x: (x["occasion"], x["type"])):
        md.append("| %s | %s | %s | %s | $%s | %s |" % (i["listing_id"], i["state"], i["occasion"], i["type"], i["price"],
                                                     (i["title"] or "")[:80]))
    occ = sorted({i["occasion"] for i in inv}); typ = sorted({i["type"] for i in inv})
    md += ["", "Covered occasions: " + ", ".join(occ), "Product types: " + ", ".join(typ),
           "Not yet sold (occasions in the classifier): " + ", ".join(o for o, _ in OCCASIONS if o not in occ)]
    open(os.path.join(d, "inventory.md"), "w").write("\n".join(md) + "\n")
    for a in AGENTS:
        if a == "agent":
            continue
        t = os.path.join(W, a, "etsy-shop")
        os.makedirs(t, exist_ok=True)
        for f in ("inventory.json", "inventory.md"):
            shutil.copyfile(os.path.join(d, f), os.path.join(t, f))
    return doc, "\n".join(md)


def check(occasion, ptype, inv=None):
    if inv is None:
        inv = json.load(open(os.path.join(W, "agent", "etsy-shop", "inventory.json")))["listings"]
    hit = [i for i in inv if i["occasion"] == occasion.lower() and i["type"] == ptype.lower()]
    return hit


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "check" and len(a) == 3:
        hit = check(a[1], a[2])
        if hit:
            print("ALREADY SOLD: " + "; ".join("%s %s %r" % (h["listing_id"], h["state"], h["title"]) for h in hit))
            sys.exit(3)
        print("not in the shop: %s / %s" % (a[1], a[2])); sys.exit(0)
    doc, md = write(read_shop())
    print(md)
