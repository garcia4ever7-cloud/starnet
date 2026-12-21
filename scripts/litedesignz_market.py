#!/usr/bin/env python3
"""LiteDesignz market scan — real Etsy search data for candidate products, $0 (Etsy Open API v3, read-only).

Usage: python3 -I scripts/litedesignz_market.py [--out DIR] [--queries FILE] [--limit 100]
  FILE: one query per line ("label | etsy search words"); default = the LiteDesignz candidate list below.
Writes DIR/market-YYYYMMDD.json (every number with its query) and DIR/market-YYYYMMDD.md (ranked table).

Per query it reads Etsy's own count of active listings (competition) and the top N listings by Etsy relevance:
median/p25/p75 price, median favourites (num_favorers, a demand signal buyers create), share that are instant downloads (listing_type "download"; "is_digital" and "views" come back empty/0 from
this endpoint, read 2026-12-21),
share created in the last 365 days (how open the market is to new sellers), and the most common tags.
Score (documented, not magic): demand = median favourites of the top N; openness = share of top-N listings < 1 year
old; competition = log10(active count); markets under MIN_MARKET listings are scaled down and flagged. score = demand * (0.5 + openness) / competition. It ranks candidates for a
human/agent to judge; it does not prove sales (Etsy publishes no sales counts per listing).
Nothing is written to Etsy. Uses the saved app key and OAuth token through scripts/etsy_draft.py (never printed).
"""
import json, math, os, statistics, sys, time, urllib.parse
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import etsy_draft as ed  # noqa: E402  (same key handling, refresh, no printing of secrets)

MIN_MARKET = 50   # fewer active listings than this: score scaled down and flagged thin_market (2026-12-21: baptism, 12)
DEFAULT_QUERIES = """wedding slideshow | wedding slideshow template
memorial slideshow | memorial slideshow template
quinceanera slideshow | quinceanera slideshow
sweet 16 slideshow | sweet 16 slideshow
graduation slideshow | graduation slideshow template
anniversary slideshow | anniversary slideshow
baby slideshow | baby slideshow template
baptism slideshow | baptism slideshow
engagement slideshow | engagement slideshow
birthday slideshow | birthday slideshow template
retirement slideshow | retirement slideshow
slideshow backgrounds | slideshow backgrounds
memorial backgrounds | celebration of life background
wedding welcome sign | wedding welcome sign template
memorial program | funeral program template
quinceanera invitation | quinceanera invitation template"""


def pct(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    f, c = math.floor(k), math.ceil(k)
    return xs[f] if f == c else xs[f] + (xs[c] - xs[f]) * (k - f)


def scan(label, words, limit):
    q = urllib.parse.urlencode({"keywords": words, "limit": limit, "sort_on": "score"})
    code, d = ed.api("GET", "/listings/active?" + q)
    if code != 200:
        return {"label": label, "query": words, "error": "HTTP %s %s" % (code, d.get("error"))}
    rs = d.get("results") or []
    now = time.time()
    prices = [r["price"]["amount"] / r["price"]["divisor"] for r in rs if r.get("price")]
    favs = [r.get("num_favorers") or 0 for r in rs]
    young = [r for r in rs if now - (r.get("original_creation_timestamp") or now) < 365 * 86400]
    tags = Counter(t.lower() for r in rs for t in (r.get("tags") or []))
    out = {
        "label": label, "query": words, "active_count": d.get("count"), "sampled": len(rs),
        "price_median": round(statistics.median(prices), 2) if prices else None,
        "price_p25": round(pct(prices, .25), 2) if prices else None,
        "price_p75": round(pct(prices, .75), 2) if prices else None,
        "fav_median": statistics.median(favs) if favs else 0,
        "fav_top10_median": statistics.median(sorted(favs, reverse=True)[:10]) if favs else 0,
        "digital_share": round(sum(1 for r in rs if r.get("listing_type") == "download") / len(rs), 2) if rs else 0,
        "young_share": round(len(young) / len(rs), 2) if rs else 0,
        "top_tags": [t for t, _ in tags.most_common(15)],
        "examples": [{"listing_id": r["listing_id"], "title": r.get("title", "")[:90],
                      "price": r["price"]["amount"] / r["price"]["divisor"], "favorers": r.get("num_favorers"),
                      "url": "https://www.etsy.com/listing/%s" % r["listing_id"]}
                     for r in sorted(rs, key=lambda r: -(r.get("num_favorers") or 0))[:5]],
    }
    comp = math.log10(max(out["active_count"] or 10, 10))
    out["score"] = round(out["fav_median"] * (0.5 + out["young_share"]) / comp, 2)
    if (out["active_count"] or 0) < MIN_MARKET:   # a 12-listing market has no stable median: say so, do not rank it first
        out["thin_market"] = True
        out["score"] = round(out["score"] * (out["active_count"] or 0) / MIN_MARKET, 2)
    return out


def main():
    a = sys.argv[1:]
    out_dir = os.path.expanduser(a[a.index("--out") + 1]) if "--out" in a else os.path.expanduser(
        "~/.local/share/StarNet/workspaces/scout/litedesignz/market")
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 100
    text = open(a[a.index("--queries") + 1]).read() if "--queries" in a else DEFAULT_QUERIES
    queries = [tuple(x.strip() for x in l.split("|", 1)) for l in text.splitlines() if "|" in l]
    rows = []
    for label, words in queries:
        rows.append(scan(label, words, limit))
        time.sleep(0.25)   # Etsy allows 10 requests/s; stay well under
    rows.sort(key=lambda r: -(r.get("score") or -1))
    os.makedirs(out_dir, exist_ok=True)
    stamp = time.strftime("%Y%m%d")
    meta = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "source": "Etsy Open API v3 GET /listings/active",
            "sample_per_query": limit, "score": "fav_median * (0.5 + young_share) / log10(active_count)"}
    json.dump({"meta": meta, "rows": rows}, open(os.path.join(out_dir, "market-%s.json" % stamp), "w"), indent=1)
    md = ["# LiteDesignz market scan %s" % stamp, "", "Source: %s, top %d by Etsy relevance per query. "
          "Score = %s. Favourites are a demand signal, not sales." % (meta["source"], limit, meta["score"]), "",
          "| # | Candidate | Active listings | Median price | p25–p75 | Median favs (top-10) | Digital | <1 yr | Score |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        if r.get("error"):
            md.append("| %d | %s | %s | | | | | | |" % (i, r["label"], r["error"])); continue
        md.append("| %d | %s | %s | $%s | $%s–$%s | %s (%s) | %d%% | %d%% | %s |" % (
            i, r["label"] + (" (thin)" if r.get("thin_market") else ""), r["active_count"], r["price_median"], r["price_p25"], r["price_p75"], r["fav_median"],
            r["fav_top10_median"], r["digital_share"] * 100, r["young_share"] * 100, r["score"]))
    md += ["", "Top tags and the most-favourited examples per candidate are in the JSON file."]
    open(os.path.join(out_dir, "market-%s.md" % stamp), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    print("\nwrote", os.path.join(out_dir, "market-%s.{json,md}" % stamp))


if __name__ == "__main__":
    main()
