#!/usr/bin/env python3
"""Assemble the PREPARED (not sent) update of custom slideshow listing 4634585355 - LiteDesignz, 2026-12-22.

  python3 -I scripts/litedesignz_custom_video_package.py LISTING_DIR TEXT_JSON

LISTING_DIR = output of litedesignz_custom_video_listing.py (9 images, alt.json, download/*.pdf).
TEXT_JSON   = {title, description, price, tags[13], personalization[...]} (copy: COPYWRITER draft, edited).
Writes LISTING_DIR/spec.json (the etsy_draft.py spec), LISTING_DIR/REVIEW.jpg (+ a copy in Download/) and APPLY.md, then runs
`etsy_draft.py live-update 4634585355 spec.json --owner-authorized --dry-run` (validation only - no network call).
Nothing here talks to Etsy. Applying is the owner's yes (one command in APPLY.md).
"""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

LISTING = 4634585355
FD = os.path.expanduser('~/.local/share/fonts/litedesignz')
HERE = os.path.dirname(os.path.abspath(__file__))
DL = '/storage/emulated/0/Download'


def F(n, px):
    f = ImageFont.truetype(os.path.join(FD, n), px)
    return f


def main():
    d, text_p = sys.argv[1], sys.argv[2]
    text = json.load(open(text_p, encoding='utf-8'))
    alts = json.load(open(os.path.join(d, 'alt.json'), encoding='utf-8'))
    pdfs = sorted(os.path.join(d, 'download', f) for f in os.listdir(os.path.join(d, 'download')) if f.endswith('.pdf'))
    spec = {'title': text['title'], 'description': text['description'], 'price': text.get('price', 200.0),
            'tags': text['tags'], 'images': [{'path': os.path.join(d, n), 'alt_text': a} for n, a in sorted(alts.items())],
            'files': pdfs, 'personalization': text['personalization']}
    sp = os.path.join(d, 'spec.json')
    if os.path.exists(sp):
        sys.exit('REFUSED: %s exists (never overwritten)' % sp)
    json.dump(spec, open(sp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    # review picture: the 9 images + the text facts
    ims = [Image.open(i['path']).convert('RGB') for i in spec['images']]
    tw, th, cols = 760, 570, 3
    rows = (len(ims) + cols - 1) // cols
    W = cols * tw + 80
    side = 1400
    R = Image.new('RGB', (W, 140 + rows * (th + 24) + side), (251, 247, 242))
    dr = ImageDraw.Draw(R)
    dr.text((40, 40), 'REVIEW - listing %d update (PREPARED, nothing sent to Etsy)' % LISTING, font=F('PlayfairDisplay.ttf', 56),
            fill=(74, 58, 48))
    for i, im in enumerate(ims):
        x, y = 40 + (i % cols) * tw, 140 + (i // cols) * (th + 24)
        R.paste(im.resize((tw - 16, th - 12)), (x, y))
        dr.text((x, y + th - 8), os.path.basename(spec['images'][i]['path']), font=F('Montserrat.ttf', 22), fill=(110, 96, 86))
    y = 160 + rows * (th + 24)
    body = F('Montserrat.ttf', 30)
    lines = ['TITLE (%d chars): %s' % (len(spec['title']), spec['title']), 'PRICE: $%.2f (unchanged)' % spec['price'],
             'TAGS (13): ' + ', '.join(spec['tags']), '']
    for q in spec['personalization']:
        if q['question_type'] == 'dropdown':
            lines.append('DROPDOWN%s: %s -> %s' % ('' if q['required'] else ' (optional)', q['question_text'], ' | '.join(q['options'])))
        else:
            lines.append('TEXT BOX (required, %d chars): %s - "%s"' % (q.get('max_allowed_characters', 0), q['question_text'],
                                                                   q.get('instructions', '')))
    lines += ['', 'DOWNLOAD: ' + ', '.join(os.path.basename(p) + ' (%d KB)' % (os.path.getsize(p) // 1024) for p in spec['files']),
              'DESCRIPTION (first lines):']
    lines += ['  ' + ln for ln in spec['description'].split('\n')[:9]]
    lines += ['', 'APPLY (owner\'s yes): python3 -I ~/starnet/scripts/etsy_draft.py live-update %d %s --owner-authorized' % (LISTING, sp)]
    for ln in lines:
        for part in textwrap.wrap(ln, 150) or ['']:
            dr.text((40, y), part, font=body, fill=(74, 58, 48)); y += 42
    rp = os.path.join(d, 'REVIEW.jpg')
    R.save(rp, quality=86)
    dl = os.path.join(DL, 'litedesignz-review-custom-video-themes.jpg')
    if '--test' in sys.argv:
        dl = '(test: no Download copy)'
    elif not os.path.exists(dl):
        R.save(dl, quality=86)
    apply_md = '''# Apply the custom slideshow listing update (4634585355) - OWNER'S YES ONLY

Prepared 2026-12-22. Nothing has been sent to Etsy. An active Etsy listing has no draft state, so "tap Publish" = the owner
says yes and this ONE command runs (it stops at the first failure; the dropdown goes first, so a refused dropdown changes nothing):

    python3 -I ~/starnet/scripts/etsy_draft.py live-update 4634585355 {spec} --owner-authorized

Rehearsal (no network): add `--dry-run`. After it runs: `python3 -I ~/starnet/scripts/etsy_draft.py verify 4634585355 {spec}`
and look at the listing once in the Etsy app (tick the AI / "designed by" box if the form shows it).
What changes: title, description, 13 tags; 9 new photos replace the 8 old ones; the instruction PDF replaces the old
download; personalization becomes a required "Choose your theme" dropdown + a required "Names, dates and event date" box +
an optional "Photo style" dropdown. Price ($200), quantity and everything else stay as they are.
Undo: the old personalization is saved by the command in W/.etsy-personalization-backups/; the old photos are the 8 files
in W/webdesigner/workshop/hf-listing-refs-20261222/4634585355-01..08.jpg (alt texts in index.json there).
'''.format(spec=sp)
    open(os.path.join(d, 'APPLY.md'), 'w').write(apply_md)
    print('spec', sp, '| review', rp, '| download copy', dl)
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'etsy_draft.py'), 'live-update', str(LISTING), sp,
                        '--owner-authorized', '--dry-run'], capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-1500:], 'dry-run exit', r.returncode)


if __name__ == '__main__':
    main()
