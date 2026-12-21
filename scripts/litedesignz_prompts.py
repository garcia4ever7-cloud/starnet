#!/usr/bin/env python3
"""LiteDesignz prompt pack — N unique Higgsfield prompts for an occasion pack, from the house style, $0 (2026-12-21).

  python3 -I scripts/litedesignz_prompts.py --occasion Graduation [--n 59] [--out DIR]

Why a script: on 2026-12-21 DESIGNER spent ~$0.65 of its $1 worker cap writing 59 prompts by hand (14.8k output
tokens). The prompts are a grid of house-style choices, so a script writes them in a second; DESIGNER's paid turn
goes on judgement (the brief, choosing the occasion's scenes) instead of typing.
Every prompt follows webdesigner/styles/litedesignz-garden-of-memories.md: photoreal cottage-garden scene, golden
light, a building soft in the background at ONE side, real seasonal flowers framing the foreground corners, a calm
open misty centre, NO text. House rule: 5 real flower kinds per background (TEAM-SYNC.md).
Writes DIR/<slug>-prompts.json (+ .md): id, season, building, side, flowers[5], prompt, negative.
Generation is NOT done here: each Higgsfield job needs the owner's yes (credits). Generate at 4K, deliver a centred
16:9 crop at 3840x2160 (scripts/litedesignz_pack.py does the crop and the checks).
"""
import json, os, re, sys, time

FLOWERS = {   # real garden flowers only, by season (no invented species)
    "spring": ["peonies", "garden roses", "ranunculus", "sweet peas", "lilacs", "tulips", "white hydrangeas",
               "wisteria", "magnolia blossoms", "cherry blossoms", "forget-me-nots", "lily of the valley"],
    "summer": ["garden roses", "hydrangeas", "lavender", "delphiniums", "foxgloves", "cosmos", "dahlias",
               "white phlox", "clematis", "lisianthus", "snapdragons", "sweet williams"],
    "fall": ["dahlias", "chrysanthemums", "garden roses", "asters", "rudbeckia", "sedum", "japanese anemones",
             "zinnias", "marigolds", "hydrangeas turning antique pink"],
    "winter": ["white garden roses", "hellebores", "camellias", "amaryllis", "winter jasmine", "snowdrops",
               "red winterberry", "paperwhite narcissus"],
}
BUILDINGS = {
    "graduation": ["ivy-covered red-brick university hall", "stone college library with tall arched windows",
                   "old campus clock tower", "white colonnaded academic building", "stone chapel on a college green",
                   "Victorian glass conservatory of a botanical garden", "garden gazebo with string lights",
                   "stone quad archway", "brick boathouse by a quiet lake", "white garden pavilion",
                   "Georgian brick manor house", "wrought-iron garden pergola"],
    "anniversary": ["stone cottage", "white chapel", "garden gazebo with string lights", "Victorian greenhouse",
                    "rose-covered pergola", "lakeside boathouse", "Tuscan villa", "thatched cottage"],
    "baby": ["white cottage with blue shutters", "small garden greenhouse", "wooden garden swing under a tree",
             "stone cottage", "white picket-fence farmhouse", "garden summerhouse"],
    "default": ["white chapel", "stone cottage", "thatched cottage", "Victorian greenhouse",
                "garden gazebo with string lights", "farmhouse", "footbridge over a stream", "manor", "pergola",
                "villa", "water mill", "chalet"],
}
SEASON_MIX = {"graduation": {"spring": 0.45, "summer": 0.45, "fall": 0.10, "winter": 0.0}}   # May-June ceremonies
PROPS = {"graduation": "a black graduation cap with a gold tassel resting on a stone garden bench (plain, no text)"}
NEGATIVE = ("text, letters, numbers, signs, logos, watermark, people, faces, hands, diploma writing, banners, dark "
            "centre, busy centre, watercolor, illustration, cartoon, plastic sheen, warped petals, invented flowers, "
            "cut-off roof")


def pack(occasion, n):
    key = occasion.lower()
    buildings = BUILDINGS.get(key, BUILDINGS["default"])
    mix = SEASON_MIX.get(key, {"spring": .25, "summer": .25, "fall": .25, "winter": .25})
    counts = {s: round(n * w) for s, w in mix.items()}
    counts["summer"] += n - sum(counts.values())
    out, seen, i = [], set(), 0
    for season in ["spring", "summer", "fall", "winter"]:
        fl = FLOWERS[season]
        for k in range(counts[season]):
            off = 0
            while True:   # walk the season's flowers with a stride coprime to the list length until the combo is new
                b = buildings[(i + off) % len(buildings)]
                side = "left" if (i + off // len(buildings)) % 2 == 0 else "right"
                step = 5 if len(fl) % 5 else 7
                five = list(dict.fromkeys(fl[(k * 3 + off + j * step) % len(fl)] for j in range(5)))
                for f in fl:
                    if len(five) == 5:
                        break
                    if f not in five:
                        five.append(f)
                sig = (season, b, side, tuple(sorted(five)))
                if sig not in seen:
                    break
                off += 1
            seen.add(sig)
            prop = (", and " + PROPS[key]) if key in PROPS and i % 6 == 3 else ""
            art = "an" if b[0].lower() in "aeiou" else "a"
            prompt = ("Photoreal cottage-garden scene in soft natural golden-hour light, %s %s softly out of focus in "
                      "the background on the %s side, real %s flowers framing the foreground corners: %s, %s, %s, %s "
                      "and %s%s. A calm, open, misty light centre with gentle bokeh, light airy colours, 16:9 "
                      "composition, no text." % (art, b, side, season, *five, prop))
            out.append({"id": "%s-%02d" % (re.sub(r"[^a-z0-9]+", "-", key), i + 1), "season": season, "building": b,
                        "side": side, "flowers": five, "prop": bool(prop), "prompt": prompt, "negative": NEGATIVE,
                        "size": "generate 4K (e.g. 4096x2323), deliver centred 16:9 crop 3840x2160"})
            i += 1
    return out


def main():
    a = sys.argv[1:]
    occ = a[a.index("--occasion") + 1] if "--occasion" in a else "Graduation"
    n = int(a[a.index("--n") + 1]) if "--n" in a else 59
    slug = re.sub(r"[^a-z0-9]+", "-", occ.lower()).strip("-") + "-garden"
    out = os.path.expanduser(a[a.index("--out") + 1]) if "--out" in a else os.path.expanduser(
        "~/.local/share/StarNet/workspaces/webdesigner/litedesignz/" + slug)
    rows = pack(occ, n)
    assert len(rows) == n and len({r["prompt"] for r in rows}) == n, "prompts not unique"
    assert all(len(set(r["flowers"])) == 5 for r in rows), "every prompt needs 5 distinct flower kinds"
    os.makedirs(out, exist_ok=True)
    meta = {"occasion": occ, "n": n, "made": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "style": "webdesigner/styles/litedesignz-garden-of-memories.md", "status": "prompts only; no images made",
            "seasons": {s: sum(r["season"] == s for r in rows) for s in FLOWERS}}
    json.dump({"meta": meta, "prompts": rows}, open(os.path.join(out, slug + "-prompts.json"), "w"), indent=1)
    md = ["# %s prompt pack (%d)" % (occ, n), "", "Seasons: %s. Style: %s. Negative for all: %s" % (
        meta["seasons"], meta["style"], NEGATIVE), ""] + ["%s. %s" % (r["id"], r["prompt"]) for r in rows]
    open(os.path.join(out, slug + "-prompts.md"), "w").write("\n".join(md) + "\n")
    print("wrote %d unique prompts -> %s" % (n, os.path.join(out, slug + "-prompts.{json,md}")))
    print("seasons:", meta["seasons"])
    print("example:", rows[0]["prompt"])


if __name__ == "__main__":
    main()
